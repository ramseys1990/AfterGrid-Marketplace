"""Validate a bounded cumulative revocation document paired with a catalog.

Call only on a validated static index from the curated origin, or authenticated TUF targets.
This module does not authenticate input, perform network access or remove data.
"""
import json

if __package__:
    from .catalog import MAX_BYTES, canonical, digest, identity, validate_catalog, timestamp, ID, VER, HEX, match, unique, reject_constant
else:
    from catalog import MAX_BYTES, canonical, digest, identity, validate_catalog, timestamp, ID, VER, HEX, match, unique, reject_constant

ADVISORY_TARGET = "catalog/advisories.json"
MAX_REVOKED = 4096

def parse_document(raw):
    if not isinstance(raw, bytes) or len(raw) > MAX_BYTES:
        raise ValueError("invalid advisory bytes")
    try:
        return json.loads(raw.decode("utf-8"), object_pairs_hook=unique,
                          parse_constant=reject_constant)
    except (UnicodeError, RecursionError, ValueError) as exc:
        raise ValueError("invalid advisory JSON") from exc

def valid_reason(value):
    return (isinstance(value, str) and 0 < len(value) <= 240 and bool(value.strip())
            and not any(ord(c) < 32 or 127 <= ord(c) <= 159 or 0xD800 <= ord(c) <= 0xDFFF for c in value))

def key(record):
    return record["id"], record["version"]

def validate_pair(catalog, advisory):
    validate_catalog(catalog)
    if not isinstance(advisory, dict) or set(advisory) != {"schema_version", "revision", "catalog_sha256", "revoked"}:
        raise ValueError("invalid advisory fields")
    if (type(advisory["schema_version"]) is not int or advisory["schema_version"] != 1
            or type(advisory["revision"]) is not int or advisory["revision"] != catalog["revision"]
            or advisory["catalog_sha256"] != digest(canonical(catalog))):
        raise ValueError("advisories and catalog do not match")
    rows = advisory["revoked"]
    if not isinstance(rows, list) or len(rows) > MAX_REVOKED:
        raise ValueError("invalid revocations")
    history = {key(x): x["artifact_sha256"] for x in catalog["history"]}
    listed = {identity(x) for x in catalog["packages"]}
    revoked = set()
    for row in rows:
        if not isinstance(row, dict) or set(row) != {"id", "version", "artifact_sha256", "reason"}:
            raise ValueError("invalid revocation fields")
        if (not match(ID, row["id"]) or len(row["id"]) > 64 or not match(VER, row["version"])
                or not match(HEX, row["artifact_sha256"]) or not valid_reason(row["reason"])):
            raise ValueError("invalid revocation identity or reason")
        k = key(row)
        if k in revoked or history.get(k) != row["artifact_sha256"] or k in listed:
            raise ValueError("revoked version must be unique, historical and delisted")
        revoked.add(k)
    if len(canonical(advisory)) > MAX_BYTES:
        raise ValueError("advisory exceeds size limit")
    return revoked

def validate_transition(previous_catalog, previous_advisory, catalog, advisory):
    before = validate_pair(previous_catalog, previous_advisory)
    after = validate_pair(catalog, advisory)
    if catalog["revision"] <= previous_catalog["revision"] or timestamp(catalog["generated_at"]) <= timestamp(previous_catalog["generated_at"]):
        raise ValueError("catalog revision and timestamp must advance")
    old_history = {key(x): (x["manifest_sha256"], x["artifact_sha256"]) for x in previous_catalog["history"]}
    new_history = {key(x): (x["manifest_sha256"], x["artifact_sha256"]) for x in catalog["history"]}
    if any(new_history.get(k) != v for k, v in old_history.items()):
        raise ValueError("historical package identity changed")
    if not before <= after:
        raise ValueError("previous revocation disappeared")
    return after

def make_advisory(catalog, revoked):
    if not isinstance(revoked, list):
        raise ValueError("revocations must be a list")
    result = {"schema_version": 1, "revision": catalog["revision"],
              "catalog_sha256": digest(canonical(catalog)), "revoked": revoked}
    validate_pair(catalog, result)
    result["revoked"] = sorted(revoked, key=key)
    return result

def blocked(catalog, advisory, package_id, package_version):
    """Install/update admission only: a revoked version is never offered.

    Unlisted versions are also not eligible for new installation. Installed
    resources remain untouched; core must separately obtain fresh catalog state from its configured trust boundary.
    """
    revoked = validate_pair(catalog, advisory)
    k = package_id, package_version
    if k in revoked:
        return "revoked"
    if not any(identity(x) == k for x in catalog["packages"]):
        return "not-listed"
    return None
