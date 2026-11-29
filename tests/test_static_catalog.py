import copy
from pathlib import Path
import tempfile
import unittest

from tools.catalog import canonical
from tools.static_catalog import envelope, validate_index, verify_directory, stage
from tools.validate import ROOT
import test_release_inputs

class StaticCatalogChecks(unittest.TestCase):
    setUp = test_release_inputs.ReleaseInputsChecks.setUp
    git = test_release_inputs.ReleaseInputsChecks.git
    commit = test_release_inputs.ReleaseInputsChecks.commit

    def staged(self):
        output = self.repo / "staged"
        result = stage(self.repo, self.source, [self.review], 1,
                       "2026-11-28T00:00:00Z", [], None, output)
        return output, result

    def test_static_stage(self):
        path, result = self.staged()
        self.assertEqual(verify_directory(path), result)
        self.assertEqual((path / result["catalog"]["packages"][0]["target"]).read_bytes(), self.theme)

    def test_static_target_tampering(self):
        path, result = self.staged()
        target = path / result["catalog"]["packages"][0]["target"]
        target.write_bytes(b"x" + self.theme[1:])
        with self.assertRaises(ValueError): verify_directory(path)

    def test_static_extra_file(self):
        path, result = self.staged()
        (path / "extra").write_text("unexpected")
        with self.assertRaises(ValueError): verify_directory(path)

    def test_static_missing_target(self):
        path, result = self.staged()
        (path / result["catalog"]["packages"][0]["target"]).unlink()
        with self.assertRaises(ValueError): verify_directory(path)

    def test_static_mismatched_advisory(self):
        _, result = self.staged()
        result["advisory"]["revision"] = 2
        with self.assertRaises(ValueError): validate_index(result)

    def test_static_delist_and_revoke(self):
        _, first = self.staged()
        entry = first["catalog"]["packages"][0]["manifest"]
        row = {"id": entry["id"], "version": entry["version"],
               "artifact_sha256": entry["artifact"]["sha256"], "reason": "Fixture"}
        path = self.repo / "next"
        second = stage(self.repo, self.source, [], 2, "2026-11-29T00:00:00Z",
                       [row], first, path)
        self.assertEqual(verify_directory(path, first), second)
        with self.assertRaises(ValueError): validate_index(first, second)
        self.assertEqual(second["catalog"]["packages"], [])

    def test_static_rewrite_same_revision(self):
        _, first = self.staged()
        modified = copy.deepcopy(first["catalog"])
        modified["generated_at"] = "2026-11-30T00:00:00Z"
        with self.assertRaises(ValueError): validate_index(envelope(modified, []), first)

    def test_static_bootstrap_index(self):
        result = verify_directory(ROOT / "catalog")
        self.assertEqual(result["catalog"]["schema_version"], 1)

if __name__ == "__main__":
    unittest.main()
