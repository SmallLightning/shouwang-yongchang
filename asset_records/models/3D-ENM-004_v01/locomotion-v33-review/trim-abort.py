"""Refine two short right-skirt intervals using the certified export findings."""
import json
from math import cos, pi
from pathlib import Path
import sys

folder=Path(sys.argv[1])
source=json.loads((folder/"cancel-fitted.bbmodel").read_bytes())
fixes={"Start_Abort_Early_DRAFT":(.143,.042,-.72,2.1),"Start_Abort_Mid_DRAFT":(.515,.039,0,1.5)}
for clip in source["animations"]:
    if clip["name"] not in fixes:
        continue
    center,width,pitch,roll=fixes[clip["name"]]
    track,=(a for a in clip["animators"].values() if a["name"]=="SkirtR")
    for key in track["keyframes"]:
        local=(float(key["time"])/clip["length"]-center)/width
        if key["channel"]=="rotation" and abs(local)<1:
            blend=.5+.5*cos(pi*local)
            data=key["data_points"][0]
            for field,change in (("x",pitch),("z",roll)):
                data[field]=f"{float(data[field])+change*blend:.10f}"
with (folder/"cancel-checked.bbmodel").open("x",encoding="utf-8") as f:
    json.dump(source,f,ensure_ascii=False,separators=(",",":"))
