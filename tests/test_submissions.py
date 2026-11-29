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
