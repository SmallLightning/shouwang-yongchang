"""Create the v08 local CrossArms candidate without changing model or unrelated clips."""
from copy import deepcopy
import json
from pathlib import Path
import sys
from uuid import UUID, uuid5

old_file,fit_file,new_file=map(Path,sys.argv[1:])
doc=json.loads(old_file.read_bytes())
fit=json.loads(fit_file.read_bytes())
cross,=(clip for clip in doc["animations"] if clip["name"]=="CrossArms")
assert cross["length"]==1 and len(cross["animators"])==4
# Angle rows follow Blockbench's existing R1 shoulder and elbow convention.
for node in cross["animators"].values():
    name=node["name"]
    i=fit["joints"].index(name)
    beginning,apex,end=deepcopy(node["keyframes"])
    assert [frame["time"] for frame in (beginning,apex,end)]==[0,.5,1]
    def keyframe(src,time,angles):
        row=deepcopy(src)
        row["time"]=time
        row["uuid"]=str(uuid5(UUID(src["uuid"]),f"v08-{time:.3f}"))
        row["data_points"]=[{axis:format(angle,"g") for axis,angle in zip("xyz",angles)}]
        return row
    node["keyframes"]=[beginning,keyframe(apex,.235,fit["middle"][i]),
        keyframe(apex,.5,fit["peak"][i]),keyframe(apex,.765,fit["middle"][i]),end]
new_file.write_text(json.dumps(doc,ensure_ascii=False,separators=(",",":"))+"\n",encoding="utf-8")
