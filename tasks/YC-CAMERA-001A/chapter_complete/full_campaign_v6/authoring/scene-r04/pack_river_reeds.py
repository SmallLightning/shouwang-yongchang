"""Replant both legacy reed sources as one shared shoreline mesh."""
import argparse
from copy import deepcopy
import json
import math
import re
from pathlib import Path

import numpy as np

from finish_riverbank_transition import GAME, RiverProfile, surface
from pack_river_lotus import hull_box, load_poses, srgb, swept_clearance
from pack_shore_stones import (attach_material, attribute_ids, compact, components,
                               first, indices, same_render_data, vertices)


BANK=Path("quality_models/bank-stone-reeds.glb")
NEAR=Path("scene_new/static-decor.glb")
OVERVIEW=Path("scene_new/overview-static-decor.glb")
RIVER_FAR=Path("v6models/river-far.glb")
WATER=Path("quality_models/river.glb")
LAND=Path("quality_models/land.glb")
SILT=Path("quality_models/bank.glb")
VESSEL=Path("v2models/MIL-ENEMY-BOAT-01.glb")
SKIFF=Path("quality_models/moored-skiff.glb")
XZ=[0,2]


def clusters(points, distance, members):
    neighborhood=np.linalg.norm(points[:,None,XZ]-points[None,:,XZ],axis=2)<distance
    rest=set(range(len(points)))
    roots=[]
    while rest:
        queue=[min(rest)]
        rest.remove(queue[0])
        group=[]
        while queue:
            i=queue.pop()
            group.append(i)
            for k in np.flatnonzero(neighborhood[i]):
                if k in rest:
                    rest.remove(k)
                    queue.append(k)
        assert len(group)==members, (i,len(group))
        roots.append(points[group].mean(0))
    return sorted(roots,key=lambda point:point[0])


def survey(bank, river):
    p=first(bank); v=vertices(bank,p); f=indices(bank,p)
    assert len(f)==4780 and np.isclose(v["TEXCOORD_0"][f,0],.4625,atol=1.e-6).all()
    xyz=v["POSITION"]
    island=components(xyz,f)
    close=[]
    for k in np.unique(island):
        nodes=xyz[f[island==k]].reshape(-1,3)
        close.append(nodes[np.abs(nodes[:,1]-nodes[:,1].min())<.0005].mean(0))
    assert len(close)==210
    p=first(river); v=vertices(river,p); f=indices(river,p)
    colors=v["COLOR_0"][f]
    stalk=np.isclose(colors,srgb("849764"),atol=2.e-6).all((1,2))
    plume=np.isclose(colors,srgb("99724a"),atol=2.e-6).all((1,2))
    assert np.all(stalk|plume) and len(f)==3302
    face=v["POSITION"][f][stalk]
    stems=face[(np.abs(face[:,:,1]+.06)<2.e-6).sum(1)==2]
    mid=np.asarray([q[np.argsort(q[:,1])[:2]].mean(0) for q in stems])
    assert len(mid)==234
    return clusters(np.array(close),.39,5), clusters(mid,1.1,9)


def rock_bounds(bank):
    part=bank.d["meshes"][0]["primitives"][1]
    pos=vertices(bank,part)["POSITION"]
    face=indices(bank,part)
    group=components(pos,face)
    islands=[pos[face[group==i]][:,:,XZ] for i in np.unique(group)]
    return (np.array([p.min((0,1)) for p in islands]),np.array([p.max((0,1)) for p in islands]))


class BankSurface:
    def __init__(self, source):
        shapes=[]
        for path in (LAND,SILT):
            model=surface.GLB(source/path)
            part=first(model)
            shapes.extend(vertices(model,part)["POSITION"][indices(model,part)])
        shapes=np.asarray(shapes)
        a,b,c=shapes[:, :, XZ].transpose(1,0,2)
        u,v=b-a,c-a
        det=u[:,0]*v[:,1]-u[:,1]*v[:,0]
        use=np.abs(det)>1.e-8
        self.lo,self.hi=shapes[use][:,:,XZ].min(1),shapes[use][:,:,XZ].max(1)
        self.a,self.u,self.v,self.det=a[use],u[use],v[use],det[use]
        self.y=shapes[use,:,1]

    def height(self,point):
        takes=np.flatnonzero(((self.lo<=point+1e-5)&(self.hi>=point-1e-5)).all(1))
        d=point-self.a[takes]
        u=(d[:,0]*self.v[takes,1]-d[:,1]*self.v[takes,0])/self.det[takes]
        v=(self.u[takes,0]*d[:,1]-self.u[takes,1]*d[:,0])/self.det[takes]
        inside=(u>=-1e-5)&(v>=-1.e-5)&(u+v<=1.00001)
        if not np.any(inside):
            return -np.inf
        h=self.y[takes]
        return float(np.max((h[:,0]+u*(h[:,1]-h[:,0])+v*(h[:,2]-h[:,0]))[inside]))


def projection(points,a,b):
    axis=b-a
    size=np.dot(axis,axis)
    t=np.clip((points-a)@axis/size,0,1)
    return np.linalg.norm(points-(a+t[:,None]*axis),axis=1)


def infrastructure(points):
    x,z=points.T
    dock=(x>43.30)&(x<57.95)&(z>48.65)&(z<59.80)
    timber=projection(points,np.array((19.97268,58.59631)),np.array((33.33675,73.72268)))<2.09
    bridge=projection(points,np.array((77.24727,70.05124)),np.array((91.05191,52.13456)))<2.84
    return not bool((dock|timber|bridge|(x<1.70)|(x>169.)).any())


def parts(library):
    groups=[[] for _ in range(4)]
    for node in library.d["nodes"]:
        assert not {"matrix","translation","rotation"}.intersection(node)
        _,idx,typ=node["name"].split("_",2)
        p,=library.d["meshes"][node["mesh"]]["primitives"]
        groups[int(idx)].append((typ,vertices(library,p),indices(library,p)))
    assert [len(g) for g in groups]==[3,3,4,4]
    return groups


def transform(angle):
    c,s=math.cos(angle),math.sin(angle)
    return np.array(((c,0,s),(0,1,0),(-s,0,c)))


def mix_bank_reeds(source,near,mid,harbor,library,bank,poses):
    profile=RiverProfile(source/WATER)
    water=surface.GLB(source/WATER)
    y=vertices(water,first(water))["POSITION"][:,1]
    assert np.ptp(y)<1.e-7
    y=float(y[0])
    land=BankSurface(source)
    lo_rock,hi_rock=rock_bounds(bank)
    hull_min,hull_max=hull_box(source/VESSEL)
    skiff_min,skiff_max=hull_box(source/SKIFF)
    # Include the projecting rowing blades when reserving the boat corridor.
    padding=np.array([.37,.07])
    skiff=np.array([[49.8,51.18,0.]])
    rng=np.random.default_rng(1556)
    field,points,mats=[],[],[]
    stems=0
    anchors=[]
    x_steps=(0,-.50,.50,-.95,.95,-1.42,1.42,-2.0,2.0,-2.7,2.7,-3.6,3.6,-4.8,4.8,-6.0,6.0)
    for i,old in enumerate((*near,*mid,*harbor)):
        kind="bank" if i<len(near) else "channel" if i<len(near)+len(mid) else "harbor"
        x0,_,z0=old
        first_bank=1 if z0>np.interp(x0,profile.x,(profile.left+profile.right)*.5) else -1
        sides=(first_bank,) if kind=="bank" else (first_bank,-first_bank)
        types=[i%2,(i+1)%2] if (i%5==1 and kind=="channel") else [i%2,(i+1)%2,2+i%2]
        offsets=np.array(([-.133,.108],[-.141,.131,.023])[len(types)-2])
        stagger=np.array(([-.016,.035],[.045,-.023,.111])[len(types)-2])
        scales=rng.uniform(.79,1.08,len(types))
        angles=rng.uniform(-.63,.63,len(types))
        solution=None
        for side in sides:
            curve=profile.right if side>0 else profile.left
            for step in x_steps:
                x=x0+step
                wanted=float(np.interp(x,profile.x,curve))
                bank_slope=(np.interp(x+.19,profile.x,curve)-np.interp(x-.19,profile.x,curve))/.38
                tangent=np.array([1,bank_slope]);tangent=tangent/np.linalg.norm(tangent)
                outward=side*np.array([-tangent[1],tangent[0]])
                for depth in (.19,.31,.45,.09):
                    anchor=np.array([x,wanted])+outward*depth
                    if any(np.linalg.norm(anchor-v)<.93 for v in anchors):
                        continue
                    ground=anchor+offsets[:,None]*tangent+stagger[:,None]*outward
                    if not infrastructure(ground):
                        continue
                    if np.any(((ground[:,None,:]>lo_rock-.048)&(ground[:,None,:]<hi_rock+.048)).all(2)):
                        continue
                    heights=np.asarray([land.height(p) for p in ground])
                    if ((heights<y-.047)|(heights>y+.64)).any():
                        continue
                    angles_world=math.atan2(outward[1],outward[0])+angles
                    transforms=[transform(-a) for a in angles_world]
                    translations=np.column_stack((ground[:,0],heights-.019,ground[:,1]))
                    cloud=[]
                    for j,v in enumerate(types):
                        local=np.concatenate([a["POSITION"] for _,a,_ in library[v]])
                        cloud.append(local@transforms[j].T*scales[j]+translations[j])
                    combined=np.concatenate(cloud)[:,XZ]
                    if not infrastructure(combined):
                        continue
                    dynamic=swept_clearance(combined,poses,hull_min-padding,hull_max+padding)
                    mooring=swept_clearance(combined,skiff,skiff_min-.1,skiff_max+.1)
                    if min(dynamic,mooring)<.20:
                        continue
                    solution=(anchor,ground,heights,transforms,translations,dynamic,mooring)
                    break
                if solution:
                    break
            if solution:
                break
        if solution is None:
            raise ValueError(f"No plantable ground near {kind} cluster {i}: {x0:.2f} {z0:.2f}")
        anchor,ground,height,transforms,translations,dynamic,mooring=solution
        anchors.append(anchor)
        bases=[];shade=rng.uniform(.82,1.)
        min_root_depth=np.inf
        for j,v in enumerate(types):
            for name,a,ids in library[v]:
                rot=transforms[j];move=translations[j]
                new_pos=a["POSITION"] @ rot.T*scales[j]+move
                if name=="stem":
                    min_root_depth=min(min_root_depth,height[j]-float(new_pos[:,1].min()))
                    bases.append([float(ground[j,0]),float(ground[j,1]),float(height[j])])
                tangent=np.column_stack((a["TANGENT"][:,:3] @ rot.T,a["TANGENT"][:,3]))
                points.append({"POSITION":new_pos,"NORMAL":a["NORMAL"]@rot.T,"TANGENT":tangent,
                               "TEXCOORD_0":a["TEXCOORD_0"],"COLOR_0":np.tile((shade,shade,shade),(len(new_pos),1))})
                mats.append(ids+stems)
                stems+=len(new_pos)
        assert min_root_depth>.075
        sd=float(profile.edge(*anchor))
        assert 0<sd<.65
        field.append({"group":i,"source":kind,"old_xz":[float(x0),float(z0)],"new_xz":anchor.tolist(),
                      "soil_surface_samples":bases,"shore_signed_offset_H":sd,"smallest_root_burial_H":min_root_depth,
                      "boat_envelope_clearance_H":dynamic,"moored_boat_clearance_H":mooring,"variants":types})
    return {k:np.concatenate([v[k] for v in points]) for k in points[0]},np.concatenate(mats),field


def remove_channel_reeds(model, target):
    first_draw,lotus=model.d["meshes"][0]["primitives"]
    kept=deepcopy(lotus)
    model.d["meshes"][0]["primitives"]=[kept]
    for key in ("materials","extensionsUsed","extensionsRequired"):
        if key=="materials":
            model.d[key]=[model.d[key][kept["material"]]]
        else:
            model.d.pop(key,None)
    kept["material"]=0
    compact(model)
    model.save(target)


def dock_reeds(source,output):
    """Join only the two wharf reeds to the bank batch; the farm instance is separate data."""
    file=Path("V6SceneData.lua")
    text=(source/file).read_bytes().decode("utf8")
    expression=(r'\{\["id"\]="reed",\["path"\]="scene_new/98-reed-color\.glb",'
                r'\["pos"\]=\{([^}]+)\},\["yaw"\]=[-.\d]+,\["scale"\]=[-.\d]+,'
                r'\["zone"\]="village"\},')
    sites=re.findall(expression,text)
    assert len(sites)==2, "The surveyed wharf reed instances changed"
    changed,count=re.subn(expression,"",text)
    assert count==2
    (output/file).write_bytes(changed.encode("utf8"))
    return [np.asarray([float(v) for v in p.split(",")]) for p in sites]



def repack(source, output, library, poses):
    baseline=surface.GLB(source/BANK)
    legacy_river=surface.GLB(source/RIVER_FAR)
    near,mid=survey(baseline,legacy_river)
    output.mkdir(parents=True,exist_ok=True)
    harbor=dock_reeds(source,output)
    leaves=surface.GLB(library)
    variants=parts(leaves)
    attrs,face,places=mix_bank_reeds(source,near,mid,harbor,variants,baseline,poses)
    original_bank=first(baseline)
    original_blades=vertices(baseline,original_bank)
    groups={}
    for path in (BANK,NEAR,OVERVIEW):
        past=surface.GLB(source/path)
        model=surface.GLB(source/path)
        old=first(model)
        assert all(np.array_equal(v,vertices(model,old)[k]) for k,v in original_blades.items())
        assert np.array_equal(indices(model,old),indices(baseline,original_bank))
        old["attributes"]=attribute_ids(model,attrs)
        old["indices"]=model.acc(face,"SCALAR",5123)
        old["material"]=attach_material(model,leaves)
        compact(model)
        target=output/path
        target.parent.mkdir(parents=True,exist_ok=True)
        model.save(target)
        restored=surface.GLB(target)
        unchanged=0
        for m,n in zip(past.d["meshes"],restored.d["meshes"]):
            for a,b in zip(m["primitives"],n["primitives"]):
                if a is not first(past):
                    assert same_render_data(past,restored,a,b),path
                    unchanged+=len(indices(past,a)) if "indices" in a else len(vertices(past,a)["POSITION"])//3
        assert np.array_equal(indices(restored,first(restored)),face)
        groups[path.as_posix()]={"other_triangles_exact":unchanged,"old_bytes":(source/path).stat().st_size,
                                "new_bytes":target.stat().st_size}
    target=output/RIVER_FAR
    target.parent.mkdir(parents=True,exist_ok=True)
    remove_channel_reeds(surface.GLB(source/RIVER_FAR),target)
    maiden=surface.GLB(target)
    lotus=legacy_river.d["meshes"][0]["primitives"][1]
    assert np.array_equal(indices(legacy_river,lotus),indices(maiden,first(maiden)))
    for key,data in vertices(legacy_river,lotus).items():
        assert np.array_equal(data,vertices(maiden,first(maiden))[key])
    groups[RIVER_FAR.as_posix()]={"lotus_exact":len(indices(maiden,first(maiden))),"old_bytes":(source/RIVER_FAR).stat().st_size,
                                  "new_bytes":target.stat().st_size}
    return {"shallow_reed_groups":len(places),"legacy_bank_groups":len(near),"removed_channel_groups":len(mid),"wharf_reed_groups":len(harbor),
            "pose_samples":len(poses),"legacy_batched_reed_triangles":8082,"new_reed_triangles":len(face),
            "minimum_boat_margin_H":min(i["boat_envelope_clearance_H"] for i in places),
            "minimum_root_burial_H":min(i["smallest_root_burial_H"] for i in places),
            "files":groups,"placement":places}


if __name__=="__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--source",type=Path,default=GAME)
    cli.add_argument("--library",type=Path,required=True)
    cli.add_argument("--poses",type=Path,required=True)
    cli.add_argument("--output",type=Path,required=True)
    args=cli.parse_args()
    assert args.output.resolve()!=args.source.resolve()
    checks=repack(args.source,args.output,args.library,load_poses(args.poses))
    (args.output.parent/"reed-placement.json").write_text(json.dumps(checks,indent=2)+"\n",encoding="utf8")
    print({k:v for k,v in checks.items() if k not in ("placement","files")})
