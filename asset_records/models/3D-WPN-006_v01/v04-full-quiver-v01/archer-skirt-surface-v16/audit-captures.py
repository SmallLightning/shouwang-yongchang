import hashlib,json,re,sys
from pathlib import Path
import numpy as np
from PIL import Image
out=Path(sys.argv[1])
def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()

poses={}
files={}
for line in (out/"DORA_FOLLOW.txt").read_text(encoding="utf-8-sig").splitlines():
    m=re.search(r"\[FOLLOW\] POSE (\S+) (\S+) (\S+) (\S+)",line)
    if m:
        key,clip,t,tag=m.groups()
        poses[key]={"clip":clip,"t":float(t),"variant":tag}
    m=re.search(r"\[FOLLOW\] FRAME (\S+) (\S+) (\d+)x(\d+)",line)
    if m:
        key,clock,w,h=m.groups()
        files[key]={"clock":float(clock),"viewport_size":[int(w),int(h)],
                    "size":list(Image.open(out/"frames"/(key+".png")).size),
                    "sha256":sha(out/"frames"/(key+".png"))}
assert files.keys()==poses.keys() and len(poses)==22
adjacent={}
for label in sorted({n.rsplit("_",1)[0] for n in poses}):
    a,b=label+"_OLD",label+"_NEW"
    assert abs(poses[a]["t"]-poses[b]["t"])<0.0001 and poses[a]["clip"]==poses[b]["clip"]
    pics=[np.asarray(Image.open(out/"frames"/(x+".png")).convert("RGB")) for x in (a,b)]
    py,px=np.where(np.any(pics[0]!=pics[1],axis=2))
    width,height=files[b]["size"]
    assert files[a]["size"]==[width,height]
    assert pics[0].shape==pics[1].shape==(height,width,3)
    if label=="IDLE":
        assert not len(px),label
    box=[int(x) for x in (px.min(),py.min(),px.max(),py.max())] if len(px) else []
    adjacent[label]={"pose":poses[b],"changed_pixels":len(px),"box":box}
(out/"FOLLOW_CAPTURES.json").write_text(json.dumps({"same_pose":adjacent,"native_frames":files},
    indent=2)+"\n",encoding="utf-8")

