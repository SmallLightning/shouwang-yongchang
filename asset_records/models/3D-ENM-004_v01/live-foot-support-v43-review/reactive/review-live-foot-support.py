"""Verify the actual live height correction against the complete reconstructed shoes."""
import json
from pathlib import Path
import runpy
import sys


asset,stage=map(Path,sys.argv[1:])
read=runpy.run_path(str(asset/"foot-surface-v37-review/review-foot-replay.py"))
checks=json.loads((stage/"LIVE_SUPPORT_SAMPLES.json").read_bytes())
log=(stage/"DORA_LIVE_FULL_SHOES_R2.txt").read_text(encoding="utf-8")
assert "[error]" not in log and f"[SHOE] DONE rays={checks['full_mesh_rays']} pairs={4*len(checks['samples'])}" in log
groups={}
for case,f,foot,count,low,high,terrain,point,x,y,z,hit in read["SOLE"].findall(log):
    key=f"{case}:{f}"
    assert key in checks["samples"] and int(count)==184
    assert abs(float(y)-float(hit)-float(low))<2.e-9
    frame=groups.setdefault(key,{})
    assert foot not in frame
    frame[foot]=float(low)
results={}
print("Native full shoe audit:")
for case, fixture in checks["live_capsule"].items():
    samples=[]
    for key,trace in checks["samples"].items():
        label,frame=key.split(":")
        if label!=case:
            continue
        row=groups[key]
        assert set(row)=={"FootL","FootR","OldFootL","OldFootR"}
        error=max(abs(row["Foot"+f]-row["OldFoot"+f]-trace["lift"]) for f in "LR")
        assert error<4.e-8
        old=min(row["OldFootL"],row["OldFootR"])
        new=min(row["FootL"],row["FootR"])
        samples.append({"frame":int(frame),"t":trace["t"],"clip":trace["clip"],"ground":trace["ground"],
                        "old":old,"new":new,"lift":trace["lift"],"probe_gap":trace["runtime_probed_min"],
                        "expected_slope":trace["predicted"]})
    if not samples:
        continue
    window=[r for r in samples if r["ground"]]
    def metrics(frames):
        if not frames:
            return {}
        return {"frames":len(frames),
                "before_after_penetration": [sum(r[k]<-.01 for r in frames) for k in ("old","new")],
                "before_after_both_floating": [sum(r[k]>.01 for r in frames) for k in ("old","new")],
                "before_after_min_gap": [min(r[k] for r in frames) for k in ("old","new")],
                "max_lower_shoe_gap":max(r["new"] for r in frames)}
    number=fixture["first_capsule_slope_frame"]
    scores={"full_window":metrics(window),
            "before_capsule_slope":metrics([r for r in window if number is not None and r["frame"]<number]),
            "visible_rows":samples}
    scores["active_profile_max_difference_vs_full_minimum"]=max(
        (abs(r["probe_gap"]-r["old"]) for r in window if r["expected_slope"]),default=0.)
    results[case]=scores
    print(case,{k:v for k,v in scores.items() if k!="visible_rows"})
(stage/"NATIVE_LIVE_FOOT_METRICS.json").write_text(json.dumps(results,indent=2)+"\n",encoding="utf-8")



