"""Quantify the screen-space change from three candidate props in the Dora renders."""
import hashlib
import json
from pathlib import Path
import re
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

VIEWS={"LOW3":"低位斜俯 3", "HIGH8":"高位斜俯 8", "FAR15":"指挥远景 15 · 前斜",
       "FAR15_REAR":"指挥远景 15 · 相反侧", "MAX45":"高空总览 45"}
ROLES=("3D-SOL-001","3D-SOL-002","3D-SOL-003","3D-ENM-001")
STATES=("EMPTY","BARE","GEAR","BOW","SPEAR","SHIELD","BARE_AGAIN")
THRESHOLD=16


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def window(mask):
    rows,cols=np.nonzero(mask)
    if not len(rows):
        return None
    return [int(cols.min()),int(rows.min()),int(cols.max())+1,int(rows.max())+1]


def extents(mask):
    bounds=window(mask)
    if bounds is None:
        return None
    return [bounds[2]-bounds[0],bounds[3]-bounds[1]]


def separated_columns(mask):
    xs=np.flatnonzero(mask.any(axis=0))
    spans=np.split(xs, np.flatnonzero(np.diff(xs)>5)+1)
    assert len(spans)==4, [x.tolist() for x in spans]
    splits=[0,*[(int(l[-1])+int(r[0]))//2 for l,r in zip(spans,spans[1:])],mask.shape[1]]
    return list(zip(splits[:-1],splits[1:]))


def sheet(frames, outfile):
    font_path="C:/Windows/Fonts/msyh.ttc"
    title=ImageFont.truetype(font_path,26)
    text=ImageFont.truetype(font_path,19)
    ink="#232722"
    paper="#f8f5ee"
    width=1200
    row_heights=[164,122,101,101,83]
    board=Image.new("RGB",(width,111+sum(row_heights)),paper)
    pen=ImageDraw.Draw(board)
    pen.text((22,14),"同一战役机位 · 四个 B 包角色的主件辨识",fill=ink,font=title)
    pen.text((315,65),"空手",fill=ink,font=text,anchor="mt")
    pen.text((885,65),"弓、长枪、盾上手",fill=ink,font=text,anchor="mt")
    y=99
    for (view,label),row_height in zip(VIEWS.items(),row_heights):
        bare,gear=(frames[view+"_"+state] for state in ("BARE","GEAR"))
        blank=frames[view+"_EMPTY"]
        difference_mask=np.max(np.abs(np.asarray(gear,dtype=np.int16)-np.asarray(blank,dtype=np.int16)),axis=2)>=THRESHOLD
        left,top,right,bottom=window(difference_mask)
        # Preserve native pixels at the most distant cameras. The low row may shrink to fit.
        crop=(max(0,left-20),max(0,top-9),min(1080,right+20),min(720,bottom+9))
        pen.text((24,y),label,fill=ink,font=text)
        for index,frame in enumerate((bare,gear)):
            tile=frame.crop(crop)
            tile.thumbnail((548,row_height-27),Image.Resampling.LANCZOS)
            board.paste(tile,(315+570*index-tile.width//2,y+25))
        y+=row_height
    board.save(outfile)


def main(folder):
    log=(folder/"DORA_EQUIPPED_READABILITY.txt").read_text(encoding="utf-8")
    assert "[EQUIPVIEW] DONE 35" in log
    version,=re.findall(r"\[EQUIPVIEW\] BOOT (\S+)",log)
    camera={}
    for name,height,pitch,yaw,fov,step,order,error in re.findall(
            r"\[EQUIPVIEW\] PHASE (\S+) (\S+) (\S+) (\S+) (\S+) (\S+) ([\d,]+) (\S+)",log):
        camera[name]=[list(map(float,(height,pitch,yaw,fov,step))),
                      [ROLES[int(i)-1] for i in order.split(",")],float(error)]
    frozen={role:float(t) for role,t in re.findall(r"\[EQUIPVIEW\] IDLE (\S+) (\S+)",log)}
    assert frozen.keys()==set(ROLES) and max(frozen.values())-min(frozen.values())<.002
    frames={}
    stamps={}
    for name,clock,w,h in re.findall(r"\[EQUIPVIEW\] FRAME (\S+) (\S+) (\d+)x(\d+)",log):
        path=folder/"frames"/(name+".png")
        with Image.open(path) as source:
            assert source.size==(int(w),int(h))==(1080,720)
            frames[name]=source.convert("RGB")
        stamps[name]={"sha256":digest(path),"capture_clock":float(clock)}
    assert len(camera)==len(frames)==35
    measurements={}
    for view in VIEWS:
        names=[view+"_"+state for state in STATES]
        raw=[np.asarray(frames[name],dtype=np.int16) for name in names]
        empty,bare,equipped,*_,again=raw
        assert np.array_equal(bare,again),view
        assert all(camera[name]==camera[names[0]] for name in names)
        params,order,error=camera[names[0]]
        bare_mask=np.max(np.abs(bare-empty),axis=2)>=THRESHOLD
        actors={}
        gear_role={"3D-SOL-001":"BOW","3D-SOL-002":"SPEAR","3D-SOL-003":"SHIELD"}
        entire_change=np.max(np.abs(equipped-bare),axis=2)>=THRESHOLD
        separated_changes=[]
        sectors=dict(zip(order,separated_columns(bare_mask)))
        for role,(left,right) in sectors.items():
            body=np.zeros_like(bare_mask)
            body[:,left:right]=bare_mask[:,left:right]
            gear=gear_role.get(role)
            change=np.zeros_like(bare_mask)
            additional=np.zeros_like(bare_mask)
            if gear:
                isolated=raw[STATES.index(gear)]
                change=np.max(np.abs(isolated-bare),axis=2)>=THRESHOLD
                additional=(np.max(np.abs(isolated-empty),axis=2)>=THRESHOLD) & ~bare_mask
                separated_changes.append(change)
            actors[role]={"bare_w_h_px":extents(body),"equipped_w_h_px":extents(body|additional),
                          "changed_px_ge_16":int(change.sum()),
                          "additional_silhouette_px_ge_16":int(additional.sum()),
                          "changed_over_other_actor_px":int((change & bare_mask & ~body).sum())}
        enemy_left,enemy_right=sectors["3D-ENM-001"]
        assert not entire_change[:,enemy_left:enemy_right].any(),view
        exclusive=np.sum(separated_changes,axis=0)
        # Every independent addition is visible in the combined state if props do not overlap.
        assert exclusive.max()<=1 and np.array_equal(entire_change,exclusive.astype(bool)),view

        measurements[view]={"params_height_pitch_yaw_fov_step":params,"order":order,
                            "maximum_preview_mount_error":error,"by_role":actors}
    result={"engine":version,"frozen_idle_seconds":frozen,"threshold":THRESHOLD,
            "matching_bare_restore_frames":5,"measurements":measurements,"frames":stamps}
    (folder/"EQUIPPED_READABILITY.json").write_text(json.dumps(result,ensure_ascii=False,indent=2)+"\n",encoding="utf8")
    sheet(frames,folder/"CAMERA_READABILITY.png")
    for view,entry in measurements.items():
        print(view,[(role[3:], x["bare_w_h_px"],x["equipped_w_h_px"],
                     x["changed_px_ge_16"],x["additional_silhouette_px_ge_16"]) for role,x in entry["by_role"].items()])


if __name__=="__main__":
    main(Path(sys.argv[1]))
