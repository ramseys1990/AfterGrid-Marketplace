import copy
import json
from pathlib import Path
import tempfile
import unittest

from tools import contributor_check as kit, content_index as c
ROOT=Path(__file__).resolve().parents[1]

class ContributorKit(unittest.TestCase):
    def test_theme_manifest_uses_exact_export_bytes(self):
        source=ROOT/"themes/community.aftergrid.expedition/1.0.0"
        raw=(source/"theme.json").read_bytes()
        with tempfile.TemporaryDirectory() as directory:
            path=Path(directory)
            (path/"theme.json").write_bytes(raw)
            manifest=kit.theme_manifest(path/"theme.json","https://example.invalid/theme","0.8.26","1.2.0")
            (path/"manifest.json").write_bytes(c.canonical(manifest))
            self.assertEqual(kit.check("theme",path,ROOT),manifest)
            self.assertEqual(manifest["artifact"]["sha256"],c.digest(raw))
            payload=json.loads(raw);payload["license"]="Private"
            (path/"theme.json").write_bytes(c.canonical(payload))
            with self.assertRaises(ValueError):
                kit.theme_manifest(path/"theme.json","https://example.invalid/theme","0.8.26","1.2.0")
    def test_content_and_collection_exact_exports(self):
        # A collection export must reference current listings, not retired
        # revisions. Read the current catalog while still checking exact bytes.
        for kind,folder,index,ident in (
            ("content","content","content-catalog","community.aftergrid.wikipedia-knots"),
            ("collection","collections","collection-catalog","community.aftergrid.offline-reference-starter"),
        ):
            rows=json.loads((ROOT/index/"index.json").read_bytes())["catalog"]["packages"]
            row=next(e for e in rows if e["manifest"]["id"]==ident)
            source=ROOT/folder/ident/row["manifest"]["version"]/"manifest.json"
            raw=source.read_bytes()
            self.assertEqual(c.digest(raw),row["manifest_sha256"])
            with tempfile.TemporaryDirectory() as directory:
                path=Path(directory);target=path/"manifest.json";target.write_bytes(raw)
                manifest=kit.check(kind,path,ROOT)
                self.assertEqual(raw,c.canonical(manifest))
                bad=copy.deepcopy(manifest);bad["command"]="echo unsafe"
                target.write_bytes(c.canonical(bad))
                with self.assertRaises(ValueError):kit.check(kind,path,ROOT)
                target.write_bytes(raw+b" ")
                with self.assertRaises(ValueError):kit.check(kind,path,ROOT)

    def test_harbor_source_matches_contributor_kit(self):
        source=ROOT/"themes/community.aftergrid.harbor/1.0.0"
        manifest=kit.theme_manifest(source/"theme.json","https://github.com/ramseys1990/AfterGrid-Marketplace","0.8.26","1.2.0")
        self.assertEqual(kit.check("theme",source,ROOT),manifest)
        self.assertEqual((source/"manifest.json").read_bytes(),c.canonical(manifest))
        self.assertEqual(manifest["artifact"]["sha256"],"33902895e495d051fca82e6722cb5123e35932eb997c4adcce74dcb297ccbcd5")
