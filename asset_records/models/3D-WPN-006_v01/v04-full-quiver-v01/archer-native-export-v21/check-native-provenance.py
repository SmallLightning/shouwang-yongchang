"""Record the native exporter responses and semantic output from the isolated repeat."""
import base64
import hashlib
import io
import json
from pathlib import Path
import runpy
import sys

import numpy as np
from PIL import Image

repo,root,work,final=map(Path,sys.argv[1:])
r=repo/"asset_records/models/3D-VMD-008_v01/runtime-attachment-v01"
pack=runpy.run_path(str(r/"equipment-follow/build-equipment-follow.py"))["fixture"]
acc=runpy.run_path(str(repo/"asset_records/models/3D-ENM-004_v01/appearance-v14-review/fit-coat-motion.py"))["accessor"]
sha=lambda b:hashlib.sha256(b).hexdigest()
def unpack_images(d,b):
    images={}
    for t in d["textures"]:
        v=d["bufferViews"][d["images"][t["source"]]["bufferView"]]
        start=v.get("byteOffset",0)
        data=b[start:start+v["byteLength"]]
        pixels=np.asarray(Image.open(io.BytesIO(data)).convert("RGBA"))
        images[t["name"]]={"embedded_png_sha256":sha(data),"RGBA_sha256":sha(pixels.tobytes()),"height_width":list(pixels.shape[:2]),
                           "max_alpha":int(pixels[...,3].max())}
    return images
report={}
for name in ("NEUTRAL","PEAK"):
    file=f"3D-SOL-001_v21_{name}_BLOCKBENCH_NATIVE.glb"
    f=root/file
    receipt=work/"persistent-debug"/(name+".capture.json")
    actual=json.loads(receipt.read_bytes())
    assert actual["version"]=="5.2.2" and len(actual["atlas"])==5
    assert base64.b64decode(actual["glb"],validate=True)==f.read_bytes()
    other=work/"repro-native/artifacts"/file
    d,b=pack.read_glb(f)
    x,y=pack.read_glb(other)
    assert set(d)==set(x)
    assert all(d[k]==x[k] for k in d if k not in {"images","bufferViews"})
    assert all(np.array_equal(acc(d,b,j),acc(x,y,j)) for j in range(len(d["accessors"])))
    images=unpack_images(d,b)
    assert images==unpack_images(x,y) and all(x["max_alpha"]>0 for x in images.values())
    initial,blank=pack.read_glb(work/"blank-first"/file)
    failed_images=unpack_images(initial,blank)
    assert all(x["height_width"]==[16,16] and x["max_alpha"]==0 for x in failed_images.values())
    report[name]={"native_sha256":sha(f.read_bytes()),"native_receipt_absolute_path":str(receipt),
      "native_receipt_sha256":sha(receipt.read_bytes()),"reexport_sha256":sha(other.read_bytes()),
      "native_replay_byte_identical":f.read_bytes()==other.read_bytes(),
      "identical_replay_accessors":len(d["accessors"]),"native_images":images,"rejected_initial_images":failed_images}
v21=root/"3D-SOL-001_v21_NATIVE_DORA.glb"
assert sha(v21.read_bytes())==sha((final/"new-worn-full.glb").read_bytes())
for f in (root/"frames").glob("*.png"):
    assert sha(f.read_bytes())==sha((final/f.name).read_bytes())
(root/"NATIVE_PROVENANCE.json").write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")

