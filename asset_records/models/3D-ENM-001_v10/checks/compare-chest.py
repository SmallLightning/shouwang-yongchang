
from pathlib import Path
import json,sys
d=Path(sys.argv[1])
read=lambda name:json.loads((d/name).read_bytes())["actions"]
old,new=read("BASELINE.json"),read("CANDIDATE.json")
assert old.keys()==new.keys() and len(old)==8
def samples(intervals):
    return {step for a,b in intervals for step in range(a,b+1)}
def solid(rows):
    result={}
    for key,values in rows.items():
        if values["category"]!="protected" or not values["volume_overlap"]:
            continue
        other=next(part for part in key.split(" | ") if not part.startswith("Chest/"))
        covered,depth=result.get(other,(set(),0.0))
        result[other]=(covered|samples(values["volume_overlap"]),max(depth,values["max_penetration_BB"]))
    return result
out={}
for clip in new:
    a,b=solid(old[clip]),solid(new[clip])
    regressions=[]
    totals={}
    for key in sorted(set(a)|set(b)):
        before,base_depth=a.get(key,(set(),0.0))
        after,new_depth=b.get(key,(set(),0.0))
        totals[key]={"v09_samples":len(before),"v10_samples":len(after),"v09_max_overlap_BB":base_depth,"v10_max_overlap_BB":new_depth}
        if after-before or new_depth-base_depth>.001:
            regressions.append({"part":key,"added_samples":len(after-before),"added_depth_BB":round(new_depth-base_depth,6)})
    out[clip]={"per_protected_part":totals,"regressions":regressions}
    if regressions: print(clip,regressions)
    chest=new[clip]
    panels=[k for k,v in chest.items() if v["category"] in {"chest_seat","front_laps"} and v["volume_overlap"]==[[0,480]]]
    graph={}
    for pair in panels:
        a,b=pair.split(" | ")
        graph.setdefault(a,set()).add(b)
        graph.setdefault(b,set()).add(a)
    rooted={"Chest/main chest wrap"}
    while True:
        connected=rooted.union(*(graph.get(k,set()) for k in rooted))
        if connected==rooted: break
        rooted=connected
    expected={x for key in chest for x in key.split(" | ") if x.startswith(("Chest/ochre chest ","Chest/broad ochre"))}
    assert len(expected)==8 and expected<=rooted,(clip,expected-rooted)
    out[clip]["continuously_connected_panels"]=sorted(expected)
(d/"CLEARANCE.json").write_text(json.dumps(out,indent=2)+"\n",encoding="utf-8")
print({k:len(v["regressions"]) for k,v in out.items()})

