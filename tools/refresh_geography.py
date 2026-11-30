"""Publish data-only geographic discovery metadata, validated by pinned Core.

Run from repository root with the reviewed AfterGrid checkout on PYTHONPATH.
No PBF files, external execution or user-supplied URLs.
"""
import hashlib
import json
import os
from pathlib import Path
import time
import urllib.error
from datetime import datetime, timezone
from core import geographic_index as g

ROOT=Path("geography")

def main():
    for attempt in range(3):
        try:
            data,_,_=g.request_index(g.GEOMETRY_INDEX,g.GEOMETRY_MAX_BYTES)
            break
        except (urllib.error.URLError,TimeoutError):
            if attempt==2:raise
            time.sleep(10*(attempt+1))
    rows=g.normalize(data)
    geometry=g.boundaries(data)
    assert len(rows)>100 and len(geometry)>100
    # Retain exact official geometry but discard unneeded URLs and properties.
    # This preserves the native validator's exact bounding calculation.
    allowed={"id","name","parent","iso3166-1:alpha2","iso3166-2"}
    features=[]
    for feature in data["features"]:
        props=feature["properties"]
        selected={k:v for k,v in props.items() if k in allowed}
        pbf=props.get("urls",{}).get("pbf")
        selected["urls"]={"pbf":pbf} if pbf is not None else {}
        features.append({"type":"Feature","properties":selected,"geometry":feature.get("geometry")})
    snapshot={"type":"FeatureCollection","features":features}
    raw=(json.dumps(snapshot,ensure_ascii=True,sort_keys=True,separators=(",",":"),allow_nan=False)+"\n").encode("ascii")
    verified=g.parse(raw,g.GEOMETRY_MAX_BYTES)
    assert g.normalize(verified)==rows and g.boundaries(verified)==geometry
    digest=hashlib.sha256(raw).hexdigest()
    ROOT.mkdir(exist_ok=True)
    index=ROOT/"index.json"
    manifest=ROOT/"snapshot.json"
    if index.exists() and manifest.exists() and index.read_bytes()==raw:
        previous=json.loads(manifest.read_text())
        if previous.get("sha256")==digest and previous.get("size_bytes")==len(raw):
            print("Geographic snapshot unchanged; no publication required.")
            return
    metadata={"schema_version":1,"source":g.GEOMETRY_INDEX,"license":"ODbL-1.0",
              "retrieved_at":datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
              "size_bytes":len(raw),"sha256":digest}
    for path,content in ((index,raw),(manifest,(json.dumps(metadata,sort_keys=True,indent=2)+"\n").encode())):
        tmp=path.with_suffix(".tmp")
        tmp.write_bytes(content)
        os.replace(tmp,path)
    print("Validated geographic snapshot:",len(rows),"regions,",len(geometry),"outlines,",len(raw),"bytes",digest)

if __name__=="__main__":main()
