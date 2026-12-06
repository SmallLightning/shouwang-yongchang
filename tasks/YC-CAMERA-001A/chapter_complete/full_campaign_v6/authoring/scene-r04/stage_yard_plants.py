"""Stage the two planted props and their fitted root heights."""
import argparse
import json
from pathlib import Path
import re
import shutil

import numpy as np

from pack_river_reeds import BankSurface
from pack_shore_stones import GLB, first, indices, vertices


GROUND={"C-BAMBOO":-.053, "D-SHRUB":-.055}
FIXTURES={
    "bamboo":("bamboo-clump","C-BAMBOO",.9,(.9,2.05,.9)),
    "shrub":("shrub","D-SHRUB",.9,(1.1,.63,1.0)),
}


def patch_layout(layout):
    result=layout
    for name,baseline in GROUND.items():
        anchor=r'(\["id"\]="'+name+r'",\["pos"\]=\{[\d.]+,)0(,[\d.]+\})'
        result,count=re.subn(anchor,lambda m:m[1]+str(baseline)+m[2],result)
        assert count==1, name
    return result


def stat(path):
    model=GLB(path)
    part,=model.d["meshes"][0]["primitives"]
    attrs=vertices(model,part)
    assert {"TANGENT","NORMAL","TEXCOORD_0"}<=attrs.keys()
    assert len(model.d.get("textures", []))==2
    coords=attrs["POSITION"]
    return coords, len(indices(model,part))


def inspect_feet(kind,settings,xyz,survey,terrain):
    lo,hi=xyz.min(0),xyz.max(0)
    fitting=min(np.asarray(settings[3],float)/(hi-lo))
    out=[]
    for i,name in enumerate(settings[:2]):
        anchor=np.asarray(survey["ground"][name]["center"])
        if i==0:
            scale=settings[2]
            origin=np.array([anchor[0],0,anchor[1]])
            pre_scale=scale
            old_base=scale*survey[kind]["before_low"][1]
        else:
            scale=fitting
            origin=np.array([anchor[0]-scale*(hi[0]+lo[0])*.5,
                             GROUND[name]-scale*lo[1],
                             anchor[1]-scale*(hi[2]+lo[2])*.5])
            pre_scale=float(np.min(np.asarray(settings[3])/(np.asarray(survey[kind]["before_high"])-survey[kind]["before_low"])))
            old_base=0.0
        old_height=(survey[kind]["before_high"][1]-survey[kind]["before_low"][1])*pre_scale
        world=xyz*scale+origin
        foot_xyz=np.unique(world[world[:,1]<=world[:,1].min()+.014],axis=0)
        gap=np.array([terrain.height(q[[0,2]])-q[1] for q in foot_xyz])
        assert np.isfinite(gap).all() and gap.min()>.018,(kind,name,float(gap.min()))
        out.append({"id":name,"anchor":[*anchor],"new_origin":origin.tolist(),"new_scale":float(scale),
                    "fitted_y":GROUND.get(name),"root_samples":len(foot_xyz),
                    "root_burial_min":float(gap.min()),"root_burial_max":float(gap.max()),
                    "before_root_gap_on_surface_center":float(old_base-survey["ground"][name]["surface_center"]),
                    "before_height_above_anchor":float(old_height+old_base),
                    "after_height_above_anchor":float(world[:,1].max()),
                    "world_bounds":[world.min(0).tolist(),world.max(0).tolist()]})
    return out


def main(game,review):
    work=review/"work"
    survey=json.loads((review/"survey.json").read_bytes())
    output=review/"candidate-assets"
    runtime=game/"LayoutR02Data.lua"
    old=runtime.read_bytes().decode("utf8")
    revised=patch_layout(old)
    assert sum(a!=b for a,b in zip(old.splitlines(),revised.splitlines()))==1
    terrain=BankSurface(game)
    (output/"scene_new").mkdir(parents=True,exist_ok=True)
    metrics={}
    for key,fixture in FIXTURES.items():
        filename=survey[key]["filename"]
        file=work/filename
        points,triangles=stat(file)
        np.testing.assert_allclose(points[:,[0,2]].min(0),np.asarray(survey[key]["before_low"])[[0,2]],atol=1e-6)
        np.testing.assert_allclose(points[:,[0,2]].max(0),np.asarray(survey[key]["before_high"])[[0,2]],atol=1e-6)
        metrics[key]={"placements":inspect_feet(key,fixture,points,survey,terrain),
                      "new_triangles":triangles,"old_triangles":survey[key]["triangles"],
                      "new_bytes":file.stat().st_size,"old_bytes":survey[key]["bytes"]}
        shutil.copyfile(file,output/"scene_new"/filename)
    (output/runtime.name).write_bytes(revised.encode("utf8"))
    stage=output/"authoring/map-r02"
    stage.mkdir(parents=True,exist_ok=True)
    json_path=game/"authoring/map-r02/layout-r02-additions.json"
    source=json_path.read_text(encoding="utf8")
    for label,y in GROUND.items():
        pattern=r'(\{"id":"'+label+r'",[^\n}]+)"mode":"现成件占位"'
        source,count=re.subn(pattern,lambda m:m[1]+'"base_y":'+str(y)+',"mode":"现成件占位"',source)
        assert count==1,label
    json.loads(source)
    (stage/json_path.name).write_text(source,encoding="utf8")
    gen_path=game/"authoring/map-r02/build_layout.py"
    builder=gen_path.read_text(encoding="utf8")
    builder=builder.replace('spec={"id":pid,"pos":[x,0,z]','spec={"id":pid,"pos":[x,p.get("base_y", 0),z]')
    assert 'p.get("base_y", 0)' in builder
    compile(builder,str(gen_path),"exec")
    (stage/gen_path.name).write_text(builder,encoding="utf8")
    (review/"planting-fit.json").write_text(json.dumps(metrics,indent=2)+"\n",encoding="utf8")
    print(json.dumps(metrics,ensure_ascii=False))


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("review",type=Path)
    main(Path.cwd(),p.parse_args().review)
