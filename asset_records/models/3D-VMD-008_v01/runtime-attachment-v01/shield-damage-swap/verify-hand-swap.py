"""Verify the genuine Dora capture and compose a readable equipment-state board."""
import hashlib
import json
from pathlib import Path
import re
import sys

from PIL import Image, ImageChops, ImageDraw, ImageFont

VIEWS = {"FRONT": "前斜视 · 待机", "SIDE": "内侧 · 步行", "REAR": "后斜视 · 步行",
         "OUTER": "盾面侧 · 步行", "HIGH": "高位 · 转向姿态"}
STATES = {"INTACT": "完整盾", "DAMAGED": "破盾", "NONE": "卸下", "RESTORE": "装回完整盾"}


def occurrences(log, pattern):
    return re.findall(r"\[HANDSWAP\] " + pattern, log)


def difference(a, b):
    raw = ImageChops.difference(a, b)
    return sum(any(pixel) for pixel in raw.get_flattened_data()), raw.getbbox()


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def make_board(frames, output):
    font = "C:/Windows/Fonts/msyh.ttc"
    large = ImageFont.truetype(font, 28)
    small = ImageFont.truetype(font, 20)
    paper = "#f7f4ec"
    ink = "#222822"
    canvas = Image.new("RGB", (1180, 1254), paper)
    draw = ImageDraw.Draw(canvas)
    draw.text((26, 15), "刀盾兵同一挂点切换 · Dora 1.10.2.17", font=large, fill=ink)
    for i, description in enumerate(STATES.values()):
        draw.text((380+i*225, 75), description, font=small, fill=ink, anchor="mt")
    for index, (view, label) in enumerate(VIEWS.items()):
        top = 104+229*index
        draw.text((30, top+91), label, font=small, fill=ink)
        members=[frames[f"{view}_{state}"] for state in STATES]
        # Crop every state for this camera with the intact silhouette's same framing.
        intact=members[0]
        flat=Image.new("RGB", intact.size, intact.getpixel((2, 2)))
        b=ImageChops.difference(intact,flat).getbbox()
        assert b is not None and b[2]-b[0]<440 and b[3]-b[1]<610
        center=(b[0]+b[2])//2,(b[1]+b[3])//2
        region=(center[0]-225,center[1]-305,center[0]+225,center[1]+305)
        assert 0<=region[0]<region[2]<=intact.width and 0<=region[1]<region[3]<=intact.height
        for i,img in enumerate(members):
            thumbnail=img.crop(region).resize((159,215),Image.Resampling.LANCZOS)
            canvas.paste(thumbnail,(301+i*225,top))
    canvas.save(output/"HAND_SWAP_DORA.jpg",quality=93,subsampling=0)
    canvas=Image.new("RGB",(1168,470),paper)
    draw=ImageDraw.Draw(canvas)
    draw.text((24,16),"盾面侧 · 同一走步时刻",font=large,fill=ink)
    changes=ImageChops.difference(frames["OUTER_INTACT"],frames["OUTER_NONE"]).getbbox()
    assert changes is not None
    region=(changes[0]-38,changes[1]-42,changes[2]+38,changes[3]+42)
    for index,(state,label) in enumerate(STATES.items()):
        center=146+292*index
        draw.text((center,82),label,font=small,fill=ink,anchor="mt")
        tile=frames[f"OUTER_{state}"].crop(region)
        tile.thumbnail((267,355),Image.Resampling.LANCZOS)
        canvas.paste(tile,(center-tile.width//2,111))
    canvas.save(output/"SHIELD_DETAIL_DORA.jpg",quality=94,subsampling=0)


def verify_rear_control(output):
    log=(output/"DORA_REAR_CONTROL.txt").read_text(encoding="utf-8")
    assert "[HANDSWAP] DONE 4" in log
    variants=("REAR_WITH_ACTOR", "REAR_WITHOUT_ACTOR")
    labels={f"{name}_{state}" for name in variants for state in ("INTACT","DAMAGED")}
    poses=dict(occurrences(log,r"POSE (\S+) (Walk \S+ \S+ \S+ \S+)"))
    boxes=dict(occurrences(log,r"BOX (\S+) ([0-9. \-]+)"))
    points={}
    for label, index, values in occurrences(log,r"CONTROL (\S+) (\d+) ([0-9. \-]+)"):
        points.setdefault(label,{})[index]=values
    assert labels==poses.keys()==boxes.keys()==points.keys()
    assert len(set(poses.values()))==len(set(boxes.values()))==1
    assert all(items==points["REAR_WITH_ACTOR_INTACT"] and len(items)==3 for items in points.values())
    counts={}
    shots={}
    for name in variants:
        sources=[output/"rear-control"/f"{name}_{state}.png" for state in ("INTACT","DAMAGED")]
        decoded=[]
        for path in sources:
            with Image.open(path) as source:
                assert source.size==(1068,720)
                decoded.append(source.convert("RGB"))
            shots[path.name]={"sha256":digest(path)}
        count,rectangle=difference(*decoded)
        counts[name]={"changed_pixels":count,"changed_rectangle":rectangle}
    assert counts["REAR_WITH_ACTOR"]["changed_pixels"]==0
    assert counts["REAR_WITHOUT_ACTOR"]["changed_pixels"]>0
    data={"pose":next(iter(poses.values())),"identical_world_bounds":next(iter(boxes.values())),
          "frames":shots,"comparisons":counts}
    (output/"REAR_CONTROL.json").write_text(json.dumps(data,indent=2)+"\n",encoding="utf-8")



def main(output):
    log=(output/"DORA_HAND_SWAP.txt").read_text(encoding="utf-8")
    assert "[HANDSWAP] DONE 20" in log
    version,=occurrences(log,r"BOOT (\S+)")
    poses={k: [clip, *map(float, (seconds, yaw, x, z))]
           for k,clip,seconds,yaw,x,z in occurrences(log,r"POSE (\S+) (\S+) (\S+) (\S+) (\S+) (\S+)")}
    boxes={k:list(map(float, bounds.split()))
           for k,bounds in occurrences(log,r"BOX (\S+) ([0-9. \-]+)")}
    points={}
    for key,i,x,y,z,err in occurrences(log,r"CONTROL (\S+) (\d+) (\S+) (\S+) (\S+) (\S+)"):
        points.setdefault(key,{})[int(i)]=list(map(float,(x,y,z,err)))
    frames={}
    inputs={}
    for key,clock,w,h in occurrences(log,r"FRAME (\S+) (\S+) (\d+)x(\d+)"):
        image=output/"frames"/(key+".png")
        with Image.open(image) as data:
            assert data.size==(int(w),int(h))==(1068,720)
            frames[key]=data.convert("RGB")
        inputs[key]={"sha256":digest(image),"capture_clock":float(clock),"pose":poses[key]}
    assert len(poses)==len(frames)==20 and len(boxes)==len(points)==15
    assert all(len(items)==3 for items in points.values())
    pairs={}
    for name in VIEWS:
        intact,damaged,none,restored=(f"{name}_{state}" for state in STATES)
        a,b,c,d=(frames[k] for k in (intact,damaged,none,restored))
        assert poses[intact]==poses[damaged]==poses[none]==poses[restored]
        assert boxes[intact]==boxes[damaged]==boxes[restored]
        assert points[intact]==points[damaged]==points[restored]
        assert boxes[intact][1]>0
        swapped,rect=difference(a,b)
        removed,_=difference(a,c)
        restored_count,_=difference(a,d)
        assert removed>swapped and restored_count==0, (name, swapped, removed, restored_count)
        pairs[name]={"damaged_change_pixels":swapped,"change_box":rect,"unequipped_change_pixels":removed,
                     "restored_change_pixels":restored_count}
    assert pairs["OUTER"]["damaged_change_pixels"] > 100
    max_error=max(obs[-1] for controls in points.values() for obs in controls.values())
    record={"engine":version,"pose_count":len(VIEWS),"frame_count":len(frames),"point_count":45,
            "max_control_error":max_error,"maximum_switch_control_drift":0,
            "maximum_switch_box_delta":0,"asset_frames":inputs,"world_boxes":boxes,
            "control_points":points,"pixel_pairs":pairs}
    (output/"RUNTIME.json").write_text(json.dumps(record,indent=2)+"\n",encoding="utf-8")
    make_board(frames,output)
    verify_rear_control(output)
    print(json.dumps({"maximum_error":max_error,"pixel_pairs":pairs}))


if __name__=="__main__":
    main(Path(sys.argv[1]))
