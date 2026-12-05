"""Emit bounded recovery exits and forward tables for the Dora fixture."""
import json
from math import sqrt
from pathlib import Path
import sys

p=Path(sys.argv[1])
plans=json.loads((p/"RESUME_RECIPE.json").read_bytes())["routes"]
old={"Walk":[(17/60,"Walk_Stop_A_DRAFT"),(47/60,"Walk_Stop_B_DRAFT")],
     "Walk_Start_DRAFT":[(.18,"Start_Abort_Early_DRAFT"),(.4,"Start_Abort_Mid_DRAFT"),(.64,"Start_Abort_Late_DRAFT")]}
rows=[]
for plan in plans:
    walk=plan["resume_original"]
    origin=plan["resume_original_phase"]
    end=1 if walk=="Walk" else .64
    ramp=min(.09,2*(end-origin))
    boundaries=[]
    for phase,name in old[walk]:
        if phase+1e-9<origin: continue
        d=max(0.,phase-origin)
        t=sqrt(2*ramp*d) if d<ramp*.5 else d+ramp*.5
        boundaries.append('{time=%.10f, name="%s", state="%s"}' %
                          (plan["backtrack_seconds"]+t,name,"Stop" if walk=="Walk" else "Abort"))
    table=",\n        ".join(", ".join(f"{n:.10f}" for n in plan["forward"][i:i+8])
                            for i in range(0,len(plan["forward"]),8))
    rows.append('    ["%s"] = {name="%s",time=%.9f,duration=%.9f,exits={%s},\n        forward={\n        %s\n        }}' %
                (plan["source"],plan["clip"],plan["source_phase"],plan["duration"],",".join(boundaries),table))
(p/"resume-profile.lua").write_text("return {\n"+",\n".join(rows)+"\n}\n",encoding="utf-8")
