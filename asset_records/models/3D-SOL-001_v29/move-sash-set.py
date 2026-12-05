
"""Reposition the knot and its independently animated sash tabs in both editor endpoints."""
import hashlib
import json
from pathlib import Path
import sys

neutral, peak, neutral_out, peak_out, fit_file, record=map(Path,sys.argv[1:])
fit=json.loads(fit_file.read_bytes())
part_shifts=fit["part_shift_BB"]
tab_follow={"short sash tab":"short sash follow","tall sash tab":"tall sash follow"}
expected={"front fabric knot",*tab_follow}
assert part_shifts.keys()==expected
tab_vertex_shifts=fit.get("vertex_delta_BB",{})

def translate(values, shift):
    return [round(value+d,9) for value,d in zip(values,shift,strict=True)]

def shift_source(src,dest):
    doc=json.loads(src.read_bytes())
    before={}
    for part in sorted(expected):
        e=next(e for e in doc["elements"] if e["name"]==part)
        new=translate(e["origin"],part_shifts[part])
        before[part]={"original_pivot":e["origin"],"new_pivot":new}
        e["origin"]=new
        if part in tab_follow:
            group=next(g for g in doc["groups"] if g["name"]==tab_follow[part])
            group["origin"]=translate(group["origin"],part_shifts[part])
        offsets=tab_vertex_shifts.get(part,{})
        for key,delta in offsets.items():
            e["vertices"][key]=translate(e["vertices"][key],delta)
    dest.write_text(json.dumps(doc,ensure_ascii=False,separators=(",",":"))+"\n",encoding="utf-8")
    return before

first=shift_source(neutral,neutral_out)
assert first==shift_source(peak,peak_out)
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
record.write_text(json.dumps({"shifts":first,"vertex_delta_BB":tab_vertex_shifts,
  "neutral_source_sha256":sha(neutral_out),"peak_source_sha256":sha(peak_out)},indent=2)+"\n",encoding="utf-8")
