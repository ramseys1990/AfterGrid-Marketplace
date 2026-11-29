"""Static, data-only GitHub catalog. No signing keys, network or publication daemon."""
import argparse
import json
from pathlib import Path
import sys

if __package__:
    from .catalog import MAX_BYTES, canonical, digest, identity, read_bounded
    from .advisories import make_advisory, validate_pair, validate_transition
    from .release_inputs import prepare
    from .validate import LIMIT, read_json, parse_core_theme
else:
    from catalog import MAX_BYTES, canonical, digest, identity, read_bounded
    from advisories import make_advisory, validate_pair, validate_transition
    from release_inputs import prepare
    from validate import LIMIT, read_json, parse_core_theme

def envelope(catalog, revoked):
    result = {"catalog": catalog, "advisory": make_advisory(catalog, revoked)}
    if len(canonical(result)) > MAX_BYTES:
        raise ValueError("index exceeds size limit")
    return result

def validate_index(index, previous=None):
    if not isinstance(index, dict) or set(index) != {"catalog", "advisory"}:
        raise ValueError("invalid static index")
    validate_pair(index["catalog"], index["advisory"])
    if len(canonical(index)) > MAX_BYTES:
        raise ValueError("index exceeds size limit")
    if previous is not None:
        validate_index(previous)
        if canonical(previous) != canonical(index):
            if index["catalog"]["revision"] != previous["catalog"]["revision"] + 1:
                raise ValueError("release must advance exactly one revision")
            validate_transition(previous["catalog"], previous["advisory"],
                                index["catalog"], index["advisory"])
    return index

def verify_theme(entry, raw):
    manifest = entry["manifest"]
    artifact = manifest["artifact"]
    if len(raw) != artifact["size_bytes"] or digest(raw) != artifact["sha256"]:
        raise ValueError("theme bytes differ from manifest")
    payload = parse_core_theme(raw)
    if any(payload[k] != manifest[k] for k in ("version", "license")) or any(
        payload["theme"][k] != manifest[k] for k in ("id", "name")
    ):
        raise ValueError("theme identity differs from manifest")

def verify_directory(root, previous=None):
    root = Path(root)
    if root.is_symlink() or not root.is_dir():
        raise ValueError("invalid catalog directory")
    index = validate_index(read_bounded(root / "index.json"), previous)
    expected = {e["target"].split("/")[1]: e for e in index["catalog"]["packages"]}
    themes = root / "themes"
    allowed = {"index.json"}
    if themes.exists() or themes.is_symlink():
        allowed.add("themes")
        if themes.is_symlink() or not themes.is_dir():
            raise ValueError("invalid theme directory")
        if {p.name for p in themes.iterdir()} != set(expected):
            raise ValueError("unexpected or missing theme targets")
    elif expected:
        raise ValueError("missing theme targets")
    if {p.name for p in root.iterdir()} != allowed:
        raise ValueError("unexpected catalog files")
    for name, entry in expected.items():
        raw, _ = read_json(themes / name)
        verify_theme(entry, raw)
    return index

def stage(repo, release_commit, approved, revision, generated_at, revoked, previous, output):
    if previous is not None:
        validate_index(previous)
    catalog, targets = prepare(repo, release_commit, approved, revision, generated_at,
                               previous["catalog"] if previous else None)
    index = validate_index(envelope(catalog, revoked), previous)
    output = Path(output)
    output.mkdir(parents=False, exist_ok=False)
    (output / "index.json").write_bytes(canonical(index))
    if targets:
        (output / "themes").mkdir()
        for path, raw in sorted(targets.items()):
            (output / path).write_bytes(raw)
    verify_directory(output, previous)
    return index

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    check = sub.add_parser("check")
    check.add_argument("directory", type=Path)
    check.add_argument("--previous", type=Path)
    gen = sub.add_parser("stage")
    gen.add_argument("--repo", type=Path, required=True)
    gen.add_argument("--release-commit", required=True)
    gen.add_argument("--approved", type=Path, required=True)
    gen.add_argument("--revision", type=int, required=True)
    gen.add_argument("--generated-at", required=True)
    gen.add_argument("--revoked", type=Path, required=True)
    gen.add_argument("--previous", type=Path)
    gen.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    try:
        previous = read_bounded(args.previous) if args.previous else None
        if args.command == "check":
            verify_directory(args.directory, previous)
        else:
            stage(args.repo, args.release_commit, read_bounded(args.approved),
                  args.revision, args.generated_at, read_bounded(args.revoked),
                  previous, args.output)
    except (OSError, ValueError, UnicodeError, RecursionError) as exc:
        print("Static catalog refused:", str(exc)[:200], file=sys.stderr)
        return 1
    print("Static catalog validated; no publication or runtime install performed.")
    return 0

if __name__ == "__main__":
    sys.exit(main())
