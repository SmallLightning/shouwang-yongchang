"""Fit a shallow folded fabric receiver to each v03 sash endpoint."""
from itertools import product
from pathlib import Path
import json
import runpy
import sys

import numpy as np

P=Path("asset_records/models/3D-WPN-006_v01/v04-full-quiver-v01")

def main(repo,fixture,out):
    baseline=repo/P/"harness-layers-v03"
    older=repo/P/"harness-reuse-v01"
    setup=runpy.run_path(str(repo/P/"check-full-quiver.py"))
    extract=runpy.run_path(str(older/"fit-legacy-harness.py"))
    trial=setup["Trial"](repo,fixture)
    actor=trial.fit["Model"](fixture/"actor-lapel.glb")
    rig=trial.rig
    body=trial.c["skinned_triangles"](actor)
    h=actor.ids["Hips"]
    c=actor.ids["Chest"]
    b=trial.bslot
    rest=actor.world({},0)
    inv=np.linalg.inv(rest[c])
    mark=json.loads((baseline/"SHOULDER.json").read_bytes())
    shape_file=fixture/"shoulder-fit.glb"
    source_mesh,source_data=rig["fixture"].read_glb(shape_file)
    t_raw,_=trial.c["prop_geometry"](rig["fixture"],trial.fit["accessor"],shape_file)
    strap=t_raw@inv[:3,:3].T+inv[:3,3]
    quiver=trial.quiver_setup(np.asarray(mark["quiver_offset"]))
    root=repo/extract["SRC"]
    src_model=trial.fit["Model"](root/"3D-SOL-001_gray_DRAFT_v01.glb")
    authored=json.loads((root/"3D-SOL-001_gray_DRAFT_v01.bbmodel").read_bytes())
    part,=extract["parts"](src_model,authored,("hip connection",))
    _,p,n,uv,idx=part
    e=next(x for x in authored["elements"] if x["name"]=="hip connection")
    r=np.radians(e.get("rotation",[0,0,0])[2])
    src_basis=np.asarray(((np.cos(r),-np.sin(r),0),(np.sin(r),np.cos(r),0),(0,0,1)))
    local=(p-p.mean(axis=0))@src_basis
    coord=(local-local.min(axis=0))/np.ptp(local,axis=0)
    assert np.all(np.minimum(abs(coord),abs(1-coord))<1e-5)
    coord=(coord>.5).astype(float)

    def rect(name,x0,x1,z0,z1,bottom,slope0,slope1):
        x=x0+(x1-x0)*coord[:,0]
        z=z0+(z1-z0)*coord[:,2]
        top=slope0+(slope1-slope0)*coord[:,0]
        y=bottom+(top-bottom)*coord[:,1]
        points=np.column_stack((x,y,z))
        directions=np.zeros_like(points)
        for tri in idx:
            pos=points[tri]
            normal=np.cross(pos[1]-pos[0],pos[2]-pos[0])
            directions[tri]+=normal/np.linalg.norm(normal)
        directions/=np.linalg.norm(directions,axis=1,keepdims=True)
        assert np.all(np.isfinite(directions))
        return name,points,directions,uv,idx

    endpoints={}
    for side,prefix,k in (("front","front",1),("rear","back",0)):
        node=next(x for x in source_mesh["nodes"] if x["name"].startswith(prefix))
        prim=source_mesh["meshes"][node["mesh"]]["primitives"][0]
        pts=np.unique(trial.fit["accessor"](source_mesh,source_data,prim["attributes"]["POSITION"]),axis=0)
        end=np.asarray(mark[side][k])
        v=pts[np.argsort(np.linalg.norm(pts-end,axis=1))[:4]]
        endpoints[side]=v@inv[:3,:3].T+inv[:3,3]

    def row(tri):
        return tri,tri.min(axis=1),tri.max(axis=1)

    clips=tuple(a["name"] for a in actor.doc["animations"])
    channels={act:actor.curves(act) for act in clips}
    def inputs(times):
        constraints=[]
        poses=[]
        for act in clips:
            for t in times:
                w=actor.world(channels[act],float(t))
                original=w[h]
                fix=rest[h]@np.linalg.inv(original)
                def map_tri(pts,m):
                    move=fix@m
                    return pts@move[:3,:3].T+move[:3,3]
                body_world=trial.c["pose_triangles"](body,w)
                entries=[body_world@fix[:3,:3].T+fix[:3,3],map_tri(strap,w[c]),map_tri(quiver,w[c])]
                if act in ("Idle","Walk"):
                    entries.append(map_tri(trial.local_bow,w[b]))
                constraints.append(row(np.concatenate(entries)))
                poses.append({side:map_tri(end,w[c]) for side,end in endpoints.items()})
        return constraints,poses

    def clear(tri,rows):
        lo,hi=tri.min(axis=(0,1)),tri.max(axis=(0,1))
        for item,lower,upper in rows:
            hit=np.all((lower<=hi+1e-7)&(upper>=lo-1e-7),axis=1)
            if hit.any() and len(trial.cross(tri,item[hit])):
                return False
        return True

    quick,ends=inputs(sorted(set(np.arange(37)/37)|{.192,.195426,.199,.23333375,.26667,.804574,.81}))
    fitting={}
    candidates={}
    for side,sign,face,depth0 in (("front",-1,.136875,.154),("rear",1,.133125,.156)):
        pool=[]
        for center,width,top,depth in product((.139,.146,.153),(.035,.045,.053),
                                                (1.013,1.020,1.027),(depth0,depth0+.004,depth0+.008)):
            l,r=center-width*.5,center+width*.5
            s0,s1=top-.007,top+.003
            foot_z=sorted((sign*face,sign*depth))
            plate_z=sorted((sign*depth,sign*(depth+.0035)))
            if side=="front":
                y_base,y_foot=.990,.996
                foot_left=min(r-.006,max(center,l+.012))
                foot_right=r-.002
            else:
                y_base,y_foot=.976,.986
                foot_left,foot_right=l,r
            heel=rect(f"{side} sash pocket fold",foot_left,foot_right,*foot_z,y_base,y_foot,y_foot)
            floor=.989 if side=="front" else .983
            board=rect(f"{side} sash pocket facing",l,r,*plate_z,floor,s0,s1)
            shapes=(heel,board)
            assert not len(trial.cross(heel[1][heel[-1]],board[1][board[-1]]))
            triangles=np.concatenate([points[tri] for _,points,_,_,tri in shapes])
            if not clear(triangles,quick):
                continue
            counts=[]
            centroid=[]
            for scene in ends:
                v=scene[side]
                cap=s0+(s1-s0)*(v[:,0]-l)/(r-l)
                inside=(v[:,0]>=l)&(v[:,0]<=r)&(v[:,1]>=floor)&(v[:,1]<=cap)&(v[:,2]*sign<=depth)
                counts.append(int(inside.sum()))
                m=v.mean(axis=0)
                cap=s0+(s1-s0)*(m[0]-l)/(r-l)
                centroid.append(l<=m[0]<=r and .983<=m[1]<=cap and m[2]*sign<=depth)
            if not all(centroid):
                continue
            score=(sum(counts)/(4*len(counts)),min(counts),-depth,-width,-abs(top-1.020))
            pool.append((score,shapes,(l,r,s0,s1,depth,face)))
        pool.sort(key=lambda x:x[0],reverse=True)
        candidates[side]=pool
        print(side,"coarse full center coverage",len(pool),flush=True)
    dense,ends_dense=inputs(np.arange(481)/481)
    gathered=[]
    for side,pool in candidates.items():
        best=None
        for score,shapes,layout in pool:
            floor=.989 if side=="front" else .983
            p=np.concatenate([v[i] for _,v,_,_,i in shapes])
            if not clear(p,dense):
                continue
            l,r,y0,y1,depth,face=layout
            side_sign=-1 if side=="front" else 1
            count=[]
            centers=[]
            gaps=[]
            for record in ends_dense:
                v=record[side]
                cap=lambda x:y0+(y1-y0)*(x-l)/(r-l)
                m=v.mean(axis=0)
                count.append(int(((v[:,0]>=l)&(v[:,0]<=r)&(v[:,1]>=floor)&(v[:,1]<=cap(v[:,0]))
                                  &(v[:,2]*side_sign<=depth)).sum()))
                centers.append(l<=m[0]<=r and .983<=m[1]<=cap(m[0]) and m[2]*side_sign<=depth)
                gaps.append(float(depth-max(v[:,2]*side_sign)))
            if not all(centers):
                continue
            best=(shapes,layout,count,gaps)
            break
        if best is None:
            raise RuntimeError("No fully screened sash-pocket layout for "+side)
        shapes,layout,count,gaps=best
        gathered.extend(shapes)
        fitting[side]={"pocket_bounds":layout,"samples":len(count),"mean_terminal_corner_coverage":float(np.mean(count)/4),
                       "min_terminal_corners_covered":int(min(count)),"full_end_center_coverage":len(count),
                       "min_facing_gap_to_outermost_corner":min(gaps),"max_facing_gap_to_outermost_corner":max(gaps)}
    extract["write_glb"](trial,out/"waist-pockets.glb",src_model,gathered,{"scale":[1,1,1],"offset":[0,0,0]})
    (out/"FIT.json").write_text(json.dumps({"source_shoulder":setup["sha"](shape_file),"relative_host_bone":"Hips",
         "phases_per_clip":481,"clip_names":clips,"geometry_strict_crossings":0,"sash_front_and_rear_outmost_depth":[.136875,.133125],
         "fitting":fitting,"own_parts_contact":"Fold inner-to-outer face meets the facing's inner plane without mutual strict triangle crossing.","support_area_y":{"front":[.990,.996],"rear":[.976,.986]},"facing_start_y":{"front":.989,"rear":.983}},indent=2)+"\n",encoding="UTF-8")
    print(fitting,flush=True)

if __name__=="__main__":
    main(*map(Path,sys.argv[1:]))
