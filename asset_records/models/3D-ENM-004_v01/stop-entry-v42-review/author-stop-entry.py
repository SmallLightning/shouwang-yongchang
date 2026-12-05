"""Move slope adaptation into the measured walking frames preceding each stop."""
from copy import deepcopy
from hashlib import sha256
import json
from pathlib import Path
import runpy
import sys

import numpy as np

CASES = {
    "RAMP": (113, 129, "Ramp_Stop_Entry_DRAFT"),
    "RAMP_RESTART": (85, 101, "Ramp_Restart_Entry_DRAFT"),
}


def main(asset, output):
    v37 = asset / "foot-surface-v37-review"
    v40 = asset / "support-transfer-v40-review"
    v41 = asset / "sole-alignment-v41-review"
    fit = runpy.run_path(str(asset / "appearance-v14-review/fit-coat-motion.py"))
    packing = runpy.run_path(str(asset / "stance-transition-v38-review/author-stance.py"))
    ankle = runpy.run_path(str(v41 / "author-sole-alignment.py"))
    height = runpy.run_path(str(v40 / "author-support-height.py"))
    shoe_reader = runpy.run_path(str(asset/"locomotion-v32-review/build-profile.py"))
    kept_path = v41 / "character.glb"
    kept = fit["Model"](kept_path)
    older = fit["Model"](v40 / "character.glb")
    base = fit["Model"](asset/"locomotion-v34-review/character.glb")
    doc, binary = deepcopy(kept.doc), bytearray(kept.data)
    nodes = kept.ids
    shoe = {k:np.unique(np.round(v,9),axis=0) for k,v in shoe_reader["shoe_vertices"](kept).items()}
    outsole = {f: p[np.isclose(p[:,1],p[:,1].min(),atol=1.e-8)] for f,p in shoe.items()}
    manifest = json.loads((v37/"CONTACT_INPUTS.json").read_bytes())["samples_by_foot"]
    v40_profile = json.loads((v40/"SUPPORT_PROFILE.json").read_bytes())["cases"]
    v41_profile = json.loads((v41/"SUPPORT_PROFILE.json").read_bytes())["cases"]
    reports, clips = {}, {}
    walk_phase = json.loads((asset/"appearance-v30-review/AUTHOR.json").read_bytes())["recipe"]
    walks = base.curves("Walk")
    for case,(begin, cut, name) in CASES.items():
        spec40,spec41 = v40_profile[case],v41_profile[case]
        original = older.curves(spec40["clip"])
        old_entry = kept.curves(spec41["clip"])
        count = spec40["frame_count"]+cut-begin
        rows = [manifest[f"{case}:{f}:FootR"] for f in range(begin,begin+count)]
        assert all(q["grounded"] and q["yaw"]==0 for q in rows)
        assert all(q["clip"]=="Walk" for q in rows[:cut-begin])
        times=np.asarray([q["t"]-rows[0]["t"] for q in rows],dtype="<f4")
        assert np.all(np.diff(times)>0)
        roots = np.asarray([q["carrier"] for q in rows],dtype=float)
        poses = [base.world(walks,q["phase"]%1.) if i<cut-begin else
                 older.world(original, q["t"]-rows[cut-begin]["t"]) for i,q in enumerate(rows)]
        intercept=spec41["native_plane_intercept"]
        world_angles={}
        baseline_gaps={f:np.asarray([ankle["gaps"](p,w[nodes[f]],root,intercept).min()
                                      for w,root in zip(poses,roots)]) for f,p in shoe.items()}
        for f in shoe:
            before=np.asarray([ankle["angle"](w[nodes[f]][:3,:3]) for w in poses])
            influence=(1-ankle["smoothstep"]((baseline_gaps[f]-.012)/.048))*ankle["smoothstep"](times/.14)
            raw=(ankle["PITCH"]-before)*influence
            weights=np.asarray([1,3,6,7,6,3,1],dtype=float)/27
            smoothed=np.convolve(np.pad(raw,(3,3),mode="edge"),weights,mode="valid")
            desired=before+smoothed
            desired[0]=before[0]
            world_angles[f]=ankle["limit_pitch_rate"](desired,before)
        gap=[]; rotation={}
        for f in shoe:
            rotation[f]=np.asarray([ankle["rotate_pitch"](p) for p in world_angles[f]])
        for i,(root,state) in enumerate(zip(roots,poses)):
            distances=[]
            for f, points in shoe.items():
                pose=state[nodes[f]].copy()
                pose[:3,:3]=rotation[f][i]
                distances.append(float(ankle["gaps"](points,pose,root,intercept).min()))
            gap.append(min(distances))
        gap=np.asarray(gap)
        floor,roof=-gap,.0048-gap
        # Blend in from the real incoming pose, where some original vertices were already below the slope.
        blend_in=ankle["smoothstep"](times/.10)
        floor*=blend_in
        roof=np.maximum(floor,roof*blend_in)
        floor[0]=roof[0]=0
        offset=height["bounded_smoothing"](floor,roof,192.)
        original_pose_first=poses[0]
        world_after=[]
        for i,state in enumerate(poses):
            pose={node:v.copy() for node,v in state.items()}
            for node, value in pose.items():
                cursor=node
                while cursor!=nodes["Hips"] and cursor in kept.parents:
                    cursor=kept.parents[cursor]
                if cursor==nodes["Hips"]:
                    value[1,3]+=offset[i]/ankle["SCALE"]
            for f in shoe:
                pose[nodes[f]][:3,:3]=rotation[f][i]
            world_after.append(pose)
        assert max(np.max(abs(original_pose_first[i]-world_after[0][i])) for i in original_pose_first)<2.e-6
        def create_pose_array(joint):
            parent=kept.parents.get(joint)
            return np.asarray([np.linalg.inv(p[parent])@p[joint] if parent is not None else p[joint] for p in world_after])
        timeline=packing["append_accessor"](doc,binary,times[:,None])
        animation={"name":name,"channels":[],"samplers":[]}
        for node in kept.doc["skins"][0]["joints"]:
            source=kept.nodes[node]
            local=create_pose_array(node)
            for field, values, default in (("translation",local[:,:3,3],[0,0,0]),
                                           ("rotation",np.array([packing["quaternion"](m) for m in local[:,:3,:3]]),[0,0,0,1])):
                if np.max(abs(values-source.get(field,default)))<1.e-8:
                    continue
                animation["channels"].append({"sampler":len(animation["samplers"]),"target":{"node":node,"path":field}})
                animation["samplers"].append({"input":timeline,
                    "output":packing["append_accessor"](doc,binary,values),"interpolation":"LINEAR"})
        doc["animations"].append(animation)
        reports[case]={"clip":name,"original_clip":spec41["clip"],"first_frame":begin,"stop_entry":cut,
                        "last_frame":begin+count-1,"duration":float(times[-1]),"frame_count":count,
                        "pre_roll_seconds":float(times[cut-begin]),
                        "added_hip_min_max_dora":[float(offset.min()),float(offset.max())],
                        "max_added_hip_speed":float(np.max(abs(np.diff(offset)/np.diff(times)))),
                        "peak_foot_pitch_step_degrees":{f:float(np.rad2deg(np.max(abs(np.diff(p))))) for f,p in world_angles.items()}}
        clips[case]=(times.astype(float), roots, old_entry, world_after)
    candidate=output/"character.glb"
    candidate.write_bytes(packing["glb_bytes"](doc,binary))
    checked=fit["Model"](candidate)
    assert checked.data[:len(kept.data)]==kept.data and checked.doc["animations"][:-2]==kept.doc["animations"]
    total=0
    with (output/"SUPPORT_POINTS.csv").open("w",encoding="ascii",newline="\n") as stream:
        for case,spec in reports.items():
            times,roots,old_entry,desired_poses=clips[case]
            new=checked.curves(spec["clip"])
            for t,wanted in zip(times,desired_poses):
                pose=checked.world(new,t)
                assert max(np.max(abs(wanted[i]-pose[i])) for i in wanted)<3.e-6
            sub=np.r_[np.concatenate([np.linspace(a,b,4,endpoint=False) for a,b in zip(times,times[1:])]),times[-1]]
            spec["substeps"]=len(sub)
            offset_index=spec["stop_entry"]-spec["first_frame"]
            spec["overlap_start_substep"]=1+4*offset_index
            for n,t in enumerate(sub,1):
                root=np.asarray([np.interp(t,times,axis) for axis in roots.T])
                pose=checked.world(new,t)
                j=min((n-1)//4,len(times)-1)
                if j>=offset_index:
                    previous=kept.world(old_entry,float(t-times[offset_index]))
                else:
                    blend=(t-times[j])/(times[j+1]-times[j])
                    start = manifest[f"{case}:{spec['first_frame']+j}:FootR"]["phase"]
                    if j+1==offset_index:
                        stop_clip=manifest[f"{case}:{spec['stop_entry']}:FootR"]["clip"]
                        end=walk_phase[stop_clip]["walk_handoff_phase"]
                    else:
                        end=manifest[f"{case}:{spec['first_frame']+j+1}:FootR"]["phase"]
                    previous=base.world(walks,(start+((end-start)%1.)*blend)%1.)
                for side in "LR":
                    f="Foot"+side
                    for tag,p,trans in ((f,shoe[f],pose),("Sole"+side,outsole[f],pose),("OldSole"+side,outsole[f],previous)):
                        for k,(x,y,z) in enumerate(ankle["coords"](p,trans[nodes[f]],root)):
                            total+=1
                            stream.write(f"{total},{case},{n},{tag},{k},{x:.9f},{y:.9f},{z:.9f}\n")
    result={"asset_sha256":sha256(candidate.read_bytes()).hexdigest(),
            "base_sha256":sha256(kept_path.read_bytes()).hexdigest(),"cases":reports,"rays":total}
    (output/"SUPPORT_PROFILE.json").write_text(json.dumps(result,indent=2)+"\n",encoding="utf-8")
    print(json.dumps(result,indent=2))


if __name__=="__main__":
    main(*map(Path,sys.argv[1:]))



