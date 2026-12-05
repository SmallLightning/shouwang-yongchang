"""Read native Dora frames and recheck the exact staged harness GLB."""
from collections import Counter
import json
from pathlib import Path
import runpy
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

TASK=Path("asset_records/models/3D-WPN-006_v01/v04-full-quiver-v01")
REFERENCE=Path("asset_records/models/3D-SOL-001_v01/REFERENCE_MAIN_DRAFT_v02.png")
FONT="C:/Windows/Fonts/msyh.ttc"
LABELS=("FRONT_BASE","FRONT_RAW","FRONT_TRIAL","SIDE_TRIAL","REAR_BASE",
        "REAR_TRIAL","HIGH_TRIAL","WALK_FRONT","RAISE_FRONT","CROSS_FRONT",
        "CROSS_SIDE","TURN_REAR")


def draw_board(repo,out,frames):
    paper="#f6f1e7"
    ink="#29251d"
    canvas=Image.new("RGB",(1340,1026),paper)
    d=ImageDraw.Draw(canvas)
    font=lambda n:ImageFont.truetype(FONT,n)
    d.text((25,17),"v04 弓箭手 · 跨胸麻带的设计与实拍",font=font(34),fill=ink)
    d.text((26,67),"候选图与试装均待审批。左肩至右腰为人物自身方向。",font=font(21),fill="#534737")
    ref=Image.open(repo/REFERENCE).convert("RGB")
    panels=(
        ("候选图 · 正面",ref,(148,17,372,516)),
        ("原满囊 · 正面","FRONT_BASE",(452,30,837,700)),
        ("原麻带直接套用","FRONT_RAW",(452,30,837,700)),
        ("分段适配 · 正面","FRONT_TRIAL",(452,30,837,700)),
        ("候选图 · 背面",ref,(1087,16,1318,517)),
        ("分段适配 · 侧面","SIDE_TRIAL",(451,23,838,707)),
        ("分段适配 · 后斜","REAR_TRIAL",(451,23,838,707)),
        ("分段适配 · 屈臂","CROSS_FRONT",(452,30,837,700)),
    )
    for i,(label,source,box) in enumerate(panels):
        x=21+330*(i%4)
        y=110+448*(i//4)
        d.text((x+8,y),label,font=font(24),fill=ink)
        panel=(frames[source] if isinstance(source,str) else source).crop(box)
        panel=panel.resize((round(panel.width*406/panel.height),406),Image.Resampling.LANCZOS)
        canvas.paste(panel,(x+(304-panel.width)//2,y+31))
    canvas.save(out/"REFERENCE_HARNESS_COMPARE.png")


def main(repo,fixture,out):
    check=runpy.run_path(str(repo/TASK/"check-full-quiver.py"))
    trial=check["Trial"](repo,fixture)
    chest=trial.actor.world({},0)[trial.qslot]
    inverse=np.linalg.inv(chest)
    local_quiver=trial.quiver_setup((.065,-.035,.25))
    meshes={}
    for tag in ("raw-harness","refined-harness"):
        v,names=trial.c["prop_geometry"](trial.rig["fixture"],trial.fit["accessor"],fixture/(tag+".glb"))
        meshes[tag]=(v@inverse[:3,:3].T+inverse[:3,3],names)
    assert set(map(len,(meshes["raw-harness"][0],meshes["refined-harness"][0])))=={48,84}

    def evaluate(act,phase,tag,with_bow):
        bound,names=meshes[tag]
        body,bone,bow=trial.get(act,phase)
        strap=bound@bone[:3,:3].T+bone[:3,3]
        quiver=local_quiver@bone[:3,:3].T+bone[:3,3]
        targets=(("body",body,trial.skin[-1]),("quiver",quiver,trial.groups))
        if with_bow:
            targets+=(("bow",bow,trial.bow_groups),)
        return Counter(f"{role}/{names[i]}/{groups[j]}"
                       for role,geom,groups in targets for i,j in trial.cross(strap,geom))

    poses={}
    images={}
    points={}
    version=None
    for line in (out/"DORA_HARNESS.txt").read_text(encoding="utf-8-sig").splitlines():
        if "[QHARNESS] " not in line:
            continue
        event,*row=line.split("[QHARNESS] ",1)[1].split()
        if event=="VERSION":
            version=row[0]
        if event=="POSE":
            tag,clip,t,heading=row
            poses[tag]={"clip":clip,"time":float(t),"heading":int(heading)}
        if event=="FRAME":
            tag,time,size=row
            images[tag]={"capture_time":float(time),"recorded_size":size}
        if event=="POINT":
            tag,item,i,error=row
            points.setdefault(tag,{})[f"{item}.{i}"]=float(error)
    assert tuple(poses)==tuple(images)==tuple(points)==LABELS
    assert version and poses["FRONT_BASE"]==poses["FRONT_RAW"]==poses["FRONT_TRIAL"]
    assert poses["REAR_BASE"]==poses["REAR_TRIAL"]
    peak=max(x for values in points.values() for x in values.values())
    assert peak<.0004
    frames={}
    actual={}
    for tag,pose in poses.items():
        p=out/"frames"/(tag+".png")
        frame=Image.open(p).convert("RGB")
        assert frame.size==(1280,720) and images[tag]["recorded_size"]=="1280x720"
        frames[tag]=frame
        images[tag]["sha256"]=check["sha"](p)
        with_bow="bow.1" in points[tag]
        for name in meshes:
            if f"{name}.1" in points[tag]:
                actual[tag]=evaluate(pose["clip"],pose["time"],name,with_bow)
    diffs={}
    for name,base in (("FRONT_RAW","FRONT_BASE"),("FRONT_TRIAL","FRONT_BASE"),
                      ("FRONT_TRIAL","FRONT_RAW"),("REAR_TRIAL","REAR_BASE")):
        mask=np.any(np.asarray(frames[name])!=np.asarray(frames[base]),axis=-1)
        y,x=np.where(mask)
        assert len(x)
        diffs[f"{base} -> {name}"]={"pixels":len(x),
                                    "bounds_xyxy":list(map(int,(x.min(),y.min(),x.max(),y.max())))}
    draw_board(repo,out,frames)
    data={"engine":version,"native_points":sum(map(len,points.values())),"largest_point_error":peak,
          "poses":poses,"frames":images,"same_pose_pixel_comparisons":diffs,
          "intersections_at_dora_times":actual}
    (out/"DORA_RESULTS.json").write_text(json.dumps(data,indent=2)+"\n",encoding="UTF-8")
    print("Dora",data["engine"],"points",data["native_points"],"error",peak,"actual",actual,flush=True)
    risk_log=out/"DORA_RISK.txt"
    risk={}
    if risk_log.exists():
        for line in risk_log.read_text(encoding="utf-8-sig").splitlines():
            if "[QHARNESS] POSE " not in line:
                continue
            tag,clip,time,heading=line.split("[QHARNESS] POSE ",1)[1].split()
            time=float(time)
            p=out/"frames"/(tag+".png")
            with Image.open(p) as frame:
                assert frame.size==(1280,720)
            hits=evaluate(clip,time,"refined-harness",False)
            assert hits and all(key.startswith("body/hip connection") and key.endswith("/ForearmR")
                                for key in hits)
            risk[tag]={"clip":clip,"time":time,"heading":int(heading),
                       "hash":check["sha"](p),"intersections_at_dora_time":hits}
        assert tuple(risk)==("CROSS_EARLY","CROSS_PEAK")
        (out/"RISK_RESULTS.json").write_text(json.dumps(risk,indent=2)+"\n",encoding="UTF-8")
        print("Right forearm failures in actual Dora poses:",risk,flush=True)
    phases=np.arange(481)/481
    dense={act:check["summarize"](phases,lambda t:evaluate(act,t,"refined-harness",act in ("Idle","Walk")))
           for act in check["CLIPS"]}
    scan={"phase_count":len(phases),"exact_harness_glb":check["sha"](fixture/"refined-harness.glb"),
          "solo":dense}
    (out/"EXACT_GLB_SCAN.json").write_text(json.dumps(scan,indent=2)+"\n",encoding="UTF-8")
    print("Exact GLB",[(act,row["problem_samples"]) for act,row in dense.items()],flush=True)


if __name__=="__main__":
    main(*map(Path,sys.argv[1:]))
