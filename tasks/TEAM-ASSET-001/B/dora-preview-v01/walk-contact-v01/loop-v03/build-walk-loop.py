"""Retiming for a cyclic flat-ground Walk, preserving the rest of each local candidate."""
import argparse
import copy
import hashlib
import importlib.util
import json
from pathlib import Path
from uuid import NAMESPACE_URL,uuid5

import numpy as np

BAND = 1/12
SUBSTEPS = 480
HOLD = 1/SUBSTEPS
VERIFY = 1919


def load(path):
    spec=importlib.util.spec_from_file_location(path.stem,path)
    module=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def edge(t):
    if t<=HOLD:
        return 0.0
    width=BAND-HOLD
    u=(t-HOLD)/width
    return BAND*u*u*(3-2*u)+width*u*u*(u-1)


def phase(t):
    if t<BAND:
        return edge(t)
    if t>1-BAND:
        return 1-edge(1-t)
    return t


def phase_inverse(target):
    if target==0 or target==1 or BAND<=target<=1-BAND:
        return target
    a,b=0.0,1.0
    for _ in range(32):
        mid=(a+b)/2
        if phase(mid)<target:
            a=mid
        else:
            b=mid
    return (a+b)/2


def times_for(original):
    edge_grid=np.linspace(0,BAND,round(BAND*SUBSTEPS)+1)
    sections=np.concatenate((edge_grid,1-edge_grid))
    anchors=[phase_inverse(t) for t in original]
    return np.unique(np.asarray([*sections,*anchors],dtype=np.float32)).astype(float)


def walk(doc):
    clip,=(animation for animation in doc["animations"] if animation["name"]=="Walk")
    return clip


def sampled(analysis, times, values, t, rotation):
    source=phase(t)
    value=analysis.interpolate(times,values,source,rotation)
    if rotation and (t<BAND or t>1-BAND):
        value=value/np.linalg.norm(value)
    return value


def retime_glb(analysis,pack,source,destination):
    old,binary=analysis.glb(source)
    doc=copy.deepcopy(old)
    data=bytearray(binary)
    clip=walk(doc)
    offsets={}
    for ch in clip["channels"]:
        sampler=clip["samplers"][ch["sampler"]]
        path=ch["target"]["path"]
        node=doc["nodes"][ch["target"]["node"]]["name"]
        rotation=path=="rotation"
        assert path in ("translation","rotation") and sampler["interpolation"]=="LINEAR"
        t=analysis.accessor(old,binary,sampler["input"])[:,0]
        v=analysis.accessor(old,binary,sampler["output"])
        assert t[0]==0 and t[-1]==1 and np.allclose(v[0],v[-1],atol=2e-7,rtol=0),(node,path)
        times=times_for(t)
        values=np.asarray([sampled(analysis,t,v,at,rotation) for at in times])
        values[-1]=values[0]
        values[-2]=values[0]
        values[1]=values[0]
        sampler["input"]=pack.append_accessor(doc,data,[(time,) for time in times],"f","SCALAR",5126,with_bounds=True)
        sampler["output"]=pack.append_accessor(doc,data,values,"f","VEC4" if rotation else "VEC3",5126)
        if path=="translation":
            assert node=="Hips" and np.array_equal(v[:,[0,2]],np.broadcast_to(v[0,[0,2]],(len(v),2)))
            assert np.all(values[:,[0,2]]==v[0,[0,2]])
            offsets["old"]=t,v
    pack.write_glb(doc,data,destination)
    return old,binary,offsets


def retime_editor(source,destination,role):
    doc=json.loads(source.read_bytes())
    clip=walk(doc)
    for animator in clip["animators"].values():
        original=animator["keyframes"]
        channel,=set(k["channel"] for k in original)
        assert all(k["interpolation"]=="linear" for k in original)
        t=np.asarray([k["time"] for k in original])
        old_values=np.asarray([[float(k["data_points"][0][axis]) for axis in ("x","y","z")] for k in original])
        assert np.allclose(old_values[0],old_values[-1],atol=2e-7,rtol=0)
        times=times_for(t)
        phased=np.asarray([phase(x) for x in times])
        values=np.column_stack([np.interp(phased,t,old_values[:,i]) for i in range(3)])
        values[[1,-2,-1]]=values[0]
        animator["keyframes"]=[
            {"channel":channel,"uuid":str(uuid5(NAMESPACE_URL,f"yongchang/{role}/Walk-loop-v03/{animator['name']}/{i}")),
             "data_points":[{axis:repr(float(value)) for axis,value in zip(("x","y","z"),row)}],
             "time":float(time),"interpolation":"linear"}
            for i,(time,row) in enumerate(zip(times,values))
        ]
    with destination.open("x",encoding="utf-8") as file:
        json.dump(doc,file,ensure_ascii=False,separators=(",",":"))


def verify_editor_tracks(analysis,doc,data,editor):
    animations=walk(json.loads(editor.read_bytes()))["animators"]
    lookup={item["name"]:item for item in animations.values()}
    highest_error=0.0
    for node,channels in analysis.walk_track(doc,data).items():
        keys=lookup[doc["nodes"][node]["name"]]["keyframes"]
        times=np.asarray([key["time"] for key in keys])
        points=np.asarray([[float(key["data_points"][0][axis]) for axis in ("x","y","z")] for key in keys])
        for kind,(samples,values) in channels.items():
            translated=np.column_stack([np.interp(samples,times,points[:,i]) for i in range(3)])
            if kind=="translation":
                expected=translated/16+doc["nodes"][node]["translation"]
                error=float(np.max(np.abs(expected-values)))
            else:
                assert np.all(translated[:,1:]==0)
                angle=np.deg2rad(translated[:,0])/2
                zero=np.zeros_like(angle)
                expected=np.column_stack((np.sin(angle),zero,zero,np.cos(angle)))
                error=float(np.max(np.minimum(np.max(np.abs(expected-values),axis=1),
                                              np.max(np.abs(expected+values),axis=1))))
            highest_error=max(highest_error,error)
    assert highest_error<2e-7
    return highest_error



def monitor(analysis,path):
    result=analysis.audit(path)
    return [min(result["deepest_sample"][1:]),min(result["max_of_lower_sole_sample"][1:])]


def velocity_jump(analysis,curve,scale,interval):
    t,y=curve
    sample=lambda x: analysis.interpolate(t,y,x,False)[1]
    first=(sample(interval)-sample(0))*scale/interval
    last=(sample(1)-sample(1-interval))*scale/interval
    return [float(last),float(first),float(abs(first-last))]


def main(repo,destination):
    parent=repo/"tasks/TEAM-ASSET-001/B/dora-preview-v01/walk-contact-v01"
    analysis=load(parent/"measure-walk-contact.py")
    pack=load(repo/"asset_records/models/3D-VMD-008_v01/runtime-attachment-v01/sidecar-follow/build-follow-fixture.py")
    source=parent/"grounding-v02/candidates"
    important={}
    destination.mkdir(parents=True,exist_ok=False)
    analysis.RATE=VERIFY
    for role in analysis.ACTORS:
        candidate=destination/role
        candidate.mkdir()
        old_glb=source/role/"grounded.glb"
        old_editor=source/role/"model.bbmodel"
        glb=candidate/"loop.glb"
        editor=candidate/"model.bbmodel"
        old,old_data,curves=retime_glb(analysis,pack,old_glb,glb)
        retime_editor(old_editor,editor,role)
        new,new_data=analysis.glb(glb)
        editor_error=verify_editor_tracks(analysis,new,new_data,editor)
        hips,=(i for i,node in enumerate(new["nodes"]) if node["name"]=="Hips")
        curves["new"]=analysis.walk_track(new,new_data)[hips]["translation"]
        assert new_data[:len(old_data)]==old_data
        assert walk(new)["channels"]==walk(old)["channels"]
        for sampler in walk(new)["samplers"]:
            t=analysis.accessor(new,new_data,sampler["input"])[:,0]
            vals=analysis.accessor(new,new_data,sampler["output"])
            assert t[0]==0 and t[-1]==1 and np.all(np.diff(t)>0)
            assert np.array_equal(vals[[0,1,-2,-1]],np.broadcast_to(vals[0],(4,vals.shape[1])))
        walk(new)["samplers"]=walk(old)["samplers"]
        del new["accessors"][len(old["accessors"]):]
        del new["bufferViews"][len(old["bufferViews"]):]
        new["buffers"][0]["byteLength"]=old["buffers"][0]["byteLength"]
        assert new==old
        before=monitor(analysis,old_glb)
        after=monitor(analysis,glb)
        assert max(map(abs,after))<.00030,(role,after)
        records={name:{"one_frame_at_60":velocity_jump(analysis,curve,analysis.SCALE,1/60),
                       "one_frame_at_120":velocity_jump(analysis,curve,analysis.SCALE,1/120),
                       "one_sided_native":velocity_jump(analysis,curve,analysis.SCALE,min(curve[0][1],1-curve[0][-2]))}
                 for name,curve in curves.items()}
        important[role]={"source_glb_sha256":digest(old_glb),"source_editor_sha256":digest(old_editor),
                        "candidate_glb_sha256":digest(glb),"candidate_editor_sha256":digest(editor),
                        "hips_velocity":records,"sole_heights_before_after":[before,after],
                        "largest_editor_runtime_key_delta":editor_error}
        print(role,before,after,records)
    result={"source":"grounding-v02","rate_hz":VERIFY,"edge_seconds":BAND,"boundary_hold_seconds":HOLD,
            "max_retiming_seconds":max(abs(float(t)-phase(float(t))) for t in np.linspace(0,1,10001)),
            "characters":important}
    (destination/"LOOP_METRICS.json").write_text(json.dumps(result,indent=2)+"\n",encoding="utf8")


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("repo",type=Path)
    parser.add_argument("destination",type=Path)
    arguments=parser.parse_args()
    main(arguments.repo,arguments.destination)
