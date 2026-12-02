"""Small glTF binary reader/writer for these controlled fixtures."""
import json, struct, io
from pathlib import Path
import numpy as np
from PIL import Image
from copy import deepcopy

ROOT=Path(__file__).resolve().parent
OLD=ROOT.parent/"YC-011A"
TYPES={5126:"<f4",5123:"<u2",5121:"u1",5125:"<u4"}
WIDTH={"SCALAR":1,"VEC2":2,"VEC3":3,"VEC4":4,"MAT4":16}

class GLB:
    def __init__(self,path=None):
        if path:
            raw=Path(path).read_bytes()
            n=struct.unpack_from("<I",raw,12)[0]
            self.d=json.loads(raw[20:20+n])
            self.buf=bytearray(raw[28+n:28+n+self.d["buffers"][0]["byteLength"]])
        else:
            self.d=dict(asset=dict(version="2.0",generator="YC-011A-R1"),nodes=[],scenes=[dict(nodes=[0])],scene=0,meshes=[],materials=[],bufferViews=[],accessors=[])
            self.buf=bytearray()
    def view(self,raw):
        self.buf+=bytes(-len(self.buf)%4)
        vs=self.d["bufferViews"];vs.append(dict(buffer=0,byteOffset=len(self.buf),byteLength=len(raw)));self.buf.extend(raw)
        return len(vs)-1
    def acc(self,data,kind,component=5126):
        arr=np.array(data,dtype=TYPES[component]).reshape(-1,WIDTH[kind])
        item=dict(bufferView=self.view(arr.tobytes()),componentType=component,count=len(arr),type=kind)
        if kind!="MAT4":item.update(min=arr.min(0).tolist(),max=arr.max(0).tolist())
        self.d["accessors"].append(item);return len(self.d["accessors"])-1
    def read(self,i):
        a=self.d["accessors"][i];v=self.d["bufferViews"][a["bufferView"]];typ=np.dtype(TYPES[a["componentType"]]);w=WIDTH[a["type"]]
        return np.ndarray((a["count"],w),dtype=typ,buffer=self.buf,offset=v.get("byteOffset",0)+a.get("byteOffset",0),strides=(v.get("byteStride",w*typ.itemsize),typ.itemsize)).copy()
    def texture(self,image):
        f=io.BytesIO();image.save(f,format="PNG")
        self.d.update(images=[dict(bufferView=self.view(f.getvalue()),mimeType="image/png")],textures=[dict(source=0,sampler=0)],samplers=[dict(magFilter=9728,minFilter=9728)])
        self.d["materials"]=[dict(pbrMetallicRoughness=dict(baseColorTexture=dict(index=0),roughnessFactor=.92,metallicFactor=0),doubleSided=True)]
    def save(self,path):
        self.d["buffers"]=[dict(byteLength=len(self.buf))]
        j=json.dumps(self.d,separators=(",",":")).encode();j+=b" "*(-len(j)%4)
        b=bytes(self.buf)+bytes(-len(self.buf)%4)
        Path(path).write_bytes(struct.pack("<4sII",b"glTF",2,28+len(j)+len(b))+struct.pack("<I4s",len(j),b"JSON")+j+struct.pack("<I4s",len(b),b"BIN\0")+b)

