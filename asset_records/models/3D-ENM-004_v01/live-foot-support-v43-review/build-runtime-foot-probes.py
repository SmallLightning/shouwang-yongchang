"""Precompute a compact shoe probe set from the exact GLB used by the live controller."""
from hashlib import sha256
import json
from math import ceil
from pathlib import Path
import runpy
import sys

import numpy as np

HERTZ=60
SCALE=16/33.585


def probe_subset(vertices):
    """Include all unique extreme points for a dense set of foot-local directions."""
    theta=np.linspace(0,2*np.pi,72,endpoint=False)
    pitch=np.linspace(-np.pi/2,np.pi/2,37)
    x=np.cos(theta)[:,None]*np.cos(pitch)
    y=np.broadcast_to(np.sin(pitch),x.shape)
    z=np.sin(theta)[:,None]*np.cos(pitch)
    directions=np.stack((x,y,z),axis=2).reshape(-1,3)
    extremes=np.unique(np.argmax(directions@vertices[:,:3].T,axis=1))
    return vertices[extremes]


def main(asset, output):
    baseline=asset/"locomotion-v34-review/character.glb"
    fit=runpy.run_path(str(asset/"appearance-v14-review/fit-coat-motion.py"))
    loader=runpy.run_path(str(asset/"locomotion-v32-review/build-profile.py"))
    model=fit["Model"](baseline)
    shoes={f:np.unique(np.round(p,9),axis=0) for f,p in loader["shoe_vertices"](model).items()}
    good={f:probe_subset(p) for f,p in shoes.items()}
    summary={"source_sha256":sha256(baseline.read_bytes()).hexdigest(),"sample_hertz":HERTZ,
             "points_by_foot":{f:len(p) for f,p in good.items()},"source_shoe_points":{f:len(p) for f,p in shoes.items()},
             "clips":{}}
    with (output/"foot-profile.lua").open("w",encoding="ascii",newline="\n") as lua:
        lua.write("return {\n")
        for animation in model.doc["animations"]:
            name=animation["name"]
            assert name.replace("_","").isalnum()
            curves=model.curves(name)
            duration=max(float(t[-1]) for tracks in curves.values() for t,_ in tracks.values())
            steps=ceil(duration*HERTZ-1e-6)
            times=np.linspace(0,duration,steps+1)
            assert duration>0 and steps>0
            summary["clips"][name]={"seconds":duration,"knots":len(times)}
            lua.write(f'["{name}"]={{duration={duration:.9f},steps={steps},rows={{\n')
            for t in times:
                pose=model.world(curves,t)
                vertices=np.concatenate([(points@pose[model.ids[f]].T)[:,:3]*SCALE for f,points in good.items()])
                terms=",".join(f"{float(value):.7f}" for value in vertices.flat)
                lua.write("{"+terms+"},\n")
            lua.write("}},\n")
        lua.write("}\n")
    (output/"FOOT_PROFILE.json").write_text(json.dumps(summary,indent=2)+"\n",encoding="utf-8")
    print("probes per foot",summary["points_by_foot"],"animations",len(summary["clips"]))


if __name__=="__main__":
    main(*map(Path,sys.argv[1:]))

