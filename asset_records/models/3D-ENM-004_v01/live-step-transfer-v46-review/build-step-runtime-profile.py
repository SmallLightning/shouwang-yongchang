"""Derive the live step eligibility envelope from the verified v45 trace."""
from hashlib import sha256
import json
from pathlib import Path
import runpy
import sys

asset,output=map(Path,sys.argv[1:])
v45=asset/"step-foot-transfer-v45-review"
v44=asset/"step-jump-support-v44-review"
rows=json.loads((v45/"STEP_TRANSFER_GEOMETRY.json").read_bytes())
profile=json.loads((v45/"SUPPORT_PROFILE.json").read_bytes())["cases"]["LOW_STEP"]
reference=runpy.run_path(str(asset/"physics-v35-review/review-physics.py"))
log=(v44/"DORA_LIVE_SUPPORT.txt").read_text(encoding="utf-8")
source={int(r[1]):r for r in reference["SAMPLE"].findall(log) if r[0]=="LOW_STEP"}
assert [r["frame"] for r in rows]==list(range(profile["first_frame"],profile["last_frame"]+1))
start=rows[0]["carrier"]
entry_phase=rows[0]["source_phase"]
end_phase=rows[-1]["source_phase"]
assert all(source[r["frame"]][4:6]==("Walk","Walk") and source[r["frame"]][11]=="1"
           for r in rows)
assert all(list(map(float,source[r["frame"]][7:10]))==r["carrier"] for r in rows)
assert abs(end_phase-entry_phase-profile["duration"])<1.e-6
path_step=.75-start[2]
assert abs(path_step-.28116882)<1.e-6
result={"clip":profile["clip"],"duration":profile["duration"],"entry_phase":entry_phase,
        "end_phase":end_phase,"entry_speed":float(source[rows[0]["frame"]][14]),"step_height":.12,
        "entry_distance":path_step,"trace_sha256":sha256((v45/"STEP_TRANSFER_GEOMETRY.json").read_bytes()).hexdigest(),
        "candidate_sha256":sha256((v45/"character.glb").read_bytes()).hexdigest(),"rows":[]}
lua=["return {",f'clip="{result["clip"]}", duration={result["duration"]:.10f},',
     f"entryPhase={entry_phase:.10f}, endPhase={end_phase:.10f}, entrySpeed={result['entry_speed']:.10f},",
     f"entryDistance={path_step:.10f}, stepHeight=.12, rows={{"]
for r in rows:
    x,y,z=[a-b for a,b in zip(r["carrier"],start)]
    t=r["source_phase"]-entry_phase
    result["rows"].append([t,x,y,z])
    lua.append(f"{{{t:.10f},{x:.10f},{y:.10f},{z:.10f}}},")
lua+=["}}",""]
(output/"step-transfer-profile.lua").write_text("\n".join(lua),encoding="ascii")
(output/"STEP_RUNTIME_PROFILE.json").write_text(json.dumps(result,indent=2)+"\n",encoding="utf-8")
print(profile["clip"],len(rows),"duration",profile["duration"],"entry distance",path_step)

