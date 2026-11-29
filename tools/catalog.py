"""Build a deterministic, unsigned catalog candidate from explicit review records.

This tool does not publish, fetch, sign, or grant trust. Only theme v1 is supported.
"""
import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import re
import sys

from jsonschema import Draft202012Validator

if __package__:
    from .validate import ROOT, read_json, unique, reject_constant, validate, version
else:
    from validate import ROOT, read_json, unique, reject_constant, validate, version

MAX_BYTES = 1024 * 1024
MAX_PACKAGES = 256
ID = re.compile(r"community\.[a-z0-9]+(?:[.-][a-z0-9]+)*")
VER = re.compile(r"(?:0|[1-9][0-9]{0,5})(?:\.(?:0|[1-9][0-9]{0,5})){2}")
HEX = re.compile(r"[a-f0-9]{64}")
COMMIT = re.compile(r"[a-f0-9]{40}")
STAMP = re.compile(r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z")

def match(pattern, value):
    return isinstance(value, str) and bool(pattern.fullmatch(value))

def canonical(value):
    return (json.dumps(value, ensure_ascii=True, sort_keys=True, separators=(",", ":"),
                       allow_nan=False) + "\n").encode("ascii")

def digest(raw):
    return hashlib.sha256(raw).hexdigest()

def read_bounded(path):
    path = Path(path)
    if path.is_symlink() or not path.is_file():
        raise ValueError("expected regular file")
    with path.open("rb") as stream:
        raw = stream.read(MAX_BYTES + 1)
    if len(raw) > MAX_BYTES:
        raise ValueError("metadata exceeds size limit")
    return json.loads(raw.decode("utf-8"), object_pairs_hook=unique,
                      parse_constant=reject_constant)

def timestamp(value):
    if not match(STAMP, value):
        raise ValueError("timestamp must be UTC YYYY-MM-DDTHH:MM:SSZ")
    return datetime.strptime(value, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc)

def directory_under(root, package_id, package_version):
    p = Path(root)
    for part in ("themes", package_id, package_version):
        if p.is_symlink() or not p.is_dir():
            raise ValueError("unsafe source directory")
        p = p / part
    if p.is_symlink() or not p.is_dir():
        raise ValueError("unsafe submission directory")
    return p

def identity(entry):
    return entry["manifest"]["id"], entry["manifest"]["version"]

def schema(name):
    return json.loads((ROOT / "schemas" / name).read_text(encoding="utf-8"))

def validate_catalog(catalog):
    errors = list(Draft202012Validator(schema("catalog-candidate-v1.schema.json")).iter_errors(catalog))
    if errors:
        raise ValueError("catalog schema mismatch: " + errors[0].message[:160])
    if type(catalog["schema_version"]) is not int or type(catalog["revision"]) is not int:
        raise ValueError("catalog integer fields must be integers")
    timestamp(catalog["generated_at"])
    identities = set()
    history = {}
    for record in catalog["history"]:
        key = record["id"], record["version"]
        if key in history:
            raise ValueError("duplicate history identity")
        history[key] = (record["manifest_sha256"], record["artifact_sha256"])
    for entry in catalog["packages"]:
        manifest = entry["manifest"]
        errors = list(Draft202012Validator(schema("theme-manifest-v1.schema.json")).iter_errors(manifest))
        if errors:
            raise ValueError("invalid embedded source manifest")
        if any(type(x) is not int for x in (manifest["schema_version"], manifest["compatibility"]["theme_api"], manifest["artifact"]["size_bytes"])):
            raise ValueError("manifest integer fields must be integers")
        comp = manifest["compatibility"]
        if version(comp["core_min"]) >= version(comp["core_max_exclusive"]):
            raise ValueError("invalid compatibility range")
        key = identity(entry)
        if key in identities:
            raise ValueError("duplicate package identity")
        identities.add(key)
        sha = manifest["artifact"]["sha256"]
        if entry["target"] != "themes/" + sha + ".json":
            raise ValueError("unexpected target path")
        if history.get(key) != (entry["manifest_sha256"], sha):
            raise ValueError("missing or inconsistent history")
    return catalog

def build(root, review, revision, generated_at, previous=None):
    now = timestamp(generated_at)
    if type(revision) is not int or not 1 <= revision <= 2147483647:
        raise ValueError("invalid revision")
    if not isinstance(review, list) or len(review) > MAX_PACKAGES:
        raise ValueError("invalid review records")
    history = {}
    if previous is not None:
        validate_catalog(previous)
        if revision != previous["revision"] + 1 or now <= timestamp(previous["generated_at"]):
            raise ValueError("revision and timestamp must advance")
        history = {(x["id"], x["version"]): (x["manifest_sha256"], x["artifact_sha256"]) for x in previous["history"]}
    elif revision != 1:
        raise ValueError("first revision must be 1; previous catalog required")
    packages = []
    seen = set()
    for item in review:
        if not isinstance(item, dict) or set(item) != {"id", "version", "source_commit", "manifest_sha256"}:
            raise ValueError("invalid review record")
        package_id, package_version = item["id"], item["version"]
        if not match(ID, package_id) or len(package_id) > 64 or not match(VER, package_version) or not match(COMMIT, item["source_commit"]) or not match(HEX, item["manifest_sha256"]):
            raise ValueError("invalid review identity")
        key = package_id, package_version
        if key in seen:
            raise ValueError("duplicate review identity")
        seen.add(key)
        path = directory_under(root, *key)
        manifest = validate(path)
        raw, reread = read_json(path / "manifest.json")
        if reread != manifest or digest(raw) != item["manifest_sha256"]:
            raise ValueError("reviewed manifest bytes differ")
        if (manifest["id"], manifest["version"]) != key:
            raise ValueError("source path and manifest differ")
        sha = manifest["artifact"]["sha256"]
        record = digest(raw), sha
        if key in history and history[key] != record:
            raise ValueError("immutable package version changed")
        history[key] = record
        packages.append({"manifest": manifest, "source_commit": item["source_commit"],
                         "manifest_sha256": record[0], "target": "themes/" + sha + ".json"})
    catalog = {"schema_version": 1, "revision": revision, "generated_at": generated_at,
               "packages": sorted(packages, key=lambda e: (identity(e)[0], version(identity(e)[1]))),
               "history": [{"id": k[0], "version": k[1], "manifest_sha256": v[0], "artifact_sha256": v[1]}
                           for k, v in sorted(history.items(), key=lambda e: (e[0][0], version(e[0][1]))) ]}
    validate_catalog(catalog)
    if len(canonical(catalog)) > MAX_BYTES:
        raise ValueError("candidate exceeds size limit")
    return catalog

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source-root", type=Path, required=True)
    parser.add_argument("--review", type=Path, required=True)
    parser.add_argument("--revision", type=int, required=True)
    parser.add_argument("--generated-at", required=True)
    parser.add_argument("--previous", type=Path)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    try:
        candidate = build(args.source_root, read_bounded(args.review), args.revision,
                          args.generated_at, read_bounded(args.previous) if args.previous else None)
        with args.output.open("xb") as stream:
            stream.write(canonical(candidate))
    except (OSError, ValueError, UnicodeError, RecursionError) as exc:
        print("Catalog candidate refused:", str(exc)[:200], file=sys.stderr)
        return 1
    print("Unsigned catalog candidate created; not trusted or published.")
    return 0

if __name__ == "__main__":
    sys.exit(main())
