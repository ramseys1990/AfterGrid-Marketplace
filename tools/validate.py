"""Offline source submission checks; never publishes, downloads or executes payloads."""
import argparse
import hashlib
import json
from pathlib import Path
import sys

from jsonschema import Draft202012Validator

if __package__:
    from .reference_core_theme import parse as parse_core_theme
else:
    from reference_core_theme import parse as parse_core_theme

ROOT = Path(__file__).resolve().parents[1]
LIMIT = 16384

def unique(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("duplicate JSON key")
        result[key] = value
    return result

def reject_constant(value):
    raise ValueError("invalid JSON constant")

def read_json(path):
    if path.is_symlink() or not path.is_file():
        raise ValueError("expected regular non-symlink file")
    with path.open("rb") as handle:
        raw = handle.read(LIMIT + 1)
    if len(raw) > LIMIT:
        raise ValueError("file exceeds 16 KiB")
    return raw, json.loads(raw.decode("utf-8"), object_pairs_hook=unique,
                           parse_constant=reject_constant)

def version(value):
    return tuple(map(int, value.split(".")))

def validate(directory):
    directory = Path(directory)
    if directory.is_symlink() or not directory.is_dir():
        raise ValueError("expected a submission directory")
    if {p.name for p in directory.iterdir()} != {"manifest.json", "theme.json"}:
        raise ValueError("unexpected submission files")
    _, manifest = read_json(directory / "manifest.json")
    schema = json.loads((ROOT / "schemas/theme-manifest-v1.schema.json").read_text())
    errors = list(Draft202012Validator(schema).iter_errors(manifest))
    if errors:
        raise ValueError("manifest schema mismatch: " + errors[0].message[:160])
    if type(manifest["schema_version"]) is not int or type(manifest["compatibility"]["theme_api"]) is not int or type(manifest["artifact"]["size_bytes"]) is not int:
        raise ValueError("integer fields must be integers")
    if any(not manifest[k].strip() for k in ("name", "description", "publisher", "license")):
        raise ValueError("blank metadata")
    comp = manifest["compatibility"]
    if version(comp["core_min"]) >= version(comp["core_max_exclusive"]):
        raise ValueError("empty compatibility range")
    raw, payload = read_json(directory / "theme.json")
    artifact = manifest["artifact"]
    if len(raw) != artifact["size_bytes"] or hashlib.sha256(raw).hexdigest() != artifact["sha256"]:
        raise ValueError("artifact identity mismatch")
    if not isinstance(payload, dict) or not isinstance(payload.get("theme"), dict):
        raise ValueError("invalid theme envelope")
    if (type(payload.get("schema_version")) is not int or payload["schema_version"] != 1
            or type(payload.get("theme_api")) is not int or payload["theme_api"] != 1
            or any(payload.get(k) != manifest[k] for k in ("version", "license"))
            or any(payload["theme"].get(k) != manifest[k] for k in ("id", "name"))):
        raise ValueError("manifest/payload mismatch")
    parse_core_theme(raw)
    return manifest

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    args = parser.parse_args()
    try:
        manifest = validate(args.directory)
    except (OSError, ValueError, UnicodeError, RecursionError) as exc:
        print("Source validation failed:", str(exc)[:200], file=sys.stderr)
        return 1
    print("Source metadata, bytes and pinned reference theme parser verified (not publication or runtime acceptance):", manifest["id"])
    return 0

if __name__ == "__main__":
    sys.exit(main())
