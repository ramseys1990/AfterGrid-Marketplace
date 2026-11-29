import copy
from datetime import date
import json
from pathlib import Path
import tempfile
import unittest

from jsonschema import Draft202012Validator
from tools.validate_content import SCHEMA, validate, validate_manifest

TODAY=date(2026,11,29)

def fixture(kind="kiwix-zim"):
    acquisition={
        "kiwix-zim":{"kind":"kiwix-zim","mode":"exact","module":"kiwix",
            "key":"/zim/wikipedia/example_eng_2026-10.zim","size_bytes":1024,
            "sha256":"a"*64,"upstream_date":"2026-10-01"},
        "protomaps-extract":{"kind":"protomaps-extract","mode":"preset","module":"maps",
            "build":"20261001","bbox":[-83,34,-80,36],"zoom":12},
        "geofabrik-routing":{"kind":"geofabrik-routing","mode":"preset","module":"routing","region":"sc"},
    }[kind]
    return {"schema_version":1,"type":"content","id":"community.fixture.content",
        "version":"1.0.0","name":"Fixture only","description":"Synthetic metadata; never publish",
        "publisher":"Fixture","license":"CC-BY-SA-4.0","source_url":"https://example.invalid/source",
        "compatibility":{"content_api":1,"core_min":"0.8.26","core_max_exclusive":"1.2.0"},
        "category":{"kiwix-zim":"knowledge","protomaps-extract":"maps","geofabrik-routing":"routing"}[kind],
        "region":"Fixture region","languages":["eng"],"attribution":"Fixture attribution",
        "acquisition":acquisition}

class ContentContract(unittest.TestCase):
    def test_schema_and_supported_variants(self):
        Draft202012Validator.check_schema(SCHEMA)
        for kind in ("kiwix-zim","protomaps-extract","geofabrik-routing"):
            with self.subTest(kind=kind):
                p=fixture(kind)
                self.assertEqual(validate_manifest(p,TODAY),p)
        p=fixture()
        p["category"]="education"
        self.assertEqual(validate_manifest(p,TODAY),p)

    def test_unsupported_native_fields_and_type_confusion(self):
        for field,value in (("kind","shell"),("mode","preset"),("module","kolibri"),
                            ("sha256","b"*63),("size_bytes",True),("size_bytes",1.0),
                            ("size_bytes",0),("size_bytes",549755813889),
                            ("key","/zim/../evil.zim"),("key","https://example.invalid/evil.zim"),
                            ("key","/zim/wikipedia/../evil.zim"),("key","/zim/wiki/file.zim?x=1"),
                            ("upstream_date","2026-02-30"),("upstream_date","2027-01-01"),
                            ("url","https://example.invalid/evil"),("script","curl example.invalid")):
            with self.subTest(field=field,value=value):
                p=fixture()
                p["acquisition"][field]=value
                with self.assertRaises(ValueError):validate_manifest(p,TODAY)

    def test_presets_never_claim_fixed_bytes(self):
        for kind in ("protomaps-extract","geofabrik-routing"):
            for field,value in (("sha256","a"*64),("size_bytes",1),("mode","exact"),("path","/tmp/file")):
                with self.subTest(kind=kind,field=field):
                    p=fixture(kind)
                    p["acquisition"][field]=value
                    with self.assertRaises(ValueError):validate_manifest(p,TODAY)

    def test_native_map_limits(self):
        for field,value in (("bbox",[170,0,-170,10]),("bbox",[0,-86,1,-85]),
                            ("bbox",[0,0,26,1]),("bbox",[0,0,20,20]),("bbox",[0,0,0,1]),
                            ("bbox",[False,0,1,1]),("bbox",[0,0,float("inf"),1]),
                            ("bbox",[0,0,float("nan"),1]),("zoom",16),("zoom",12.0),
                            ("build","20260230"),("build","20230101"),("build","20270101")):
            with self.subTest(field=field,value=value):
                p=fixture("protomaps-extract")
                p["acquisition"][field]=value
                with self.assertRaises(ValueError):validate_manifest(p,TODAY)
        p=fixture("geofabrik-routing")
        p["acquisition"]["region"]="../../us"
        with self.assertRaises(ValueError):validate_manifest(p,TODAY)

    def test_metadata_compatibility_and_category(self):
        for field,value in (("category","maps"),("attribution","   "),("region",""),
                            ("source_url","http://example.invalid"),("source_url","https://user:pass@example.invalid"),
                            ("languages",["eng","eng"]),("languages",["en"]),("schema_version",1.0),
                            ("type","module"),("command","sh")):
            with self.subTest(field=field,value=value):
                p=fixture()
                p[field]=value
                with self.assertRaises(ValueError):validate_manifest(p,TODAY)
        p=fixture()
        p["compatibility"]["core_min"]="1.2.0"
        with self.assertRaises(ValueError):validate_manifest(p,TODAY)

    def test_bounded_single_manifest_and_symlink(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            directory=root/"submission"
            directory.mkdir()
            path=directory/"manifest.json"
            path.write_text(json.dumps(fixture()),encoding="utf-8")
            self.assertEqual(validate(directory)["type"],"content")
            (directory/"payload.zim").write_bytes(b"fake")
            with self.assertRaises(ValueError):validate(directory)
            (directory/"payload.zim").unlink()
            path.write_text('{"id":"x","id":"y"}')
            with self.assertRaises(ValueError):validate(directory)
            path.write_text(" "*16385)
            with self.assertRaises(ValueError):validate(directory)
            path.unlink()
            outside=root/"outside.json"
            outside.write_text(json.dumps(fixture()))
            path.symlink_to(outside)
            with self.assertRaises(ValueError):validate(directory)
