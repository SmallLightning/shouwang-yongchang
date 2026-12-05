"""Summarize tested contact intervals and fail on unexpected new external/eye crossings.
Head skin, scalp backing, and hair-shell contacts are shown separately for visual review.
"""
import json,sys
from pathlib import Path
a,b=map(Path,sys.argv[1:]);d=json.loads(a.read_bytes())
assert len(d["actions"])==7 and all(t["valid"] and not t["self_crossings"] and not t["coplanar_positive_areas"] for t in d["topology"].values())
act={}
for clip,v in d["actions"].items():
 row={}
 for cat in ("hair_to_hair","forehead_root","eyes_or_brows","external"):
  sub=[(k,z) for k,z in v.items() if z["category"]==cat]
  def short(k):return " | ".join(p.rsplit("/",1)[-1] for p in k.split(" | "))
  row[cat]={"positive_pairs_old":sum(bool(z["old"]) for k,z in sub),"positive_pairs_new":sum(bool(z["new"]) for k,z in sub),"added_contacts":{short(k):z['added'] for k,z in sub if z["added"]}}
 act[clip]=row
dout={"geometry_source":a.name,"runtime_sha256":d["runtime_sha256"],"samples_per_clip":d["samples_per_clip"],"pairs_per_clip":d["pairs_per_clip"],"total_meshes":d["total_meshes"],"edited_meshes":d["edited_meshes"],"unchanged_other_meshes":d["unchanged_other_meshes"],"existing_animation_tracks":d["unchanged_animation_tracks"],"existing_pixel_identical_atlases":len(d["unchanged_decoded_textures"]),"changed_mesh_names":sorted(d["topology"]),"separate_restrictions":"Anatomical roots and hair/hair layers require visual inspection. Transverse crossings omit coplanar inter-shell contact and do not measure screen-space occlusion.","all_edited_closed_without_detected_self_crossing":True,"actions":act}
b.write_text(json.dumps(dout,indent=2)+'\n')
print({"external":{cl:p["external"]["added_contacts"] for cl,p in act.items() if p["external"]["added_contacts"]},"eyes_or_brows":{cl:p["eyes_or_brows"]["added_contacts"] for cl,p in act.items() if p["eyes_or_brows"]["added_contacts"]}})
if any(row[cat]["added_contacts"] for row in act.values() for cat in ("external","eyes_or_brows")):sys.exit(2)
