"""Apply the published color swatches to the matching embedded flag texture for review."""
from hashlib import sha256
import io
import json
from pathlib import Path
import struct
import subprocess
import sys

from PIL import Image

HEAD="5094230a73f653a0e32413176f2a62206837d970"
ROOT="asset_records/models/3D-BAT-003_v01"

def main(repo,stage):
    def published(name):
        return subprocess.check_output(["git","-C",str(repo),"cat-file","blob",f"{HEAD}:{ROOT}/{name}"])

    source=published("3D-BAT-003_flags_DRAFT_v01.glb")
    blank=published("3D-BAT-003_cloth_blank_DRAFT_v01.png")
    jlen,tag=struct.unpack_from("<I4s",source,12)
    assert tag==b"JSON"
    doc=json.loads(source[20:20+jlen])
    blen,tag=struct.unpack_from("<I4s",source,20+jlen)
    assert tag==b"BIN\0"
    blob=source[28+jlen:28+jlen+blen]

    def embedded(i):
        view=doc["bufferViews"][doc["images"][i]["bufferView"]]
        start=view.get("byteOffset",0)
        return blob[start:start+view["byteLength"]]

    def rgba(data):
        with Image.open(io.BytesIO(data)) as img:
            assert img.size==(128,128)
            return img.convert("RGBA").tobytes()

    idx,=(i for i in range(len(doc["images"])) if rgba(embedded(i))==rgba(blank))
    selected=[]
    for mesh in doc["meshes"]:
        tex=[]
        for p in mesh["primitives"]:
            base=doc["materials"][p["material"]]["pbrMetallicRoughness"]["baseColorTexture"]
            tex.append(doc["textures"][base["index"]]["source"])
        if idx in tex:
            selected.append(mesh["name"])
    assert sorted(selected)==["army_cloth","squad_cloth"]
    keys={"INDIGO":"faded_indigo","OCHRE":"dark_ochre"}
    metadata={"commit":HEAD,"source_sha256":sha256(source).hexdigest(),
              "original_blank_sha256":sha256(blank).hexdigest(),"cloth_meshes":selected,"variants":{}}
    stage.joinpath("BASE.glb").write_bytes(source)
    for name,key in keys.items():
        texture_name=f"3D-BAT-003_cloth_{key}_DRAFT_v01.png"
        alternative=published(texture_name)
        assert rgba(alternative)!=rgba(blank)
        modified=json.loads(source[20:20+jlen])
        data=bytearray(blob)
        data.extend(bytes(-len(data)%4))
        offset=len(data)
        data.extend(alternative)
        modified["images"][idx]["bufferView"]=len(modified["bufferViews"])
        modified["bufferViews"].append({"buffer":0,"byteOffset":offset,"byteLength":len(alternative)})
        modified["buffers"][0]["byteLength"]=len(data)
        data.extend(bytes(-len(data)%4))
        mapping=json.dumps(modified,separators=(",",":")).encode()
        mapping+=b" "*(-len(mapping)%4)
        content=(struct.pack("<4sII",b"glTF",2,28+len(mapping)+len(data))+
                 struct.pack("<I4s",len(mapping),b"JSON")+mapping+
                 struct.pack("<I4s",len(data),b"BIN\0")+data)
        stage.joinpath(name+".glb").write_bytes(content)
        metadata["variants"][name]={"published_texture":texture_name,"texture_sha256":sha256(alternative).hexdigest(),
                                     "diagnostic_glb_sha256":sha256(content).hexdigest()}
    stage.joinpath("FLAG_COLOR_INPUTS.json").write_text(json.dumps(metadata,indent=2)+"\n",encoding="utf-8")
    print(json.dumps(metadata,indent=2))


if __name__=="__main__":
    main(*map(Path,sys.argv[1:]))
