"""Extract exact PR blobs for the local comparison scene."""
from hashlib import sha256
import json
from pathlib import Path
import struct
import subprocess
import sys

commit="5094230a73f653a0e32413176f2a62206837d970"
actors={"SOL001":"3D-SOL-001", "SOL002":"3D-SOL-002", "SOL003":"3D-SOL-003", "ENM001":"3D-ENM-001"}

repo,out=map(Path,sys.argv[1:])
out.mkdir(parents=True,exist_ok=True)
refs=out/"references"
records={}

def blob(path):
    return subprocess.check_output(["git","-C",str(repo),"cat-file","blob",f"{commit}:{path}"])

for code,identifier in actors.items():
    path=f"asset_records/models/{identifier}_v01"
    doc=subprocess.check_output(["git","-C",str(repo),"ls-tree","--name-only",f"{commit}:{path}"]).decode().splitlines()
    references=[p for p in doc if p.startswith("REFERENCE_") and p.endswith(".png")]
    assert len(references)==5 and len([p for p in references if "MAIN" in p])==1
    binary=blob(path+"/assembly/character.glb")
    length,tag=struct.unpack_from("<I4s",binary,12)
    assert tag==b"JSON"
    gltf=json.loads(binary[20:20+length])
    assert len(gltf["skins"][0]["joints"])==27 and any(a["name"]=="Idle" for a in gltf["animations"])
    (out/f"{code}.glb").write_bytes(binary)
    records[code]={"id":identifier,"source":f"{path}/assembly/character.glb","glb_sha256":sha256(binary).hexdigest(),
                   "animations":[a["name"] for a in gltf["animations"]],"references":{}}
    actor_refs=refs/code
    actor_refs.mkdir(parents=True,exist_ok=True)
    for name in references:
        content=blob(path+"/"+name)
        (actor_refs/name).write_bytes(content)
        records[code]["references"][name]=sha256(content).hexdigest()
    (actor_refs/"ROLE_DESIGN_CARD.md").write_bytes(blob(path+"/ROLE_DESIGN_CARD.md"))
(out/"PR20_CAPTURE_INPUTS.json").write_text(json.dumps({"commit":commit,"actors":records},indent=2)+"\n",encoding="utf-8")
for code, item in records.items(): print(code,item["glb_sha256"],item["animations"])
