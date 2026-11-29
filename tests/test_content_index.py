import copy
from pathlib import Path
import tempfile
import unittest
from tools import content_index as c
from tools.check_content_catalog import check
from tools.release_inputs import git
from tools.validate_content import validate_manifest
from test_content_manifest import fixture

def candidate(revision=1, manifest=None, source="a"*40, previous=None):
    history=[] if previous is None else copy.deepcopy(previous["catalog"]["history"])
    packages=[]
    if manifest is not None:
        sha=c.digest(c.canonical(manifest))
        row={"id":manifest["id"],"version":manifest["version"],"manifest_sha256":sha}
        if not any(c.key(x)==c.key(row) for x in history):history.append(row)
        packages=[{"manifest":manifest,"manifest_sha256":sha,"source_commit":source}]
    catalog={"schema_version":1,"revision":revision,"generated_at":f"2026-11-{revision:02}T00:00:00Z","packages":packages,"history":history}
    return c.envelope(catalog,[])

class ContentIndexTests(unittest.TestCase):
    def test_native_contract_parity(self):
        for kind in ("kiwix-zim","protomaps-extract","geofabrik-routing"):
            m=fixture(kind)
            self.assertEqual(c.validate_manifest(m),validate_manifest(m))
            index=candidate(manifest=m)
            self.assertEqual(c.validate(index),index)
            for field,value in (("name"," "),("source_url","https://user:pass@example.invalid"),("schema_version",True)):
                bad=copy.deepcopy(m);bad[field]=value
                with self.assertRaises(ValueError):c.validate_manifest(bad)
                with self.assertRaises(ValueError):validate_manifest(bad)

    def test_tampering_and_replay(self):
        old=candidate()
        first=candidate(2,fixture(),previous=old)
        c.transition(old,first,publisher=True)
        bad=copy.deepcopy(first)
        bad["catalog"]["packages"][0]["manifest"]["name"]="Modified"
        bad["advisory"]["catalog_sha256"]=c.digest(c.canonical(bad["catalog"]))
        with self.assertRaises(ValueError):c.validate(bad)
        with self.assertRaises(ValueError):c.transition(first,old)
        removed=candidate(3,previous=first)
        c.transition(first,removed)
        bad=candidate(3)
        with self.assertRaises(ValueError):c.transition(first,bad)
        row=first["catalog"]["history"][0]
        revoked=c.envelope(removed["catalog"],[{**row,"reason":"Withdrawn"}])
        c.transition(first,revoked)
        with self.assertRaises(ValueError):c.transition(revoked,candidate(4,previous=first))
        with self.assertRaises(ValueError):c.transition(old,candidate(3),publisher=True)

    def test_real_git_source_binding(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            git(root,"init","-q");git(root,"config","user.email","fixture@example.invalid");git(root,"config","user.name","Fixture")
            m=fixture()
            src=root/"content"/m["id"]/m["version"];src.mkdir(parents=True)
            path=src/"manifest.json";path.write_bytes(c.canonical(m))
            git(root,"add",".");git(root,"commit","-qm","source")
            reviewed=git(root,"rev-parse","HEAD").decode().strip()
            directory=root/"content-catalog";directory.mkdir()
            index=candidate(manifest=m,source=reviewed)
            (directory/"index.json").write_bytes(c.canonical(index))
            git(root,"add",".");git(root,"commit","-qm","catalog")
            head=git(root,"rev-parse","HEAD").decode().strip()
            self.assertEqual(check(root,head,directory),index)
            path.write_bytes(c.canonical({**m,"name":"Unreviewed"}))
            git(root,"add",".");git(root,"commit","-qm","change source")
            head=git(root,"rev-parse","HEAD").decode().strip()
            with self.assertRaises(ValueError):check(root,head,directory)
