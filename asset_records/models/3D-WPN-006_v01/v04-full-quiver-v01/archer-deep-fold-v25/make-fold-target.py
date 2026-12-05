"""Build the v25 posed endpoints without changing the armature or neutral mesh."""
import json,hashlib,shutil,sys
from pathlib import Path

neutral,peak,neutral_out,peak_out,report,*recipes=map(Path,sys.argv[1:])
shutil.copyfile(neutral,neutral_out)
doc=json.loads(peak.read_bytes())
table={}
for filename in recipes:
    x=json.loads(filename.read_bytes())
    entry=next(e for e in doc["elements"] if e["name"]==x["panel"])
    expected=x["endpoint_delta_BB"]
    assert entry["vertices"].keys()==expected.keys()
    changed=0
    for label,old in entry["vertices"].items():
        v=expected[label]
        if all(abs(a)<1e-10 for a in v):
            continue
        entry["vertices"][label]=[round(a+b,9) for a,b in zip(old,v,strict=True)]
        changed+=1
    table[x["panel"]]={"modified_vertices":changed,"fit_inclination_deg":x["picked"]["hem_angle_deg"],
         "fit_vertical_drop_BB":x["picked"]["hem_vertical_drop_BB"],"previous_inclination_deg":x["baseline"]["hem_angle_deg"]}
peak_out.write_text(json.dumps(doc,ensure_ascii=False,separators=(",",":"))+"\n",encoding="utf-8")
record={str(p.name):hashlib.sha256(p.read_bytes()).hexdigest() for p in (neutral_out,peak_out)}
report.write_text(json.dumps({"source_model":peak.name,"changes":table,"sha256":record},indent=2)+"\n",encoding="utf-8")

