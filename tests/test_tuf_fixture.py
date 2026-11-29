"""Disposable, network-free TUF acceptance fixtures; no production keys or publishing."""
import hashlib
import json
from datetime import datetime, timedelta, timezone
from pathlib import Path
import tempfile
import unittest
from urllib.parse import urlsplit

from securesystemslib.signer import CryptoSigner
from tuf.api.exceptions import DownloadHTTPError, RepositoryError
from tuf.api.metadata import Metadata, MetaFile, Root, Snapshot, TargetFile, Targets, Timestamp
from tuf.ngclient import Updater
from tuf.ngclient.fetcher import FetcherInterface

from tools.catalog import build, canonical, validate_catalog
from tools.validate import ROOT
from tools.advisories import ADVISORY_TARGET, blocked, make_advisory, parse_document, validate_pair, validate_transition

CATALOG = "catalog/index.json"

class MemoryFetcher(FetcherInterface):
    def __init__(self, files):
        self.files = files

    def _fetch(self, url):
        path = urlsplit(url).path.lstrip("/")
        if path not in self.files:
            raise DownloadHTTPError("fixture file missing", 404)
        yield self.files[path]

class FixtureRepository:
    """Test repository only: independent ephemeral keys and hash-addressed targets."""
    def __init__(self):
        self.expires = datetime.now(timezone.utc).replace(microsecond=0) + timedelta(days=7)
        self.keys = {role: CryptoSigner.generate_ed25519()
                     for role in ("root", "targets", "snapshot", "timestamp")}
        self.files = {}
        root = Metadata(Root(expires=self.expires, consistent_snapshot=True))
        for role, key in self.keys.items():
            root.signed.add_key(key.public_key, role)
        root.sign(self.keys["root"])
        self.root = root
        self.bootstrap = root.to_bytes()
        self.files["metadata/1.root.json"] = self.bootstrap

    def sign(self, metadata, role):
        metadata.sign(self.keys[role])
        return metadata.to_bytes()

    def publish(self, items, revision=1, expired=False):
        targets = Metadata(Targets(version=revision, expires=self.expires))
        for path, data in items.items():
            info = TargetFile.from_data(path, data, ["sha256"])
            targets.signed.targets[path] = info
            p = Path(path)
            target_url = str(p.parent / (info.hashes["sha256"] + "." + p.name))
            self.files["targets/" + target_url] = data
        t = self.sign(targets, "targets")
        self.files[f"metadata/{revision}.targets.json"] = t
        snapshot = Metadata(Snapshot(version=revision, expires=self.expires,
                                     meta={"targets.json": MetaFile.from_data(revision, t, ["sha256"])}))
        s = self.sign(snapshot, "snapshot")
        self.files[f"metadata/{revision}.snapshot.json"] = s
        expiry = datetime.now(timezone.utc) - timedelta(days=1) if expired else self.expires
        timestamp = Metadata(Timestamp(version=revision, expires=expiry,
                                       snapshot_meta=MetaFile.from_data(revision, s, ["sha256"])))
        self.files["metadata/timestamp.json"] = self.sign(timestamp, "timestamp")

    def rotate_root(self, include_old=True):
        old = self.keys["root"]
        new = CryptoSigner.generate_ed25519()
        self.root.signed.revoke_key(old.public_key.keyid, "root")
        self.root.signed.add_key(new.public_key, "root")
        self.root.signed.version += 1
        self.root.signatures.clear()
        self.root.sign(new)
        if include_old:
            self.root.sign(old, append=True)
        self.keys["root"] = new
        self.files[f"metadata/{self.root.signed.version}.root.json"] = self.root.to_bytes()

class TufFixtureChecks(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.metadata_dir = self.root / "metadata"
        self.target_dir = self.root / "targets"
        self.metadata_dir.mkdir()
        self.target_dir.mkdir()
        manifest = json.loads((ROOT / "templates/manifest.example.json").read_text())
        self.theme = (ROOT / "tests/fixtures/theme.json").read_bytes()
        manifest["artifact"].update(size_bytes=len(self.theme),
                                    sha256=hashlib.sha256(self.theme).hexdigest())
        directory = self.root / "themes" / manifest["id"] / manifest["version"]
        directory.mkdir(parents=True)
        raw = json.dumps(manifest).encode()
        (directory / "manifest.json").write_bytes(raw)
        (directory / "theme.json").write_bytes(self.theme)
        self.review = dict(id=manifest["id"], version=manifest["version"], source_commit="a"*40,
                           manifest_sha256=hashlib.sha256(raw).hexdigest())
        self.candidate = build(self.root, [self.review], 1, "2026-11-28T00:00:00Z")
        self.target = self.candidate["packages"][0]["target"]
        self.items = {CATALOG: canonical(self.candidate), self.target: self.theme}
        self.repository = FixtureRepository()
        self.repository.publish(self.items)

    def client(self, bootstrap=True):
        return Updater(str(self.metadata_dir), "https://fixture.invalid/metadata/",
                       str(self.target_dir), "https://fixture.invalid/targets/",
                       fetcher=MemoryFetcher(self.repository.files),
                       bootstrap=self.repository.bootstrap if bootstrap else None)

    def get(self, client, path):
        info = client.get_targetinfo(path)
        self.assertIsNotNone(info)
        return Path(client.download_target(info)).read_bytes()

    def test_catalog_and_exact_theme_verified(self):
        client = self.client()
        client.refresh()
        candidate = validate_catalog(json.loads(self.get(client, CATALOG)))
        self.assertEqual(candidate, self.candidate)
        self.assertEqual(self.get(client, candidate["packages"][0]["target"]), self.theme)

    def test_changed_catalog_target_refused(self):
        for path in list(self.repository.files):
            if path.startswith("targets/catalog/"):
                self.repository.files[path] = b"x" + self.repository.files[path][1:]
        client = self.client()
        client.refresh()
        with self.assertRaises(RepositoryError): self.get(client, CATALOG)

    def test_changed_theme_target_refused(self):
        for path in list(self.repository.files):
            if path.startswith("targets/themes/"):
                self.repository.files[path] = b"x" * len(self.theme)
        client = self.client()
        client.refresh()
        with self.assertRaises(RepositoryError): self.get(client, self.target)

    def test_expired_timestamp_refused(self):
        self.repository.publish(self.items, expired=True)
        with self.assertRaises(RepositoryError): self.client().refresh()

    def test_wrong_timestamp_signer_refused(self):
        self.repository.keys["timestamp"] = CryptoSigner.generate_ed25519()
        self.repository.publish(self.items)
        with self.assertRaises(RepositoryError): self.client().refresh()

    def test_snapshot_bytes_changed_refused(self):
        raw = self.repository.files["metadata/1.snapshot.json"]
        self.repository.files["metadata/1.snapshot.json"] = b"x" + raw[1:]
        with self.assertRaises(RepositoryError): self.client().refresh()

    def test_trusted_root_rotation(self):
        self.client().refresh()
        self.repository.rotate_root()
        client = self.client(bootstrap=False)
        client.refresh()
        self.assertEqual(self.get(client, CATALOG), self.items[CATALOG])
        self.assertEqual(Metadata.from_file(str(self.metadata_dir / "root.json")).signed.version, 2)

    def test_untrusted_root_rotation_refused(self):
        self.repository.rotate_root(include_old=False)
        with self.assertRaises(RepositoryError): self.client().refresh()

    def test_cached_client_rejects_timestamp_rollback(self):
        first = self.repository.files["metadata/timestamp.json"]
        self.repository.publish(self.items, revision=2)
        self.client().refresh()
        self.repository.files["metadata/timestamp.json"] = first
        with self.assertRaises(RepositoryError): self.client(bootstrap=False).refresh()

    def test_delisted_target_no_longer_advertised(self):
        self.client().refresh()
        second = build(self.root, [], 2, "2026-11-29T00:00:00Z", self.candidate)
        self.repository.publish({CATALOG: canonical(second)}, revision=2)
        client = self.client(bootstrap=False)
        client.refresh()
        self.assertEqual(json.loads(self.get(client, CATALOG))["packages"], [])
        self.assertIsNone(client.get_targetinfo(self.target))
        self.assertEqual(second["history"], self.candidate["history"])

    def revoked_pair(self):
        catalog = build(self.root, [], 2, "2026-11-29T00:00:00Z", self.candidate)
        row = {"id": self.review["id"], "version": self.review["version"],
               "artifact_sha256": hashlib.sha256(self.theme).hexdigest(),
               "reason": "Fixture security advisory"}
        return catalog, make_advisory(catalog, [row])

    def test_signed_revocation_pair(self):
        initial = make_advisory(self.candidate, [])
        self.repository.publish({**self.items, ADVISORY_TARGET: canonical(initial)})
        client = self.client()
        client.refresh()
        self.assertIsNone(blocked(self.candidate, initial, self.review["id"], self.review["version"]))
        catalog, advisory = self.revoked_pair()
        self.repository.publish({CATALOG: canonical(catalog), ADVISORY_TARGET: canonical(advisory)}, revision=2)
        client = self.client(bootstrap=False)
        client.refresh()
        fetched_catalog = json.loads(self.get(client, CATALOG))
        fetched_advisory = parse_document(self.get(client, ADVISORY_TARGET))
        self.assertEqual(validate_transition(self.candidate, initial, fetched_catalog, fetched_advisory),
                         {(self.review["id"], self.review["version"])})
        self.assertEqual(blocked(fetched_catalog, fetched_advisory, self.review["id"], self.review["version"]), "revoked")
        self.assertIsNone(client.get_targetinfo(self.target))

    def test_tampered_signed_advisory_refused(self):
        advisory = make_advisory(self.candidate, [])
        self.repository.publish({**self.items, ADVISORY_TARGET: canonical(advisory)})
        for path in list(self.repository.files):
            if path.startswith("targets/catalog/") and path.endswith(".advisories.json"):
                self.repository.files[path] = b"x" + self.repository.files[path][1:]
        client = self.client()
        client.refresh()
        with self.assertRaises(RepositoryError): self.get(client, ADVISORY_TARGET)

    def test_mixed_signed_catalog_and_advisory_refused(self):
        catalog, advisory = self.revoked_pair()
        self.repository.publish({**self.items, ADVISORY_TARGET: canonical(advisory)})
        client = self.client()
        client.refresh()
        with self.assertRaises(ValueError):
            validate_pair(json.loads(self.get(client, CATALOG)), parse_document(self.get(client, ADVISORY_TARGET)))

    def test_revoked_cannot_remain_listed(self):
        _, advisory = self.revoked_pair()
        with self.assertRaises(ValueError): make_advisory(self.candidate, advisory["revoked"])

    def test_revocation_cannot_disappear(self):
        catalog, advisory = self.revoked_pair()
        next_catalog = build(self.root, [], 3, "2026-11-30T00:00:00Z", catalog)
        with self.assertRaises(ValueError):
            validate_transition(catalog, advisory, next_catalog, make_advisory(next_catalog, []))

    def test_revoked_history_cannot_change(self):
        catalog, advisory = self.revoked_pair()
        next_catalog = build(self.root, [], 3, "2026-11-30T00:00:00Z", catalog)
        next_catalog["history"][0]["manifest_sha256"] = "0" * 64
        next_advisory = make_advisory(next_catalog, advisory["revoked"])
        with self.assertRaises(ValueError): validate_transition(catalog, advisory, next_catalog, next_advisory)

    def test_unknown_revocation_refused(self):
        catalog, advisory = self.revoked_pair()
        advisory["revoked"][0]["id"] = "community.other"
        with self.assertRaises(ValueError): validate_pair(catalog, advisory)

    def test_duplicate_advisory_json_refused(self):
        with self.assertRaises(ValueError): parse_document(b'{"revision":1,"revision":2}')

if __name__ == "__main__":
    unittest.main()
