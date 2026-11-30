"""Check collection publication, exact source bytes, and existing resource references."""
import argparse
from pathlib import Path
import sys
if __package__:
    from . import collection_index as col, content_index as c, static_catalog
    from .catalog import read_bounded
    from .release_inputs import git, exact_commit
else:
    import collection_index as col, content_index as c, static_catalog
    from catalog import read_bounded
    from release_inputs import git, exact_commit

def source_bytes(repo,commit,manifest):
    exact_commit(repo,commit)
    col.validate_manifest(manifest)
    directory="collections/"+manifest["id"]+"/"+manifest["version"]
    rows=[x for x in git(repo,"ls-tree","-z",commit+":"+directory).split(b"\0") if x]
    if len(rows)!=1:raise ValueError("Collection source must contain only manifest.json")
    meta,name=rows[0].split(b"\t",1)
    mode,kind,oid=meta.split(b" ")
    if (mode,kind,name)!=(b"100644",b"blob",b"manifest.json"):raise ValueError("Collection must be a regular data manifest")
    oid=oid.decode("ascii")
    c.match(oid,c.COMMIT)
    if not 0<int(git(repo,"cat-file","-s",oid))<=16384:raise ValueError("Collection source too large")
    return git(repo,"cat-file","blob",oid)

def check(repo,previous=None,initial=False):
    repo=Path(repo)
    head=git(repo,"rev-parse","HEAD").decode().strip()
    directory=repo/"collection-catalog"
    if directory.is_symlink() or not directory.is_dir() or {p.name for p in directory.iterdir()}!={"index.json"}:
        raise ValueError("Collection catalog must contain only index.json")
    path=directory/"index.json"
    index=col.validate(read_bounded(path))
    if path.read_bytes()!=c.canonical(index):raise ValueError("Collection index must be canonical")
    if initial and index["catalog"]["revision"]!=1:raise ValueError("Initial collection catalog must be revision 1")
    col.transition(previous,index)
    if previous and previous!=index and index["catalog"]["revision"]!=previous["catalog"]["revision"]+1:
        raise ValueError("Publisher must advance one collection revision")
    themes=static_catalog.verify_directory(repo/"catalog")
    content=c.validate(read_bounded(repo/"content-catalog/index.json"))
    for entry in index["catalog"]["packages"]:
        manifest=entry["manifest"]
        commit=entry["source_commit"]
        exact_commit(repo,commit)
        git(repo,"merge-base","--is-ancestor",commit,head)
        raw=source_bytes(repo,commit,manifest)
        if raw!=source_bytes(repo,head,manifest) or raw!=c.canonical(manifest) or c.digest(raw)!=entry["manifest_sha256"]:
            raise ValueError("Reviewed collection source differs")
        # Resolve every member including optional, at the minimum supported
        # version and the upper boundary of the declared compatibility range.
        optional=[x["id"] for x in manifest["items"] if not x["required"]]
        col.resolve(manifest,themes,content,manifest["compatibility"]["core_min"],optional)
        refs={(x["type"],x["id"],x["version"],x["manifest_sha256"]) for x in manifest["items"]}
        for kind,resource in (("theme",themes),("content",content)):
            for item in resource["catalog"]["packages"]:
                ref=item["manifest"]
                if (kind,ref["id"],ref["version"],item["manifest_sha256"]) not in refs:continue
                if c.version(manifest["compatibility"]["core_max_exclusive"])>c.version(ref["compatibility"]["core_max_exclusive"]):
                    raise ValueError("Collection compatibility exceeds member compatibility")
                if kind=="theme":
                    original=git(repo,"show",item["source_commit"]+":themes/"+ref["id"]+"/"+ref["version"]+"/manifest.json")
                    if c.digest(original)!=item["manifest_sha256"]:raise ValueError("Original theme manifest checksum mismatch")
                    import json
                    if json.loads(original)!=ref:raise ValueError("Theme source metadata mismatch")
    return index

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo",type=Path,default=Path("."))
    parser.add_argument("--previous",type=Path)
    parser.add_argument("--initial",action="store_true")
    args=parser.parse_args()
    try:check(args.repo,read_bounded(args.previous) if args.previous else None,args.initial)
    except (ValueError,OSError,UnicodeError,RecursionError) as exc:
        print("Collection catalog refused:",str(exc)[:200],file=sys.stderr);return 1
    print("Collection source and exact resource references verified; no installation or network access.")
    return 0
if __name__=="__main__":sys.exit(main())
