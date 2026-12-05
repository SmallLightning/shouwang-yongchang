"""Check Dora image pairs at the exact logged Walk phases."""
import hashlib
import json
from pathlib import Path
import re
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont


CASES=("IDLE","START","EARLY","MID","LATE","SECOND_LOOP")
ROLES=("3D-SOL-001","3D-SOL-002","3D-SOL-003","3D-ENM-001")


def occurrences(text, pattern):
    return re.findall(r"\[GROUND\] "+pattern,text)


def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def altered(a,b):
    return np.any(a!=b,axis=2)


def draw_comparison(frames, output):
    family="C:/Windows/Fonts/msyh.ttc"
    title=ImageFont.truetype(family,28)
    text=ImageFont.truetype(family,19)
    paper="#f7f4ec"
    ink="#282923"
    canvas=Image.new("RGB",(1210,690),paper)
    draw=ImageDraw.Draw(canvas)
    draw.text((27,16),"首轮四个角色 · 同相位步行接地实拍",fill=ink,font=title)
    for x,name in zip((153,453,754,1052),("弓箭手","长枪兵","刀盾兵","基础敌兵")):
        draw.text((x,67),name,font=text,fill=ink,anchor="mt")
    y=103
    for state,time in (("EARLY","0.300 秒"),("LATE","0.817 秒")):
        for version,label in (("ORIGINAL","原动作"),("GROUNDED","接地候选")):
            draw.text((29,y),time+" · "+label,font=text,fill=ink)
            full=frames[f"{state}_{version}_FLOOR"]
            canvas.paste(full.crop((0,292,1152,408)),(29,y+27))
            y+=145
    canvas.save(output)


def main(folder):
    log=(folder/"DORA_WALK_GROUNDING.txt").read_text(encoding="utf-8")
    assert "[GROUND] DONE 26" in log
    version,=occurrences(log,r"BOOT (\S+)")
    wrap_before,wrap_after=map(float,occurrences(log,r"WRAP (\S+) (\S+)")[0])
    assert wrap_before<1<=wrap_after
    frame_images={}
    entries={}
    for item,clock,w,h in occurrences(log,r"FRAME (\S+) (\S+) (\d+)x(\d+)"):
        file=folder/"frames"/(item+".png")
        with Image.open(file) as image:
            frame_images[item]=image.convert("RGB")
        assert frame_images[item].size==(int(w),int(h))==(1152,648)
        entries[item]={"clock":float(clock),"sha256":digest(file)}
    assert len(entries)==26
    original_phases={}
    for state,role,kind,t in occurrences(log,r"PHASE (\S+) (\S+) (\S+) (\S+)"):
        original_phases.setdefault(state,{}).setdefault(role,{})[kind]=float(t)
    data={name:np.asarray(image,dtype=np.int16) for name,image in frame_images.items()}
    empty,ground_only=data["EMPTY_CLEAR"],data["EMPTY_FLOOR"]
    ground_area=altered(empty,ground_only)
    summary={}
    for case in CASES:
        pair=original_phases[case]
        assert set(pair)==set(ROLES)
        assert all(record["original"]==record["grounded"] for record in pair.values())
        measures={}
        for variant in ("ORIGINAL","GROUNDED"):
            clear=data[f"{case}_{variant}_CLEAR"]
            floor=data[f"{case}_{variant}_FLOOR"]
            hidden=altered(clear,empty) & altered(clear,ground_only) & ~altered(floor,ground_only) & ground_area
            measures[variant]={"character_pixels_replaced_by_floor":int(hidden.sum())}
        image_delta={state:int(altered(data[f"{case}_ORIGINAL_{state}"],
                                       data[f"{case}_GROUNDED_{state}"]).sum()) for state in ("CLEAR","FLOOR")}
        if case=="IDLE":
            assert not any(image_delta.values())
        else:
            assert all(image_delta.values())
            assert measures["GROUNDED"]["character_pixels_replaced_by_floor"]==0
        if case in ("EARLY","LATE"):
            assert measures["ORIGINAL"]["character_pixels_replaced_by_floor"]>0
        summary[case]={"phases":pair,"floor_occlusion":measures,"pixel_differences":image_delta}
    draw_comparison(frame_images,folder/"WALK_GROUNDING_DORA.png")
    rows={"engine":version,"elapsed_wrap_observed":[wrap_before,wrap_after],
          "poses":summary,"frames":entries}
    (folder/"DORA_WALK_GROUNDING.json").write_text(json.dumps(rows,indent=2)+"\n",encoding="utf-8")
    print(json.dumps({k:v["floor_occlusion"] for k,v in summary.items()}))


if __name__=="__main__":
    main(Path(sys.argv[1]))
