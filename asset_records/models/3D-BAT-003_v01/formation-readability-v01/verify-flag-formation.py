"""Check the captured flag placement pairs and preserve their screen-space evidence."""
import hashlib
import json
from pathlib import Path
import re
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

VIEWS={"HIGH8":"高位斜俯 · 8", "FAR15":"指挥远景 · 15 前斜",
       "FAR15_REAR":"指挥远景 · 15 相反侧", "FAR15_EDGE":"指挥远景 · 15 近侧缘",
       "MAX45":"高空总览 · 45"}
SHAPES=("SQUAD","SQUAD_FLANK","ARMY")
STATES=("EMPTY","BARE","SQUAD","ARMY","SQUAD_ONLY","ARMY_ONLY",
        "SQUAD_FLANK","SQUAD_FLANK_ONLY","BARE_AGAIN")
THRESHOLD=16


def matches(log, template):
    return re.findall(r"\[FLAGVIEW\] " + template,log)


def pixels(a,b):
    return np.max(np.abs(a-b),axis=2)>=THRESHOLD


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def make_board(images, output):
    font_path="C:/Windows/Fonts/msyh.ttc"
    title=ImageFont.truetype(font_path,27)
    label=ImageFont.truetype(font_path,20)
    paper="#f8f5ee"
    ink="#242721"
    width=1416
    heights=(174,146,146,146,93)
    centers=(176,530,884,1238)
    canvas=Image.new("RGB",(width,112+sum(heights)),paper)
    draw=ImageDraw.Draw(canvas)
    draw.text((23,13),"四支队伍 · 同机位比较军旗、队旗和摆放位置",font=title,fill=ink)
    for x,name in zip(centers,("无旗","队旗 · 队尾","队旗 · 队侧","军旗 · 队尾")):
        draw.text((x,60),name,font=label,fill=ink,anchor="mt")
    y=98
    for (view,heading),height in zip(VIEWS.items(),heights):
        draw.text((22,y),heading,font=label,fill=ink)
        base=np.asarray(images[f"{view}_EMPTY"],dtype=np.int16)
        choices=("BARE","SQUAD","SQUAD_FLANK","ARMY")
        masks=[pixels(np.asarray(images[f"{view}_{state}"],dtype=np.int16),base) for state in choices]
        rows,cols=np.nonzero(np.logical_or.reduce(masks))
        crop=(int(cols.min())-9,int(rows.min())-7,int(cols.max())+10,int(rows.max())+8)
        for x,state in zip(centers,choices):
            tile=images[f"{view}_{state}"].crop(crop)
            tile.thumbnail((328,height-30),Image.Resampling.LANCZOS)
            canvas.paste(tile,(x-tile.width//2,y+27))
        y+=height
    canvas.save(output)


def main(folder):
    log=(folder/"DORA_FLAG_FORMATION.txt").read_text(encoding="utf-8")
    assert "[FLAGVIEW] DONE 45" in log
    version,=matches(log,r"BOOT (\S+)")
    clip_t,=matches(log,r"IDLE (\S+)")
    members=matches(log,r"MEMBER (\S+) (\S+) (\S+)")
    assert len(members)==16
    parameters={key:list(map(float,(h,p,y,fov)))
                for key,h,p,y,fov in matches(log,r"PHASE (\S+) (\S+) (\S+) (\S+) (\S+)")}
    flags={shape:{} for shape in SHAPES}
    for shape,role,x,z,height in matches(log,r"FLAG (\S+) (\S+) (\S+) (\S+) (\S+)"):
        flags[shape][role]=[float(x),float(z),float(height)]
    assert set(flags["ARMY"])==set(flags["SQUAD"])==set(flags["SQUAD_FLANK"])
    for role,(x,z,h) in flags["SQUAD"].items():
        assert flags["ARMY"][role][:2]==[x,z] and flags["ARMY"][role][2]>h
        flank_x,flank_z,flank_h=flags["SQUAD_FLANK"][role]
        assert abs(flank_x-x-.88)<1e-5 and abs(flank_z-z-.59)<1e-5 and h==flank_h
    frames={}
    stamps={}
    for name,t,width,height in matches(log,r"FRAME (\S+) (\S+) (\d+)x(\d+)"):
        source=folder/"frames"/(name+".png")
        with Image.open(source) as img:
            assert img.size==(int(width),int(height))==(1080,720)
            frames[name]=img.convert("RGB")
        stamps[name]={"sha256":sha(source),"clock":float(t)}
    assert len(frames)==len(parameters)==45
    assert parameters["FAR15_REAR_BARE"][2]-parameters["FAR15_BARE"][2]==180
    metrics={}
    for view in VIEWS:
        images={s:np.asarray(frames[f"{view}_{s}"],dtype=np.int16) for s in STATES}
        blank,bare=images["EMPTY"],images["BARE"]
        assert np.array_equal(bare,images["BARE_AGAIN"]),view
        camera=parameters[f"{view}_BARE"]
        assert all(parameters[f"{view}_{state}"]==camera for state in STATES)
        case={}
        for shape in SHAPES:
            solo,mixed=images[f"{shape}_ONLY"],images[shape]
            footprint=pixels(solo,blank)
            changed=pixels(mixed,bare)
            assert not (changed & ~footprint).any(),(view,shape)
            possible=int(footprint.sum())
            visible=int(changed.sum())
            case[shape]={"projected":possible,"visible_rgb_change":visible,
                         "retained_pct":round(100*visible/possible,2),
                         "matches_flag_only_rgb":int((footprint & np.all(mixed==solo,axis=2)).sum()),
                         "outside_bare_figure_silhouette":int((changed & ~pixels(bare,blank)).sum())}
        metrics[view]={"camera_height_pitch_yaw_fov":camera,"flags":case}
    output={"engine":version,"threshold":THRESHOLD,"pose_idle_seconds":float(clip_t),
            "actors":members,"flag_locations_x_z_height":flags,"frames":stamps,"views":metrics}
    (folder/"FLAG_FORMATION.json").write_text(json.dumps(output,indent=2)+"\n",encoding="utf8")
    make_board(frames,folder/"FLAG_FORMATION_DORA.png")
    for view,record in metrics.items():
        print(view,[(shape,values["visible_rgb_change"],values["projected"],values["retained_pct"])
                    for shape,values in record["flags"].items()])


if __name__=="__main__":
    main(Path(sys.argv[1]))
