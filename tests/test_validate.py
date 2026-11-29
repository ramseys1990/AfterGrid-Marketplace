import hashlib
import json
from pathlib import Path
import tempfile
import unittest

from tools.validate import ROOT, validate

class SourceChecks(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.path = Path(self.temp.name)
        self.raw = (ROOT / "tests/fixtures/theme.json").read_bytes()
        (self.path / "theme.json").write_bytes(self.raw)
        self.manifest = json.loads((ROOT / "templates/manifest.example.json").read_text())
        self.manifest["artifact"].update(size_bytes=len(self.raw), sha256=hashlib.sha256(self.raw).hexdigest())
        self.write()

    def write(self):
        (self.path / "manifest.json").write_text(json.dumps(self.manifest))

    def test_valid_source(self):
        self.assertEqual(validate(self.path)["id"], self.manifest["id"])

    def test_bad_digest(self):
        self.manifest["artifact"]["sha256"] = "0" * 64
        self.write()
        with self.assertRaises(ValueError): validate(self.path)

    def test_bad_type(self):
        self.manifest["type"] = "module"
        self.write()
        with self.assertRaises(ValueError): validate(self.path)

    def test_traversal(self):
        self.manifest["artifact"]["file"] = "../theme.json"
        self.write()
        with self.assertRaises(ValueError): validate(self.path)

    def test_duplicate_key(self):
        (self.path / "manifest.json").write_text('{"id":"one","id":"two"}')
        with self.assertRaises(ValueError): validate(self.path)

    def test_mismatched_id(self):
        self.manifest["id"] = "community.other"
        self.write()
        with self.assertRaises(ValueError): validate(self.path)

    def test_empty_range(self):
        self.manifest["compatibility"]["core_max_exclusive"] = "1.1.0"
        self.write()
        with self.assertRaises(ValueError): validate(self.path)

    def test_extra_file(self):
        (self.path / "script.sh").write_text("not allowed")
        with self.assertRaises(ValueError): validate(self.path)

    def test_symlink(self):
        (self.path / "theme.json").unlink()
        (self.path / "theme.json").symlink_to(ROOT / "tests/fixtures/theme.json")
        with self.assertRaises(ValueError): validate(self.path)

if __name__ == "__main__":
    unittest.main()
