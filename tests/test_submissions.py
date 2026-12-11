"""Check real source submissions, not only synthetic fixtures."""
import unittest

from tools.validate import ROOT, validate

class SubmissionChecks(unittest.TestCase):
    def test_all_theme_sources(self):
        root = ROOT / "themes"
        self.assertTrue(root.is_dir() and not root.is_symlink())
        checked = []
        for ident in sorted(root.iterdir()):
            self.assertTrue(ident.is_dir() and not ident.is_symlink())
            for version in sorted(ident.iterdir()):
                with self.subTest(package=ident.name, version=version.name):
                    manifest = validate(version)
                    self.assertEqual(manifest["id"], ident.name)
                    self.assertEqual(manifest["version"], version.name)
                    checked.append((ident.name, version.name))
        self.assertIn(("community.aftergrid.expedition", "1.0.0"), checked)

    def test_all_content_sources(self):
        from tools.validate_content import validate as validate_content
        from tools.content_index import canonical, validate_manifest
        root = ROOT / "content"
        self.assertTrue(root.is_dir() and not root.is_symlink())
        checked = []
        for ident in sorted(root.iterdir()):
            self.assertTrue(ident.is_dir() and not ident.is_symlink())
            for version in sorted(ident.iterdir()):
                with self.subTest(package=ident.name, version=version.name):
                    manifest = validate_content(version)
                    self.assertEqual(validate_manifest(manifest), manifest)
                    self.assertEqual(manifest["id"], ident.name)
                    self.assertEqual(manifest["version"], version.name)
                    self.assertEqual((version/"manifest.json").read_bytes(),canonical(manifest))
                    checked.append((ident.name,version.name))
        self.assertIn(("community.aftergrid.wikipedia-knots","1.0.0"),checked)
        self.assertIn(("community.aftergrid.wikipedia-climate","1.0.0"),checked)


    def test_all_collection_sources(self):
        from tools.collection_index import validate_manifest
        from tools.content_index import canonical, digest, version
        import json

        root = ROOT / "collections"
        self.assertTrue(root.is_dir() and not root.is_symlink())
        for ident in sorted(root.iterdir()):
            self.assertTrue(ident.is_dir() and not ident.is_symlink())
            for revision in sorted(ident.iterdir()):
                with self.subTest(package=ident.name, version=revision.name):
                    self.assertTrue(revision.is_dir() and not revision.is_symlink())
                    self.assertEqual({p.name for p in revision.iterdir()}, {"manifest.json"})
                    path = revision / "manifest.json"
                    self.assertFalse(path.is_symlink())
                    raw = path.read_bytes()
                    manifest = validate_manifest(json.loads(raw))
                    self.assertEqual(raw, canonical(manifest))
                    self.assertEqual(manifest["id"], ident.name)
                    self.assertEqual(manifest["version"], revision.name)
                    for item in manifest["items"]:
                        kind = "themes" if item["type"] == "theme" else "content"
                        source = ROOT / kind / item["id"] / item["version"] / "manifest.json"
                        member_raw = source.read_bytes()
                        member = json.loads(member_raw)
                        self.assertEqual(digest(member_raw), item["manifest_sha256"])
                        self.assertEqual(member["id"], item["id"])
                        self.assertEqual(member["version"], item["version"])
                        self.assertEqual(member["type"], item["type"])
                        self.assertLessEqual(version(member["compatibility"]["core_min"]),
                                             version(manifest["compatibility"]["core_min"]))
                        self.assertLessEqual(version(manifest["compatibility"]["core_max_exclusive"]),
                                             version(member["compatibility"]["core_max_exclusive"]))
