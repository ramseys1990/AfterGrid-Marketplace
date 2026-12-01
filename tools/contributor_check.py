"""Offline contributor kit. Validates source drafts; never downloads or publishes."""
import argparse
import json
from pathlib import Path
import sys
from urllib.parse import urlsplit

if __package__:
    from . import validate as theme, validate_content as source_content, content_index as c, collection_index as col, static_catalog
    from .catalog import read_bounded
else:
    import validate as theme, validate_content as source_content, content_index as c, collection_index as col, static_catalog
    from catalog import read_bounded

def theme_manifest(path,source_url,core_min,core_max):
    raw,payload=theme.read_json(Path(path))
    theme.parse_core_theme(raw)
    t=payload["theme"]
    c.match(t["id"],c.IDENT,64)
    c.version(payload["version"])
    c.text(t["description"],160)
    u=urlsplit(source_url)
    c.require(u.scheme=="https" and u.hostname and u.username is None and u.password is None)
    c.text(source_url,512)
    c.require(c.version(core_min)<c.version(core_max))
    if payload["license"]=="Private":raise ValueError("Private theme is not licensed for sharing")
    return {"schema_version":1,"type":"theme","id":t["id"],"version":payload["version"],
        "name":t["name"],"description":t["description"],"publisher":payload["author"],"license":payload["license"],
        "source_url":source_url,"compatibility":{"theme_api":1,"core_min":core_min,"core_max_exclusive":core_max},
        "artifact":{"file":"theme.json","size_bytes":len(raw),"sha256":c.digest(raw)}}

def check(kind,directory,repo):
    directory=Path(directory);repo=Path(repo)
    if kind=="theme":return theme.validate(directory)
    if directory.is_symlink() or not directory.is_dir() or {p.name for p in directory.iterdir()}!={"manifest.json"}:
        raise ValueError("Expected only a regular manifest.json")
    raw,manifest=theme.read_json(directory/"manifest.json")
    if raw!=c.canonical(manifest):raise ValueError("Use the exact canonical manifest exported by AfterGrid")
    if kind=="content":
        return c.validate_manifest(source_content.validate_manifest(manifest))
    col.validate_manifest(manifest)
    themes=static_catalog.verify_directory(repo/"catalog")
    content=c.validate(read_bounded(repo/"content-catalog/index.json"))
    col.resolve(manifest,themes,content,manifest["compatibility"]["core_min"],[x["id"] for x in manifest["items"] if not x["required"]])
    refs={(x["type"],x["id"],x["version"],x["manifest_sha256"]) for x in manifest["items"]}
    for resource_kind,index in (("theme",themes),("content",content)):
        for entry in index["catalog"]["packages"]:
            resource=entry["manifest"]
            if (resource_kind,resource["id"],resource["version"],entry["manifest_sha256"]) in refs and c.version(manifest["compatibility"]["core_max_exclusive"])>c.version(resource["compatibility"]["core_max_exclusive"]):
                raise ValueError("Collection compatibility exceeds resource compatibility")
    return manifest

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    subs=parser.add_subparsers(dest="action",required=True)
    validate=subs.add_parser("check");validate.add_argument("kind",choices=("theme","content","collection"));validate.add_argument("directory",type=Path);validate.add_argument("--repo",type=Path,default=Path("."))
    manifest=subs.add_parser("theme-manifest");manifest.add_argument("theme",type=Path);manifest.add_argument("--source-url",required=True);manifest.add_argument("--core-min",required=True);manifest.add_argument("--core-max-exclusive",required=True)
    args=parser.parse_args()
    try:
        if args.action=="theme-manifest":
            sys.stdout.buffer.write(c.canonical(theme_manifest(args.theme,args.source_url,args.core_min,args.core_max_exclusive)))
        else:
            p=check(args.kind,args.directory,args.repo)
            print("Draft validated:",p["id"],"(not approved or published)")
    except (ValueError,OSError,TypeError,KeyError,UnicodeError,RecursionError,OverflowError) as exc:
        print("Draft refused:",str(exc)[:200],file=sys.stderr);return 1
    return 0

if __name__=="__main__":sys.exit(main())
