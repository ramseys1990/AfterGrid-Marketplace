"""Prepare candidate bytes from explicitly approved Git commits, without checkout.

Caller supplies trusted approval records and a trusted release commit separately.
This verifies provenance of bytes, not human identity or GitHub approval status.
No repository code is executed and no network/publishing is performed.
"""
import argparse
from pathlib import Path
import subprocess
import tempfile
import sys

if __package__:
    from .catalog import COMMIT, HEX, ID, VER, build, canonical, digest, match, read_bounded, MAX_PACKAGES
    from .validate import LIMIT
else:
    from catalog import COMMIT, HEX, ID, VER, build, canonical, digest, match, read_bounded, MAX_PACKAGES
    from validate import LIMIT

def git(repo, *args):
    proc = subprocess.run(["git", "--no-replace-objects", "-C", str(repo), *args],
                          stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                          timeout=30, check=False)
    if proc.returncode:
        raise ValueError("Git source verification failed")
    return proc.stdout

def exact_commit(repo, sha):
    if not match(COMMIT, sha):
        raise ValueError("expected full Git commit SHA")
    if git(repo, "cat-file", "-t", sha) != b"commit\n":
        raise ValueError("source object is not a commit")
    return sha

def package_bytes(repo, sha, package_id, version):
    tree = "themes/" + package_id + "/" + version
    rows = git(repo, "ls-tree", "-z", sha + ":" + tree).split(b"\0")
    entries = {}
    for row in rows:
        if not row:
            continue
        meta, name = row.split(b"\t", 1)
        mode, kind, oid = meta.split(b" ")
        if mode != b"100644" or kind != b"blob" or name not in (b"manifest.json", b"theme.json") or name in entries:
            raise ValueError("source must contain only two non-executable regular files")
        oid = oid.decode("ascii")
        if not match(COMMIT, oid):
            raise ValueError("invalid Git blob identity")
        size = int(git(repo, "cat-file", "-s", oid))
        if not 0 < size <= LIMIT:
            raise ValueError("source file size outside limit")
        raw = git(repo, "cat-file", "blob", oid)
        if len(raw) != size:
            raise ValueError("source file size changed")
        entries[name] = raw
    if set(entries) != {b"manifest.json", b"theme.json"}:
        raise ValueError("incomplete source files")
    return entries

def prepare(repo, release_commit, approved, revision, generated_at, previous=None):
    repo = Path(repo).resolve(strict=True)
    exact_commit(repo, release_commit)
    if not isinstance(approved, list) or len(approved) > MAX_PACKAGES:
        raise ValueError("invalid approved records")
    seen = set()
    with tempfile.TemporaryDirectory(prefix="aftergrid-source-") as tmp:
        root = Path(tmp)
        targets = {}
        for record in approved:
            if not isinstance(record, dict) or set(record) != {"id", "version", "source_commit", "manifest_sha256"}:
                raise ValueError("invalid approval record")
            package_id, version = record["id"], record["version"]
            if not match(ID, package_id) or len(package_id) > 64 or not match(VER, version) or not match(HEX, record["manifest_sha256"]):
                raise ValueError("invalid approved package identity")
            key = package_id, version
            if key in seen:
                raise ValueError("duplicate approval record")
            seen.add(key)
            source = exact_commit(repo, record["source_commit"])
            git(repo, "merge-base", "--is-ancestor", source, release_commit)
            original = package_bytes(repo, source, *key)
            release = package_bytes(repo, release_commit, *key)
            if original != release or digest(original[b"manifest.json"]) != record["manifest_sha256"]:
                raise ValueError("approved bytes differ from release")
            path = root / "themes" / package_id / version
            path.mkdir(parents=True)
            for name, raw in original.items():
                (path / name.decode("ascii")).write_bytes(raw)
            raw = original[b"theme.json"]
            targets["themes/" + digest(raw) + ".json"] = raw
        catalog = build(root, approved, revision, generated_at, previous)
        return catalog, targets

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", type=Path, required=True)
    parser.add_argument("--release-commit", required=True)
    parser.add_argument("--approved", type=Path, required=True)
    parser.add_argument("--revision", type=int, required=True)
    parser.add_argument("--generated-at", required=True)
    parser.add_argument("--previous", type=Path)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    try:
        candidate, _ = prepare(args.repo, args.release_commit, read_bounded(args.approved),
                               args.revision, args.generated_at,
                               read_bounded(args.previous) if args.previous else None)
        with args.output.open("xb") as stream:
            stream.write(canonical(candidate))
    except (OSError, ValueError, UnicodeError, RecursionError, subprocess.TimeoutExpired) as exc:
        print("Release input refused:", str(exc)[:200], file=sys.stderr)
        return 1
    print("Source-bound unsigned candidate created; not approved or published.")
    return 0

if __name__ == "__main__":
    sys.exit(main())
