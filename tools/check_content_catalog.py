"""Check canonical content index and provenance against immutable Git source."""
import argparse
import json
from pathlib import Path
import sys

if __package__:
    from .content_index import canonical,digest,transition,validate,match,COMMIT,IDENT,VERSION
    from .release_inputs import git,exact_commit
    from .validate import LIMIT,read_json
    from .validate_content import validate_manifest
    from .catalog import read_bounded
else:
    from content_index import canonical,digest,transition,validate,match,COMMIT,IDENT,VERSION
    from release_inputs import git,exact_commit
    from validate import LIMIT,read_json
    from validate_content import validate_manifest
    from catalog import read_bounded

def source_bytes(repo,commit,ident,version):
    exact_commit(repo,commit)
    match(ident,IDENT,64)
    match(version,VERSION)
    rows=git(repo,"ls-tree","-z",commit+":content/"+ident+"/"+version).split(b"\0")
    entries=[r for r in rows if r]
    if len(entries)!=1:raise ValueError("Expected a single content manifest")
    meta,name=entries[0].split(b"\t",1)
    mode,kind,oid=meta.split(b" ")
    if mode!=b"100644" or kind!=b"blob" or name!=b"manifest.json":
        raise ValueError("Content source must be one non-executable regular manifest")
    oid=oid.decode("ascii")
    match(oid,COMMIT)
    size=int(git(repo,"cat-file","-s",oid))
    if not 0<size<=LIMIT:raise ValueError("Source exceeds size limit")
    raw=git(repo,"cat-file","blob",oid)
    if len(raw)!=size:raise ValueError("Unexpected blob size")
    return raw

def check(repo,head,directory,previous=None):
    repo=Path(repo)
    directory=Path(directory)
    if directory.is_symlink() or not directory.is_dir() or {p.name for p in directory.iterdir()}!={"index.json"}:
        raise ValueError("Content catalog must contain only index.json")
    path=directory/"index.json"
    index=validate(read_bounded(path))
    if path.read_bytes()!=canonical(index):raise ValueError("Index must be canonical")
    # A standalone audit of an established index need not start at revision 1.
    # Publication CI supplies the predecessor or explicitly requires revision 1.
    if previous is not None:transition(previous,index,publisher=True)
    exact_commit(repo,head)
    for row in index["catalog"]["packages"]:
        m=validate_manifest(row["manifest"])
        source=exact_commit(repo,row["source_commit"])
        git(repo,"merge-base","--is-ancestor",source,head)
        original=source_bytes(repo,source,m["id"],m["version"])
        current=source_bytes(repo,head,m["id"],m["version"])
        if original!=current or original!=canonical(m) or digest(original)!=row["manifest_sha256"]:
            raise ValueError("Reviewed content manifest does not match source bytes")
    return index

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory",type=Path)
    parser.add_argument("--repo",type=Path,default=Path("."))
    parser.add_argument("--previous",type=Path)
    parser.add_argument("--initial",action="store_true",help="Require revision 1 for a newly introduced catalog")
    args=parser.parse_args()
    try:
        head=git(args.repo,"rev-parse","HEAD").decode().strip()
        if args.initial and args.previous:raise ValueError("Choose initial or predecessor validation")
        index=check(args.repo,head,args.directory,read_bounded(args.previous) if args.previous else None)
        if args.initial:transition(None,index,publisher=True)
    except (ValueError,OSError,UnicodeError,RecursionError) as exc:
        print("Content catalog refused:",str(exc)[:200],file=sys.stderr)
        return 1
    print("Content catalog and exact reviewed source metadata verified; no upstream file fetched.")
    return 0
if __name__=="__main__":sys.exit(main())
