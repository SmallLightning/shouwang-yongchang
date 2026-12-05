from pathlib import Path
import json,runpy,sys
import numpy as np

def main(repo,file,out):
    helper=runpy.run_path(str(repo/"asset_records/models/3D-VMD-008_v01/runtime-attachment-v01/equipment-follow/build-equipment-follow.py"))
    f=helper["fixture"]
    g,raw=f.read_glb(file)
    clips={e["name"]:e for e in g["animations"]}
    bones=(("Chest",(0,.22,-.28),(.95,.02,.9)),("HandL",(0,-.07,-.18),(.02,.88,.98)))
    for name,_,color in bones:
        v=[(-.022,-.022,-.022),(.022,-.022,-.022),(.022,.022,-.022),(-.022,.022,-.022),
           (-.022,-.022,.022),(.022,-.022,.022),(.022,.022,.022),(-.022,.022,.022)]
        faces=(0,3,2,0,2,1,4,5,6,4,6,7,0,1,5,0,5,4,3,7,6,3,6,2,0,4,7,0,7,3,1,2,6,1,6,5)
        d={"asset":{"version":"2.0"},"scene":0,"scenes":[{"nodes":[0]}],"nodes":[{"mesh":0}],
           "meshes":[],"materials":[{"emissiveFactor":list(color),"doubleSided":True,
             "pbrMetallicRoughness":{"baseColorFactor":[*color,1],"metallicFactor":0,"roughnessFactor":1}}],
           "buffers":[{}],"bufferViews":[],"accessors":[]}
        buf=bytearray()
        a=f.append_accessor(d,buf,v,"f","VEC3",5126,34962,True)
        b=f.append_accessor(d,buf,[[i] for i in faces],"H","SCALAR",5123,34963)
        d["meshes"].append({"primitives":[{"attributes":{"POSITION":a},"indices":b,"material":0}]})
        f.write_glb(d,buf,out/(name+"-marker.glb"))
    def emit(a):
        return "{"+",".join(f"{x:.9f}" for x in a)+"}"
    lines=["return {"]
    for clip in ("Idle","Walk","CrossArms"):
        lines.append(clip+"={")
        stacks=[helper["chain_for"](g,name) for name,_,_ in bones]
        curves=[helper["channels"](g,raw,clips[clip],stack) for stack in stacks]
        for i in range(241):
            points=[]
            for (_,p,_),stack,ch in zip(bones,stacks,curves):
                transform=helper["sample_chain"](g["nodes"],stack,ch,i/240)
                points.extend(helper["point_world"](transform,p))
            lines.append(emit(points)+",")
        lines.append("},")
    lines.append("}")
    (out/"computed-markers.lua").write_text("\n".join(lines)+"\n",encoding="UTF-8")

if __name__=="__main__":
    main(*map(Path,sys.argv[1:]))
