"""Cross-check the native 30/60 Hz regressions and near-cut stop selection."""
import json
from math import hypot
from pathlib import Path
import runpy
import sys

asset,trial,host=map(Path,sys.argv[1:])
checks=runpy.run_path(str(asset/"physics-v35-review/review-physics.py"))
slope=runpy.run_path(str(trial/"review-slope.py"))
verify=slope["digest"]
out={}
for label, n in (("60",10),("30",4)):
    log=trial/f"DORA_FINAL_{label}.txt"
    raw,rows=slope["trace"](checks["SAMPLE"],log)
    assert f"[PHYS] DONE {n}" in raw
    info=json.loads((trial/f"DORA_FINAL_{label}_INPUTS.json").read_bytes())
    bundle=host/f"enm004-slope-v36-final-{label}hz"
    for q in info:
        f=q["file"]
        src=(trial if f.startswith("slope-fixture") else bundle)/f
        assert verify(src)==q["sha256"],f
    assert next(x["sha256"] for x in info if x["file"]=="locomotion.lua")==verify(trial/"locomotion.lua")
    results=checks["PASS"].findall(raw)
    assert len(results)==len(rows)==n
    for name,f,g,h,*_ in results:
        assert int(f)==len(rows[name]) and int(g)==sum(q["grounded"] for q in rows[name])
        assert rows[name][-1]["state"]=="Idle", name
    records=rows["RAMP"]
    stopped=slope["after_last_travel"](records)
    slope_window=slope["drift"](stopped)
    assert slope_window["peak_from_first"]<.001
    events=[e for e in checks["EVENT"].findall(raw) if e[0]=="RAMP"]
    release,=([float(e[2]),float(e[6])] for e in events if e[1]=="INPUT" and e[4]=="RELEASE")
    stop,=([float(e[2]),e[4],float(e[6])] for e in events if e[1]=="STATE" and e[3]=="Stop")
    assert stop[1]=="Walk_Stop_A_DRAFT"
    sampled=sorted(item["dt"] for res in rows.values() for item in res)
    median=sampled[len(sampled)//2]
    assert abs(median-1/int(label))<.002
    nonzero=0
    by_frame={(name,num):(float(x),float(z)) for name,num,x,z,_ in slope["HOLD"].findall(raw)}
    for case,trace in rows.items():
        for row in trace:
            u,v=by_frame[(case,str(row["frame"]))]
            if hypot(u,v)>1e-7:
                assert row["grounded"] and row["speed"]<=1e-8 and .7071067<=row["normal_y"]<.9999999
                nonzero+=1
    jump_t=float(slope["JUMP"].findall(raw)[0][1])
    jump=[r for r in rows["SLOPE_JUMP"] if not r["grounded"] and r["t"]>jump_t]
    assert len(jump)>5 and rows["SLOPE_JUMP"][-1]["grounded"]
    out[label]={"cases":n,"frames":len(sampled),"median_frame_dt":median,"log_sha256":verify(log),
        "ramp_stop":stop[1],"ramp_release_animation_time":release[1],"ramp_splice_error":stop[2],
        "ramp_release_to_stop_seconds":stop[0]-release[0],
        "ramp_standing":slope_window,"ramp_final_y":records[-1]["y"],
        "airborne_after_jump_frames":len(jump),"airborne_holds":0,"hold_corrections_all":nonzero}
assert abs(out["60"]["ramp_standing"]["finish_z"]-out["30"]["ramp_standing"]["finish_z"])<.03
assert abs(out["60"]["ramp_final_y"]-out["30"]["ramp_final_y"])<.015
(trial/"FRAME_RATE_METRICS.json").write_text(json.dumps(out,indent=2)+"\n",encoding="utf8")
print(json.dumps(out,indent=2))
