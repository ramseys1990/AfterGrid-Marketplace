"""Adapter for pinned collection validator; publisher uses its existing theme checker."""
try:
    from .content_index import fields, integer, key, text, version, match, stamp, canonical, digest, SHA, COMMIT
    from .static_catalog import validate_index as validate
except ImportError:
    from content_index import fields, integer, key, text, version, match, stamp, canonical, digest, SHA, COMMIT
    from static_catalog import validate_index as validate

def fail(message="Invalid collection catalog"):
    raise ValueError(message)
