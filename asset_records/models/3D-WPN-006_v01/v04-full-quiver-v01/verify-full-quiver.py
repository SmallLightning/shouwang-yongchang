"""Verify the actual full/empty swap and replay Dora pose samples."""
import hashlib
import json
from pathlib import Path
import re
import runpy
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

FONT="C:/Windows/Fonts/msyh.ttc"
MODEL=Path("asset_records/models/3D-SOL-001_v01")
FRAMES=("IDLE_FULL","IDLE_EMPTY","IDLE_RESTORE","IDLE_SIDE","IDLE_FRONT","IDLE_HIGH_FULL","IDLE_HIGH_EMPTY",
        "WALK_REAR","WALK_SIDE","RAISE_REAR","CROSS_SIDE","TURN_REAR","TURN_75")


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def difference(a,b):
    mask=np.any(np.asarray(a)!=np.asarray(b),axis=2)
    axes=np.argwhere(mask)
    if not len(axes):
        return {"pixels":0,"box":None}
    ymin,xmin=axes.min(axis=0)
    ymax,xmax=axes.max(axis=0)
    return {"pixels":int(len(axes)),"box":[int(xmin),int(ymin),int(xmax+1),int(ymax+1)]}


def parse(log):
    assert "[QFULL] DONE 13" in log and "[error]" not in log
    engine=re.search(r"\[QFULL\] VERSION (\S+)",log).group(1)
    poses,frames,points={},{},{}
    for line in log.splitlines():
        if "[QFULL] " not in line:
            continue
        kind,*row=line.split("[QFULL] ",1)[1].split()
        if kind=="POSE":
            tag,clip,t,heading=row
            poses[tag]={"clip":clip,"phase":float(t),"yaw_degrees":int(heading)}
        if kind=="FRAME":
            tag,t,size=row
            frames[tag]={"time":float(t),"event_size":size}
        if kind=="POINT":
            tag,item,i,error=row
            points.setdefault(tag,{})[item+i]=float(error)
    assert list(poses)==list(frames)==list(points)==list(FRAMES)
    assert set(map(len,(points[x] for x in FRAMES[:9])))=={6}
    assert set(map(len,(points[x] for x in FRAMES[9:])))=={3}
    assert poses["IDLE_FULL"]==poses["IDLE_EMPTY"]==poses["IDLE_RESTORE"]==poses["IDLE_HIGH_EMPTY"]
    assert poses["TURN_REAR"]["phase"]==poses["TURN_75"]["phase"]
    peak=max(x for value in points.values() for x in value.values())
    assert peak<.0004
    return engine,poses,frames,sum(map(len,points.values())),peak


def board(out,repo,frames):
    paper="#f6f1e7"
    ink="#29251d"
    f=lambda n:ImageFont.truetype(FONT,n)
    canvas=Image.new("RGB",(1328,920),paper)
    d=ImageDraw.Draw(canvas)
    d.text((24,20),"3D-WPN-006 · 满载箭囊与 C4 弓实拍",font=f(34),fill=ink)
    d.text((26,68),"同姿换用空囊和满囊；步行、屈臂与转身取样",font=f(21),fill="#534737")
    pairs=[("IDLE_HIGH_FULL","待机 · 五箭满载"),("IDLE_HIGH_EMPTY","同姿 · 空囊袋口"),("WALK_SIDE","v04 步行 · 弓和满囊"),
           ("RAISE_REAR","抬臂 · 满囊"),("CROSS_SIDE","屈臂 · 满囊"),("TURN_75","整体转向 75° · 满囊")]
    for i,(name,label) in enumerate(pairs):
        row,col=divmod(i,3)
        x=22+col*437
        y=112+399*row
        d.text((x,y),label,font=f(22),fill=ink)
        crop=frames[name].crop((291,19,989,720))
        tile=crop.resize((349,351),Image.Resampling.LANCZOS)
        canvas.paste(tile,(x+22,y+32))
    canvas.save(out/"FULL_WEAR_COMPARE.png")

    ref_path=repo/MODEL/"REFERENCE_MAIN_DRAFT_v02.png"
    ref=Image.open(ref_path).convert("RGB")
    design=Image.new("RGB",(962,678),paper)
    d=ImageDraw.Draw(design)
    d.text((25,20),"箭囊佩戴 · 候选图与现有实拍",font=f(33),fill=ink)
    d.text((27,67),"前后裁片归一高度，核对跨胸带、袋口和摆位",font=f(20),fill="#534737")
    items=(("正面 · 参照",ref,(148,17,372,516)),
           ("正面 · Dora",frames["IDLE_FRONT"],(503,46,787,678)),
           ("背面 · 参照",ref,(1087,16,1318,517)),
           ("后斜 · Dora",frames["IDLE_FULL"],(507,28,805,690)))
    for i,(label,image,box) in enumerate(items):
        x=23+i*230
        d.text((x,111),label,font=f(22),fill=ink)
        item=image.crop(box)
        item=item.resize((round(item.width*450/item.height),450),Image.Resampling.LANCZOS)
        design.paste(item,(x+(214-item.width)//2,148))
    design.save(out/"REFERENCE_WEAR_COMPARE.png")


def main(repo,fixture,out):
    engine,poses,info,num_points,peak=parse((out/"DORA_QUIVER.txt").read_text(encoding="utf-8-sig"))
    assert num_points==66
    scan=runpy.run_path(str(out/"check-full-quiver.py"))
    t=scan["Trial"](repo,fixture)
    local=t.quiver_setup((.065,-.035,.25))
    repainted={}
    imgs={}
    for tag,pose in poses.items():
        path=out/"frames"/(tag+".png")
        imgs[tag]=Image.open(path).convert("RGB")
        info[tag]["sha256"]=sha(path)
        info[tag]["image_size"]=list(imgs[tag].size)
        broken=t.solo(pose["clip"],pose["phase"],local,tag in FRAMES[:9])
        repainted[tag]=dict(broken)
        assert not broken
    empty,groups=t.c["prop_geometry"](t.rig["fixture"],t.fit["accessor"],fixture/"empty.glb")
    assert set(groups)=={"quiver_body","linen_harness"}
    for name in np.unique(groups):
        assert np.array_equal(empty[groups==name],t.quiver[t.groups==name])
    swaps={"full_to_empty_rear":difference(imgs["IDLE_FULL"],imgs["IDLE_EMPTY"]),
           "full_to_empty_high":difference(imgs["IDLE_HIGH_FULL"],imgs["IDLE_HIGH_EMPTY"]),
           "restored_rear":difference(imgs["IDLE_FULL"],imgs["IDLE_RESTORE"])}
    assert swaps["full_to_empty_rear"]["pixels"]>0 and swaps["full_to_empty_high"]["pixels"]>0
    assert swaps["restored_rear"]["pixels"]==0
    board(out,repo,imgs)
    data={"engine":engine,"poses":poses,"frames":info,"native_points":num_points,"max_point_error":peak,
          "geometry_at_observed_time":repainted,"empty_same_body_and_harness_triangles":True,
          "wear_groups":sorted(set(t.groups)),"same_pose_swaps":swaps}
    (out/"DORA_RESULTS.json").write_text(json.dumps(data,indent=2)+"\n",encoding="UTF-8")
    print(json.dumps({"points":num_points,"peak":peak,"swaps":swaps,"groups":data["wear_groups"]}))


if __name__=="__main__":
    main(*map(Path,sys.argv[1:]))
