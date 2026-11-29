"""Validate bounded M2 source metadata offline; no network, publish or execution."""
import argparse
from datetime import date, datetime
import json
import math
from pathlib import Path
import re
import sys
from urllib.parse import urlsplit

from jsonschema import Draft202012Validator

if __package__:
    from .validate import ROOT, read_json, version
else:
    from validate import ROOT, read_json, version

SCHEMA = json.loads((ROOT/"schemas/content-manifest-v1.schema.json").read_text(encoding="utf-8"))
VALIDATOR = Draft202012Validator(SCHEMA)
ROUTING_REGIONS = {
    "sc":"north-america/us/south-carolina", "nc":"north-america/us/north-carolina",
    "ga":"north-america/us/georgia", "tn":"north-america/us/tennessee",
    "va":"north-america/us/virginia", "fl":"north-america/us/florida",
    "liechtenstein":"europe/liechtenstein",
}

def validate_manifest(manifest, today=None):
    """Return validated metadata, not evidence that upstream bytes are available."""
    today = today or date.today()
    errors = list(VALIDATOR.iter_errors(manifest))
    if errors:
        raise ValueError("Content manifest schema mismatch: "+errors[0].message[:160])
    if type(manifest["schema_version"]) is not int or type(manifest["compatibility"]["content_api"]) is not int:
        raise ValueError("Schema/API versions must be integers")
    for field in ("name","description","publisher","license","attribution","region"):
        value=manifest[field]
        if not value.strip() or any(ord(c)<32 or 127<=ord(c)<=159 or 0xd800<=ord(c)<=0xdfff for c in value):
            raise ValueError("Blank or invalid display metadata")
    comp=manifest["compatibility"]
    if version(comp["core_min"])>=version(comp["core_max_exclusive"]):
        raise ValueError("Empty compatibility range")
    source=manifest["source_url"]
    u=urlsplit(source)
    if u.scheme!="https" or not u.hostname or u.username is not None or u.password is not None or any(ord(c)<33 or ord(c)==127 for c in source):
        raise ValueError("Invalid informational source URL")
    # The source URL is NEVER a transfer destination. The native provider
    # derives its own URL from the typed parameters below.
    a=manifest["acquisition"]
    if a["kind"]=="kiwix-zim":
        key=a["key"]
        if type(a["size_bytes"]) is not int or not re.fullmatch(r"/zim/[A-Za-z0-9_.-]+/[A-Za-z0-9][A-Za-z0-9_.-]{0,239}\.zim",key) or any(part in (".","..") for part in key.split("/")):
            raise ValueError("Invalid exact archive metadata")
        if date.fromisoformat(a["upstream_date"])>today:
            raise ValueError("Archive date cannot be in the future")
    elif a["kind"]=="protomaps-extract":
        if type(a["zoom"]) is not int:
            raise ValueError("Zoom must be an integer")
        build=datetime.strptime(a["build"],"%Y%m%d").date()
        if build.year<2024 or build>today:
            raise ValueError("Invalid build date")
        bbox=a["bbox"]
        if not all(type(v) in (int,float) and -180<=v<=180 and math.isfinite(v) for v in bbox):
            raise ValueError("Invalid bounding box")
        west,south,east,north=bbox
        if not -180<=west<east<=180 or not -85<=south<north<=85 or east-west>25 or north-south>25 or (east-west)*(north-south)>200:
            raise ValueError("Select a smaller non-crossing native map region")
    elif a["kind"]=="geofabrik-routing":
        if a["region"] not in ROUTING_REGIONS:
            raise ValueError("Unsupported native routing region")
    else:
        raise ValueError("Unsupported content importer")
    return manifest

def validate(directory):
    directory=Path(directory)
    if directory.is_symlink() or not directory.is_dir() or {p.name for p in directory.iterdir()}!={"manifest.json"}:
        raise ValueError("Content submission must contain only manifest.json")
    _,manifest=read_json(directory/"manifest.json")
    return validate_manifest(manifest)

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory",type=Path)
    args=parser.parse_args()
    try:
        manifest=validate(args.directory)
    except (ValueError,OSError,UnicodeError,RecursionError,OverflowError) as exc:
        print("Content metadata refused:",str(exc)[:200],file=sys.stderr)
        return 1
    print("Content source metadata validated (not a published pack or verified upstream file):",manifest["id"])
    return 0

if __name__=="__main__":
    sys.exit(main())
