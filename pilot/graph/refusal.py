"""Refusal checks against the same staging code used by both receiver jobs."""
import fcntl
import hashlib
import io
import json
from pathlib import Path
import subprocess
import tarfile
import tempfile
from unittest.mock import patch

from stage import stage, IMAGE, AREAS

region = "liechtenstein"
with tempfile.TemporaryDirectory() as work:
    root = Path(work)
    package = root / "package"
    package.mkdir()
    active = root / "tiles"
    active.mkdir()
    (active / ".aftergrid-ready").touch()
    (active / "retained").write_bytes(b"retained")
    candidate = root / "tiles-next"

    def fixture(name="tiles/2/000/123/456.gph", link=False, duplicate=False):
        buf = io.BytesIO()
        with tarfile.open(mode="w", fileobj=buf, format=tarfile.USTAR_FORMAT) as tar:
            item = tarfile.TarInfo(name)
            if link:
                item.type = tarfile.SYMTYPE
                item.linkname = "/etc/passwd"
            else:
                item.size = 3
            for _ in range(2 if duplicate else 1):
                tar.addfile(item, io.BytesIO(b"abc"))
        block = subprocess.check_output(["zstd", "-q"], input=buf.getvalue())
        (package / "graph.zst.00").write_bytes(block)
        data = dict(format="aftergrid-graph-test-1", image=IMAGE, region=region,
                    areas=AREAS[region], source_sha256="0"*64, size=6 if duplicate else 3,
                    count=2 if duplicate else 1, license="ODbL-1.0", attribution="OpenStreetMap contributors",
                    parts=[dict(name="graph.zst.00", size=len(block), sha256=hashlib.sha256(block).hexdigest())])
        raw = json.dumps(data).encode()
        (package / "manifest.json").write_bytes(raw)
        return hashlib.sha256(raw).hexdigest()

    def refuse(reason, digest, area=region):
        try:
            stage(root, package, area, digest)
        except (ValueError, FileExistsError, BlockingIOError):
            pass
        else:
            raise AssertionError(reason)
        assert not list(root.glob(".graph-stage-*"))
        assert not (root / "active-slot").exists()
        assert (active / "retained").read_bytes() == b"retained"
        assert not candidate.exists()
        print("Refused", reason)

    refuse("traversal", fixture("tiles/../escape.gph"))
    refuse("symlink", fixture(link=True))
    refuse("duplicate tile", fixture(duplicate=True))
    refuse("archive marker", fixture("tiles/.aftergrid-ready"))
    digest = fixture()
    refuse("unknown manifest", "0"*64)
    refuse("other region", digest, "carolinas-ga")
    with patch("stage.shutil.disk_usage") as usage:
        usage.return_value.free = 0
        refuse("insufficient disk", digest)
    with (root / ".aftergrid-build.lock").open("a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        refuse("another builder", digest)
    part = package / "graph.zst.00"
    part.write_bytes(bytes(part.stat().st_size))
    refuse("corrupt bytes", digest)
    part.unlink()
    refuse("missing part", digest)
    digest = fixture()
    assert stage(root, package, region, digest) == "tiles-next"
    try:
        stage(root, package, region, digest)
    except ValueError as error:
        assert "occupied" in str(error)
    else:
        raise AssertionError("Overwrote retained graph")
    assert (candidate / "2/000/123/456.gph").read_bytes() == b"abc"
    assert not (candidate / ".aftergrid-source").exists()
    print("Retained both slots and kept hosted provenance separate.")
