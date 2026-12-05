"""Compare a single model instance's posture before and after a full-weight morph."""
import hashlib,json,sys
from pathlib import Path
import numpy as np
from PIL import Image

root=Path(sys.argv[1])
caps=json.loads((root/"FOLLOW_CAPTURES.json").read_bytes())["same_pose"]
photos={f.stem:np.asarray(Image.open(f).convert("RGB")) for f in (root/"frames").glob("*.png")}
assert len(photos)==22
def changed(a,b):
    p,q=(photos[k] for k in (a,b))
    assert p.shape==q.shape
    y,x=np.where(np.any(p!=q,axis=2))
    return {"count":len(x),"bbox":([int(x.min()),int(y.min()),int(x.max()),int(y.max())] if len(x) else [])}
result={}
for label in ("IDLE","WALK","BEND"):
    key="PRE_"+label
    for which in ("AFTER","REPEAT"):
        k=which+"_"+label
        if k not in caps: continue
        a,b=(caps[n]["pose"] for n in (key,k))
        result[k]={"seconds":[a["t"],b["t"]],"unreset":changed(key+"_OLD",k+"_OLD"),
            "explicit_zero":changed(key+"_NEW",k+"_NEW")}
print(json.dumps(result,ensure_ascii=False))
sha=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
(root/"STATE_RECOVERY_RGB.json").write_text(json.dumps({"pre_and_post_Phases":result,"before_input_sha256":sha(root/"inputs/old-worn-full.glb"),
  "reset_input_sha256":sha(root/"inputs/new-worn-full.glb"),"same_frame_pairs":caps},indent=2)+"\n",encoding="utf-8")

