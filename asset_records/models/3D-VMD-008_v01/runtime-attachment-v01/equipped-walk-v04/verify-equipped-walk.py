"""Verify native mount captures and replay their exact authoring phases."""
import hashlib
import json
from pathlib import Path
import re
import runpy
import sys

from PIL import Image,ImageChops,ImageDraw,ImageFont

WAIST=("WAIST_OLD","WAIST_ADJUSTED","WAIST_OFF","WAIST_BACK")
RENDERS=("FRONT","SIDE","HIGH",*WAIST)
ROLES=("3D-SOL-001","3D-SOL-002","3D-SOL-003")


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def changed(a,b):
    return sum(any(rgb) for rgb in ImageChops.difference(a,b).get_flattened_data())


def board(frames,path):
    f="C:/Windows/Fonts/msyh.ttc"
    title=ImageFont.truetype(f,27)
    sub=ImageFont.truetype(f,19)
    ink="#252423"
    canvas=Image.new("RGB",(1174,739),"#f7f4ec")
    draw=ImageDraw.Draw(canvas)
    draw.text((25,15),"v04 直行试装 · 三个兵种和刀鞘同姿替换",fill=ink,font=title)
    top=frames["FRONT"].crop((311,210,868,526))
    top.thumbnail((695,281),Image.Resampling.LANCZOS)
    canvas.paste(top,((1174-top.width)//2,58))
    for idx,(key,label) in enumerate(zip(WAIST,("原挂位","调整后","卸下刀鞘","装回调整版"))):
        x=148+292*idx
        draw.text((x,372),label,fill=ink,font=sub,anchor="mt")
        tile=frames[key].crop((445,300,712,666))
        tile.thumbnail((265,320),Image.Resampling.LANCZOS)
        canvas.paste(tile,(x-tile.width//2,403))
    canvas.save(path)


def main(repo,folder,baseline,adjusted):
    original_metrics=json.loads((folder/"BASELINE_CROSSINGS.json").read_bytes())
    revised_metrics=json.loads((folder/"FINAL_CROSSINGS.json").read_bytes())
    assert original_metrics["samples"]==revised_metrics["samples"]==481
    log=(folder/"DORA_EQUIPPED_WALK.txt").read_text(encoding="utf-8")
    version,=re.findall(r"\[EQUIPWALK\] BOOT (\S+)",log)
    assert "[EQUIPWALK] DONE 7" in log
    poses={}
    for shot,role,t,x,z in re.findall(r"\[EQUIPWALK\] POSE (\S+) (\S+) (\S+) (\S+) (\S+)",log):
        poses.setdefault(shot,{})[role]=[float(t),float(x),float(z)]
    assert set(poses)==set(RENDERS)
    assert all(poses[key]==poses[WAIST[0]] for key in WAIST)
    frames={}
    entries={}
    for shot,t,w,h in re.findall(r"\[EQUIPWALK\] FRAME (\S+) (\S+) (\d+)x(\d+)",log):
        path=folder/"frames"/(shot+".png")
        with Image.open(path) as img:
            assert img.size==(int(w),int(h))==(1152,720)
            frames[shot]=img.convert("RGB")
        entries[shot]={"clock":float(t),"sha256":sha(path),"posed_actors":poses[shot]}
    assert set(frames)==set(RENDERS)
    points=re.findall(r"\[EQUIPWALK\] POS (\S+) (\S+) (\S+) (\d+) (\S+) (\S+) (\S+) (\S+)",log)
    peak=max(float(obs[-1]) for obs in points)
    assert peak<.0004
    pixel_record={key:changed(frames[a],frames[b]) for key,(a,b) in
                  {"old_to_adjusted":("WAIST_OLD","WAIST_ADJUSTED"),"adjusted_to_off":("WAIST_ADJUSTED","WAIST_OFF"),
                   "adjusted_to_back":("WAIST_ADJUSTED","WAIST_BACK")}.items()}
    assert pixel_record["old_to_adjusted"]>0 and pixel_record["adjusted_to_off"]>0
    assert pixel_record["adjusted_to_back"]==0
    check=runpy.run_path(str(folder/"check-equipped-crossings.py"))
    core=runpy.run_path(str(repo/"asset_records/models/3D-ENM-004_v01/appearance-v14-review/fit-coat-motion.py"))
    helper=check["load"](repo/"asset_records/models/3D-VMD-008_v01/runtime-attachment-v01/equipment-follow/build-equipment-follow.py")
    geometric={}
    for kind,fixture in (("original",baseline),("adjusted",adjusted)):
        info=json.loads((fixture/"INPUTS.json").read_bytes())["cases"]["3D-SOL-001"]["props"]
        src=fixture/"3D-SOL-001"
        props={n:(*check["prop_geometry"](helper.fixture,core["accessor"],src/(n+".glb")),cfg)
                for n,cfg in info.items()}
        actor=core["Model"](src/"actor.glb")
        t=poses["WAIST_OLD"]["3D-SOL-001"][0]%1
        data=check["inspect"](actor,props,core["quaternion_matrix"],helper.rotation_yxz,[t])
        geometric[kind]={p:v["crossings_by_bone_and_group"] for p,v in data["body"].items()}
        geometric[kind]["between_props"]=data["prop_prop_crossing_phases"]
    assert geometric["original"]["scabbard"] and not geometric["adjusted"]["scabbard"]
    assert not geometric["adjusted"]["between_props"]
    output={"engine":version,"frames":entries,"native_points_measured":len(points),
            "max_native_control_error":peak,"same_pose_pixel_differences":pixel_record,
            "exact_actor_phase_pair_crossings":geometric}
    (folder/"DORA_EQUIPPED_WALK.json").write_text(json.dumps(output,indent=2)+"\n",encoding="utf8")
    board(frames,folder/"EQUIPPED_WALK_DORA.png")
    print(json.dumps({"points":len(points),"max_error":peak,"pixels":pixel_record,"geometric":geometric}))


if __name__=="__main__":
    main(*map(Path,sys.argv[1:]))
