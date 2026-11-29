import hashlib
import json
from pathlib import Path
import subprocess
import tempfile
import unittest

from tools.release_inputs import prepare
from tools.validate import ROOT

STAMP = "2026-11-28T00:00:00Z"

class ReleaseInputsChecks(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.repo = Path(self.temp.name)
        self.git("init", "-q", "-b", "main")
        self.git("config", "user.name", "Fixture")
        self.git("config", "user.email", "fixture@example.invalid")
        self.manifest = json.loads((ROOT / "templates/manifest.example.json").read_text())
        self.theme = (ROOT / "tests/fixtures/theme.json").read_bytes()
        self.manifest["artifact"].update(size_bytes=len(self.theme),
                                         sha256=hashlib.sha256(self.theme).hexdigest())
        self.path = self.repo / "themes" / self.manifest["id"] / self.manifest["version"]
        self.path.mkdir(parents=True)
        self.raw = json.dumps(self.manifest).encode()
        (self.path / "manifest.json").write_bytes(self.raw)
        (self.path / "theme.json").write_bytes(self.theme)
        self.source = self.commit()
        self.review = dict(id=self.manifest["id"], version=self.manifest["version"],
                           source_commit=self.source, manifest_sha256=hashlib.sha256(self.raw).hexdigest())

    def git(self, *args):
        return subprocess.check_output(["git", "-C", str(self.repo), *args],
                                       stderr=subprocess.DEVNULL).decode().strip()

    def commit(self):
        self.git("add", "-A")
        self.git("commit", "-qm", "fixture", "--allow-empty")
        return self.git("rev-parse", "HEAD")

    def test_verified_git_blob_targets(self):
        release = self.commit()
        catalog, targets = prepare(self.repo, release, [self.review], 1, STAMP)
        self.assertEqual(targets[catalog["packages"][0]["target"]], self.theme)
        self.assertEqual(catalog["packages"][0]["source_commit"], self.source)

    def test_uncommitted_worktree_ignored(self):
        (self.path / "theme.json").write_text("not reviewed")
        catalog, targets = prepare(self.repo, self.source, [self.review], 1, STAMP)
        self.assertEqual(targets[catalog["packages"][0]["target"]], self.theme)

    def test_changed_release_bytes_refused(self):
        (self.path / "theme.json").write_bytes(self.theme + b" ")
        release = self.commit()
        with self.assertRaises(ValueError): prepare(self.repo, release, [self.review], 1, STAMP)

    def test_wrong_manifest_hash_refused(self):
        self.review["manifest_sha256"] = "0" * 64
        with self.assertRaises(ValueError): prepare(self.repo, self.source, [self.review], 1, STAMP)

    def test_unrelated_source_commit_refused(self):
        release = self.source
        self.git("switch", "-qc", "unreviewed")
        self.review["source_commit"] = self.commit()
        with self.assertRaises(ValueError): prepare(self.repo, release, [self.review], 1, STAMP)

    def test_symlink_in_git_refused(self):
        (self.path / "theme.json").unlink()
        (self.path / "theme.json").symlink_to("manifest.json")
        release = self.commit()
        self.review["source_commit"] = release
        with self.assertRaises(ValueError): prepare(self.repo, release, [self.review], 1, STAMP)

    def test_extra_source_file_refused(self):
        (self.path / "extra.py").write_text("not allowed")
        release = self.commit()
        self.review["source_commit"] = release
        with self.assertRaises(ValueError): prepare(self.repo, release, [self.review], 1, STAMP)

    def test_symbolic_commit_ref_refused(self):
        with self.assertRaises(ValueError): prepare(self.repo, "HEAD", [self.review], 1, STAMP)

    def test_duplicate_approval_refused(self):
        with self.assertRaises(ValueError): prepare(self.repo, self.source, [self.review, self.review], 1, STAMP)

if __name__ == "__main__":
    unittest.main()
