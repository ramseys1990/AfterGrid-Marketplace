"""Every catalog target must match the reviewed immutable Git source."""
import subprocess
import unittest

from tools.catalog import digest, read_bounded
from tools.release_inputs import exact_commit, git, package_bytes
from tools.static_catalog import verify_directory
from tools.validate import ROOT, read_json

class PublishedSourceChecks(unittest.TestCase):
    def test_catalog_matches_reviewed_git_blobs(self):
        index = verify_directory(ROOT / "catalog")
        head = git(ROOT, "rev-parse", "HEAD").decode().strip()
        exact_commit(ROOT, head)
        for entry in index["catalog"]["packages"]:
            m = entry["manifest"]
            with self.subTest(id=m["id"], version=m["version"]):
                source = exact_commit(ROOT, entry["source_commit"])
                git(ROOT, "merge-base", "--is-ancestor", source, head)
                approved = package_bytes(ROOT, source, m["id"], m["version"])
                current = package_bytes(ROOT, head, m["id"], m["version"])
                self.assertEqual(approved, current)
                self.assertEqual(digest(approved[b"manifest.json"]), entry["manifest_sha256"])
                raw, parsed = read_json(ROOT / "themes" / m["id"] / m["version"] / "manifest.json")
                self.assertEqual(raw, approved[b"manifest.json"])
                self.assertEqual(parsed, m)
                self.assertEqual((ROOT / "catalog" / entry["target"]).read_bytes(), approved[b"theme.json"])
