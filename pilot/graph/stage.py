"""Isolated graph transfer experiment. No catalog or appliance writes.

The expected manifest digest comes from the build job, never the download.
Only the two test regions and their pinned engine are accepted.
"""
from concurrent.futures import ThreadPoolExecutor
import fcntl
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tarfile
import tempfile

IMAGE = "ghcr.io/valhalla/valhalla:3.9.3@sha256:cf618ccafdead96829282acc81a70aa00947c2f28ddcf118f0194acf2fbc7e9d"
AREAS = {"liechtenstein": ["liechtenstein"],
         "carolinas-ga": ["georgia", "north-carolina", "south-carolina"]}
MIB = 1024**2


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def read_manifest(package, region, expected):
    path = package / "manifest.json"
    require(not path.is_symlink() and path.is_file() and path.stat().st_size <= 16384, "Manifest file")
    raw = path.read_bytes()
    require(hashlib.sha256(raw).hexdigest() == expected, "Manifest digest")
    data = json.loads(raw)
    require(data["format"] == "aftergrid-graph-test-1" and data["image"] == IMAGE, "Engine or format")
    require(region in AREAS and data["region"] == region and data["areas"] == AREAS[region], "Region")
    require(data["license"] == "ODbL-1.0" and data["attribution"] == "OpenStreetMap contributors", "Attribution")
    require(re.fullmatch("[a-f0-9]{64}", data["source_sha256"]), "Source digest")
    require(type(data["size"]) is int and 0 < data["size"] <= 2048*MIB, "Graph size")
    require(type(data["count"]) is int and 0 < data["count"] <= 100000, "Tile count")
    require(1 <= len(data["parts"]) <= 32, "Part count")
    return data


def extract(stream, dest, data):
    # Only ordinary USTAR tile files. Reject extensions before parsing payloads.
    total = 0
    for _ in range(data["count"]):
        header = stream.read(512)
        require(len(header) == 512 and header[257:263] == b"ustar\0", "Invalid header")
        entry = tarfile.TarInfo.frombuf(header, "ascii", "strict")
        require(entry.type == tarfile.REGTYPE and not entry.linkname, "Non-regular entry")
        require(re.fullmatch(r"tiles/[0-9](?:/[0-9]{3}){1,4}\.gph", entry.name), "Tile path")
        total += entry.size
        require(0 < entry.size <= 512*MIB and total <= data["size"], "Tile size")
        target = dest / entry.name[6:]
        target.parent.mkdir(parents=True, exist_ok=True)
        with target.open("xb") as out:
            left = entry.size
            while left:
                chunk = stream.read(min(65536, left))
                require(chunk, "Short tile")
                out.write(chunk)
                left -= len(chunk)
        padding = -entry.size % 512
        require(stream.read(padding) == bytes(padding), "Invalid padding")
    require(total == data["size"], "Wrong total size")
    trailer = stream.read(10753)
    require(1024 <= len(trailer) <= 10752 and not any(trailer) and len(trailer)%512 == 0,
            "Unexpected archive trailer")


def stage(root, package, region, expected):
    require(not root.is_symlink() and root.is_dir() and not package.is_symlink(), "Invalid directory")
    data = read_manifest(package, region, expected)
    fd = os.open(root / ".aftergrid-build.lock", os.O_WRONLY | os.O_CREAT | os.O_NOFOLLOW, 0o600)
    with os.fdopen(fd, "wb") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        selector = root / "active-slot"
        require(not selector.is_symlink(), "Selector link")
        active = selector.read_text().strip() if selector.exists() else "tiles"
        require(active in ("tiles", "tiles-next"), "Selector")
        current = root / active
        require(not current.is_symlink(), "Active slot link")
        if current.exists():
            ready = current / ".aftergrid-ready"
            require(not ready.is_symlink() and ready.is_file(), "Active slot incomplete")
            target = root / ("tiles-next" if active == "tiles" else "tiles")
        else:
            require(not selector.exists() and not os.path.lexists(root / "tiles-next"), "Missing selected graph")
            target = current
        require(not os.path.lexists(target), "Retained slot occupied")
        require(shutil.disk_usage(root).free >= data["size"] + 512*MIB, "Disk reserve")
        paths = []
        for index, part in enumerate(data["parts"]):
            name = f"graph.zst.{index:02d}"
            require(part["name"] == name and 0 < part["size"] <= 64*MIB, "Part metadata")
            path = package / name
            require(not path.is_symlink() and path.is_file() and path.stat().st_size == part["size"], "Part size")
            paths.append((path, part))

        def feed(pipe):
            with pipe:
                for path, part in paths:
                    with path.open("rb") as stream:
                        block = stream.read(part["size"] + 1)
                    require(len(block) == part["size"] and hashlib.sha256(block).hexdigest() == part["sha256"],
                            "Part digest")
                    pipe.write(block)
                    del block
        with tempfile.TemporaryDirectory(dir=root, prefix=".graph-stage-") as tmp:
            dest = Path(tmp) / "graph"
            dest.mkdir()
            with ThreadPoolExecutor(max_workers=1) as pool:
                with subprocess.Popen(["zstd", "-dq", "--memory=32MB"], stdin=subprocess.PIPE,
                                      stdout=subprocess.PIPE) as decoder:
                    checked = pool.submit(feed, decoder.stdin)
                    try:
                        extract(decoder.stdout, dest, data)
                    except Exception:
                        decoder.kill()
                        raise
                    finally:
                        decoder.stdout.close()
                        checked.result()
                    require(decoder.wait() == 0, "Decompression failed")
            (dest / ".aftergrid-hosted-pilot.json").write_text(json.dumps(data))
            (dest / ".aftergrid-ready").touch()
            require(not os.path.lexists(target), "Retained slot occupied")
            dest.rename(target)
        return target.name


if __name__ == "__main__":
    root, package, region, expected = sys.argv[1:]
    print("Ready in", stage(Path(root), Path(package), region, expected))
