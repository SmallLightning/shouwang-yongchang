"""Author a low-step transfer on the measured walk, keeping the lower foot under the body."""
import json
from math import acos, atan2, cos, sin, sqrt
from pathlib import Path
import runpy
import sys

import numpy as np

START, END = 60, 90
HAS_STEP_Z = .75
STEP_TOP = .119999886
SCALE = 16/33.585
CLIP = "Low_Step_Transfer_Trace_DRAFT"
FEET = ("FootR", "FootL")
LEG_NAMES = tuple(name+side for side in "RL" for name in ("Thigh","Shin","Foot"))


def blend(a,b,x):
    q=float(np.clip(x,0,1))
    return a+(b-a)*q*q*(3-2*q)


def rotation_pitch(p):
    c,s=cos(p),sin(p)
    return np.array(((1.,0.,0.),(0.,c,-s),(0.,s,c)))


def translation(p,xyz):
    a=np.eye(4)
    a[:3,:3]=rotation_pitch(p)
    a[:3,3]=xyz
    return a


def world_points(vertices,matrix,root):
    return (vertices@matrix.T)[:,:3]*SCALE*[-1,1,-1]+root


def ground_for(z):
    return np.where((z>=HAS_STEP_Z)&(z<=3.05),STEP_TOP,0)


def lower_required_y(vertices,pitch,ankle,root):
    # Evaluate the exact same vertices with the specified horizontal position but local Y zero.
    provisional=ankle.copy()
    provisional[1]=0
    points=world_points(vertices,translation(pitch,provisional),root)
    terrain=ground_for(points[:,2])
    return float(np.max(terrain-points[:,1]))/SCALE


def pose_geometry(model, previous, targets, hip_height):
    hip=model.ids["Hips"]
    hip_goal=previous[hip][:3,3].copy()
    hip_goal[1]=hip_height
    angles={}
    for f, (ankle, pitch) in targets.items():
        side=f[-1]
        t,s,n=(model.ids[name+side] for name in ("Thigh","Shin","Foot"))
        upper=-model.nodes[s]["translation"][1]
        lower=-model.nodes[n]["translation"][1]
        offset=model.nodes[t]["translation"]
        vertical,fore_aft=(ankle-hip_goal-offset)[1:]
        c=(vertical*vertical+fore_aft*fore_aft-upper*upper-lower*lower)/(2*upper*lower)
        assert c<1+2e-6
        knee=-acos(float(np.clip(c,-1,1)))
        thigh=atan2(-fore_aft,-vertical)-atan2(lower*sin(knee),upper+lower*cos(knee))
        angles.update({t:thigh,s:knee,n:pitch-(thigh+knee)})
    result={}
    for n,before in previous.items():
        pr=model.parents.get(n)
        if pr is None:
            result[n]=before
            continue
        if n in angles:
            local=translation(angles[n],model.nodes[n]["translation"])
        else:
            local=np.linalg.inv(previous[pr])@before
        if n==hip:
            local[:3,3]=hip_goal
        result[n]=result[pr]@local
    for f,(ankle,pitch) in targets.items():
        assert np.max(abs(result[model.ids[f]]-translation(pitch,ankle)))<1e-6
    return result


def add_external_lift(model,pose,offset):
    hip=model.ids["Hips"]
    result={}
    for node,before in pose.items():
        parent=node
        while parent!=hip and parent in model.parents:
            parent=model.parents[parent]
        result[node]=before.copy()
        if parent==hip:
            result[node][1,3]+=offset/SCALE
    return result


def build(asset, output):
    v44=asset/"step-jump-support-v44-review"
    v42=asset/"stop-entry-v42-review"
    v34=asset/"locomotion-v34-review"
    fit=runpy.run_path(str(asset/"appearance-v14-review/fit-coat-motion.py"))
    packing=runpy.run_path(str(asset/"stance-transition-v38-review/author-stance.py"))
    solver=runpy.run_path(str(asset/"support-transfer-v40-review/author-support-height.py"))["bounded_smoothing"]
    enclosure=runpy.run_path(str(asset/"appearance-v18-review/verify-continuous-clearance.py"))
    collision=runpy.run_path(str(asset/"appearance-v27-review/probe-drape.py"))["signed_gaps"]
    source=fit["Model"](v34/"character.glb")
    kept=fit["Model"](v42/"character.glb")
    assert source.nodes==kept.nodes
    boxes=enclosure["enclose_exported_cubes"](source)
    source_curves=source.curves("Walk")
    read=runpy.run_path(str(asset/"physics-v35-review/review-physics.py"))
    raw=(v44/"DORA_LIVE_SUPPORT.txt").read_text(encoding="utf-8")
    rows={int(r[1]):r for r in read["SAMPLE"].findall(raw) if r[0]=="LOW_STEP"}
    checked=json.loads((v44/"NATIVE_LIVE_FOOT_METRICS.json").read_bytes())["LOW_STEP"]["visible_rows"]
    lifts={row["frame"]:row["lift"] for row in checked}
    load=runpy.run_path(str(asset/"locomotion-v32-review/build-profile.py"))
    shoes={k:np.unique(np.round(v,9),axis=0) for k,v in load["shoe_vertices"](source).items()}
    all_frames=range(START,END+1)
    times=np.asarray([float(rows[n][2])-float(rows[START][2]) for n in all_frames],dtype="<f4")
    original=[]
    roots=[]
    for n in all_frames:
        r=rows[n]
        assert r[4:6]==("Walk","Walk") and r[11]=="1" and float(r[10])==0
        p=source.world(source_curves,float(r[6])%1)
        original.append(add_external_lift(source,p,lifts[n]))
        roots.append(np.asarray(list(map(float,r[7:10]))))
    right_contact=67-START
    right_anchor=roots[right_contact][2]-SCALE*original[right_contact][source.ids["FootR"]][2,3]
    left_contact=78-START
    left_anchor=roots[left_contact][2]-SCALE*original[left_contact][source.ids["FootL"]][2,3]
    intended=[]
    heights=[]
    for n,p,root in zip(all_frames,original,roots):
        curve={}
        hip=p[source.ids["Hips"]][1,3]
        max_terms=[]
        for side,f in zip("RL",FEET):
            tf=p[source.ids[f]]
            ankle=tf[:3,3].copy()
            old_angle=atan2(tf[2,1],tf[1,1])
            if side=="R":
                weight=blend(0,1,(n-61)/6)*blend(1,0,(n-73)/5)
                anchor=right_anchor
            else:
                weight=blend(0,1,(n-73)/5)*blend(1,0,(n-81)/8)
                anchor=left_anchor
            ankle[2]=blend(ankle[2],(root[2]-anchor)/SCALE,weight)
            pitch=blend(old_angle,0,weight)
            desired_y=lower_required_y(shoes[f],pitch,ankle,root)
            if side=="R":
                ankle[1]=blend(ankle[1],desired_y,weight)
            else:
                # Start lifting the swing foot before the toe crosses the riser.
                # The reach guard below preserves one planted support during the handoff.
                early=blend(0,1,(n-68)/5)*blend(1,0,(n-80)/6)
                ahead=ankle.copy()
                ahead[2]-=.055/SCALE
                forward_y=lower_required_y(shoes[f],pitch,ahead,root)
                ankle[1]=max(ankle[1],desired_y,blend(ankle[1],max(ankle[1],forward_y),early))
                ankle[1]=blend(ankle[1],desired_y,weight)
            t,s,fnode=(source.ids[name+side] for name in ("Thigh","Shin","Foot"))
            total=-source.nodes[s]["translation"][1]-source.nodes[fnode]["translation"][1]
            side_offset=source.nodes[t]["translation"]
            forward=ankle[2]-side_offset[2]
            max_terms.append(ankle[1]-side_offset[1]+sqrt(total*total-forward*forward))
            curve[f]=(ankle,pitch)
        if n in (START,END):
            for f in FEET:
                tf=p[source.ids[f]]
                curve[f]=(tf[:3,3].copy(),atan2(tf[2,1],tf[1,1]))
        intended.append(curve)
        cap=min(min(max_terms),hip)
        heights.append((hip*SCALE+root[1],cap*SCALE+root[1]))
    known=np.array(heights)
    floor=-known[:,1]
    roof=floor+.025
    floor[0]=roof[0]=-known[0,0]
    floor[-1]=roof[-1]=-known[-1,0]
    pelvis=-solver(floor,roof,128.)
    poses=[]
    rows_out=[]
    def gap(new,group):
        return fit["concatenated"](fit["transform"](boxes[source.ids[name]],new[source.ids[name]]) for name in group)
    for j,(n,p,targets,root) in enumerate(zip(all_frames,original,intended,roots)):
        if n in (START,END):
            new=p
        else:
            new=pose_geometry(source,p,targets,(pelvis[j]-root[1])/SCALE)
        poses.append(new)
        legs=gap(new,LEG_NAMES)
        bounds=min(float(collision(gap(new,("SkirtL","SkirtR")),legs).min()*16),1e4)
        old_low={f:float(np.min(q[:,1]-ground_for(q[:,2]))) for f,shoe in shoes.items()
                 for q in (world_points(shoe,p[source.ids[f]],root),)}
        new_low={f:float(np.min(q[:,1]-ground_for(q[:,2]))) for f,shoe in shoes.items()
                 for q in (world_points(shoe,new[source.ids[f]],root),)}
        rows_out.append({"frame":n,"source_phase":float(rows[n][6]),"carrier":root.tolist(),
                         "baseline_full_shoe_gaps":old_low,"candidate_full_shoe_gaps":new_low,
                         "sampled_skirt_gap_bb":bounds,"pelvis_height_dora":float(pelvis[j])})
    return fit,packing,source,kept,times,original,poses,roots,rows_out,shoes


def main(asset, output):
    fit,pack,src,keep,times,base,poses,roots,frames,shoes=build(asset,output)
    print("lowest skirt gap",min(r["sampled_skirt_gap_bb"] for r in frames))
    for r in frames[6:23]:
        print(r["frame"],r["candidate_full_shoe_gaps"],round(r["sampled_skirt_gap_bb"],5))
    (output/"STEP_TRANSFER_GEOMETRY.json").write_text(json.dumps(frames,indent=2)+"\n",encoding="utf-8")


if __name__=="__main__":
    main(*map(Path,sys.argv[1:]))




