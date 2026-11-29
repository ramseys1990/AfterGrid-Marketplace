import copy
import hashlib
import json
from pathlib import Path
import tempfile
import unittest

from tools.catalog import build, canonical, validate_catalog
from tools.validate import ROOT

TIME = "2026-11-28T00:00:00Z"
LATER = "2026-11-29T00:00:00Z"

class CatalogChecks(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.template = json.loads((ROOT / "templates/manifest.example.json").read_text())
        self.payload = json.loads((ROOT / "tests/fixtures/theme.json").read_text())
        self.review = self.submission("community.example.alpha")

    def submission(self, package_id, package_version="1.0.0", name=None):
        payload = copy.deepcopy(self.payload)
        manifest = copy.deepcopy(self.template)
        payload["theme"]["id"] = package_id
        payload["version"] = package_version
        manifest.update(id=package_id, version=package_version)
        if name is not None:
            payload["theme"]["name"] = manifest["name"] = name
        raw = json.dumps(payload).encode()
        manifest["artifact"].update(size_bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())
        path = self.root / "themes" / package_id / package_version
        path.mkdir(parents=True, exist_ok=True)
        (path / "theme.json").write_bytes(raw)
        raw_manifest = json.dumps(manifest).encode()
        (path / "manifest.json").write_bytes(raw_manifest)
        return dict(id=package_id, version=package_version, source_commit="a"*40,
                    manifest_sha256=hashlib.sha256(raw_manifest).hexdigest())

    def initial(self):
        return build(self.root, [self.review], 1, TIME)

    def test_deterministic_order(self):
        other = self.submission("community.example.beta")
        a = build(self.root, [other, self.review], 1, TIME)
        b = build(self.root, [self.review, other], 1, TIME)
        self.assertEqual(canonical(a), canonical(b))
        self.assertEqual(len(a["packages"]), 2)

    def test_unreviewed_not_listed(self):
        self.submission("community.example.beta")
        self.assertEqual(len(self.initial()["packages"]), 1)

    def test_duplicate_review(self):
        with self.assertRaises(ValueError):
            build(self.root, [self.review, self.review], 1, TIME)

    def test_tampered_review_hash(self):
        self.review["manifest_sha256"] = "0"*64
        with self.assertRaises(ValueError): self.initial()

    def test_tampered_artifact(self):
        path = self.root / "themes" / self.review["id"] / self.review["version"] / "theme.json"
        path.write_bytes(path.read_bytes() + b" ")
        with self.assertRaises(ValueError): self.initial()

    def test_reject_traversal(self):
        self.review["id"] = "../bad"
        with self.assertRaises(ValueError): self.initial()

    def test_reject_symlink_parent(self):
        p = self.root / "themes" / self.review["id"]
        moved = self.root / "moved"
        p.rename(moved)
        p.symlink_to(moved, target_is_directory=True)
        with self.assertRaises(ValueError): self.initial()

    def test_revision_must_advance(self):
        previous = self.initial()
        for revision, stamp in ((1,LATER), (3,LATER), (2,TIME)):
            with self.subTest(revision=revision, stamp=stamp):
                with self.assertRaises(ValueError):
                    build(self.root, [self.review], revision, stamp, previous)

    def test_first_revision_requires_history(self):
        with self.assertRaises(ValueError): build(self.root, [self.review], 2, LATER)

    def test_delisting_preserves_history_and_prevents_reuse(self):
        first = self.initial()
        second = build(self.root, [], 2, LATER, first)
        self.assertEqual(second["packages"], [])
        self.assertEqual(second["history"], first["history"])
        changed = self.submission(self.review["id"], name="Different")
        with self.assertRaises(ValueError):
            build(self.root, [changed], 3, "2026-11-30T00:00:00Z", second)

    def test_new_version_allowed(self):
        previous = self.initial()
        new = self.submission(self.review["id"], "1.1.0")
        result = build(self.root, [new], 2, LATER, previous)
        self.assertEqual(len(result["history"]), 2)

    def test_catalog_target_tampering(self):
        catalog = self.initial()
        catalog["packages"][0]["target"] = "themes/" + "0"*64 + ".json"
        with self.assertRaises(ValueError): validate_catalog(catalog)

    def test_catalog_history_tampering(self):
        catalog = self.initial()
        catalog["history"] = []
        with self.assertRaises(ValueError): validate_catalog(catalog)

    def test_reject_invalid_date(self):
        with self.assertRaises(ValueError):
            build(self.root, [self.review], 1, "2026-02-31T00:00:00Z")

if __name__ == "__main__":
    unittest.main()
