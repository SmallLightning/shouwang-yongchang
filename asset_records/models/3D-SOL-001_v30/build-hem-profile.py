
"""Write the two editable hem endpoints while keeping the existing poses and pivots."""
import hashlib
import json
from pathlib import Path
import sys

neutral,peak,neutral_out,peak_out,fit_file,report=map(Path,sys.argv[1:])
fit=json.loads(fit_file.read_bytes())
panels={f"{s} skirt panel {side}" for s in ("front","back") for side in "LR"}

def endpoint(source,dest,changes):
    doc=json.loads(source.read_bytes())
    assert changes.keys()<=panels
    edits={}
    for name,adjust in changes.items():
        e=next(e for e in doc["elements"] if e["name"]==name)
        for key,delta in adjust.items():
            assert key.split("-")[1]!="0"
            e["vertices"][key]=[round(old+d,9) for old,d in zip(e["vertices"][key],delta,strict=True)]
        edits[name]=len(adjust)
    dest.write_text(json.dumps(doc,ensure_ascii=False,separators=(",",":"))+"\n",encoding="utf-8")
    return edits

edits0=endpoint(neutral,neutral_out,fit["neutral_delta_BB"])
edits1=endpoint(peak,peak_out,fit["peak_delta_BB"])
assert not any(name.startswith("front") for name in edits1)
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
report.write_text(json.dumps({"neutral_changed_vertices":edits0,"peak_changed_vertices":edits1,
     "baseline_neutral_sha256":sha(neutral),"baseline_peak_sha256":sha(peak),
     "neutral_source_sha256":sha(neutral_out),"peak_source_sha256":sha(peak_out)},indent=2)+"\n",encoding="utf-8")
