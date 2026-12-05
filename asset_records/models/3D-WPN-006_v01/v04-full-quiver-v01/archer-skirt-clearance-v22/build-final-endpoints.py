"""Apply the fitted cloth surface offsets to the two editable Blockbench endpoints."""
import hashlib
import json
import sys
from pathlib import Path

neutral,peak,wrist,ribbons,dst_neutral,dst_peak,receipt=map(Path,sys.argv[1:])
w=json.loads(wrist.read_bytes())
s=json.loads(ribbons.read_bytes())
assert w["baseline_runtime_sha256"]==s["source_runtime_sha256"]
right=w["name"]
targets={}
for baseline,dst,which in ((neutral,dst_neutral,"neutral"),(peak,dst_peak,"peak")):
    j=json.loads(baseline.read_bytes())
    variants={name:data["local_delta_BB"] for name,data in s["parameters"].items()}
    if which=="peak":
        variants={right:w["peak_delta_BB"]}
    metrics={}
    for name,delta in variants.items():
        e=next(e for e in j["elements"] if e["name"]==name)
        assert set(delta)==set(e["vertices"])
        count=0
        max_distance=0.
        for key,v in e["vertices"].items():
            n=delta[key]
            shifted=[round(a+b,9) for a,b in zip(v,n,strict=True)]
            if all(abs(a-b)<1e-8 for a,b in zip(shifted,v,strict=True)):
                continue
            e["vertices"][key]=shifted
            count+=1
            max_distance=max(max_distance,sum(x*x for x in n)**.5)
        metrics[name]={"moved_vertices":count,"max_local_displacement_BB":max_distance}
    dst.write_text(json.dumps(j,ensure_ascii=False,separators=(",",":"))+"\n",encoding="utf-8")
    targets[which]={"source":baseline.name,"edits":metrics,"new_sha256":hashlib.sha256(dst.read_bytes()).hexdigest()}
receipt.write_text(json.dumps({"baseline_glb_sha256":w["baseline_runtime_sha256"],"source_endpoints":targets},indent=2)+"\n",encoding="utf-8")

