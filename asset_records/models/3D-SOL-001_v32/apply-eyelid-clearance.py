
"""Apply the measured eyelid bevel to both editor endpoints."""
import hashlib
import json
from pathlib import Path
import sys

src0,src1,dst0,dst1,tweak,proof=map(Path,sys.argv[1:])
fit=json.loads(tweak.read_bytes())
edits=fit["vertex_delta_BB"]
assert edits.keys()=={"eye white L","eye white R"}
for src,dst in ((src0,dst0),(src1,dst1)):
    d=json.loads(src.read_bytes())
    for e in d["elements"]:
        if e["name"] not in edits:
            continue
        for k,v in edits[e["name"]].items():
            e["vertices"][k]=[round(a+b,9) for a,b in zip(e["vertices"][k],v,strict=True)]
    dst.write_text(json.dumps(d,ensure_ascii=False,separators=(",",":"))+"\n",encoding="utf-8")
fit["neutral_source_sha256"]=hashlib.sha256(dst0.read_bytes()).hexdigest()
fit["peak_source_sha256"]=hashlib.sha256(dst1.read_bytes()).hexdigest()
proof.write_text(json.dumps(fit,indent=2)+"\n",encoding="utf-8")
