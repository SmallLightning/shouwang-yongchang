from pathlib import Path
import json,sys
import numpy as np
source,fit,out=map(Path,sys.argv[1:])
document=json.loads(source.read_bytes())
ring=np.array(json.loads(fit.read_bytes())["paths"]["locked_upper_ring"]["ring_displacements_at_peak_before_taper"])
target=next(e for e in document["elements"] if e["name"]=="front skirt panel R")
for name,coordinates in target["vertices"].items():
    layer,row,col=[int(n) for n in name[1:].split("-")]
    measure=col/6
    delta=ring[row].copy()
    delta[0]*=np.clip(2*measure,.17,1)
    delta[2]*=1-.62*measure
    target["vertices"][name]=np.round(np.array(coordinates)+delta,8).tolist()
out.write_text(json.dumps(document,ensure_ascii=False,separators=(",",":"))+"\n",encoding="utf-8")

