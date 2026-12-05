"""Verify the original panel, scene capture, and command-state trace."""
import hashlib
import json
import math
from pathlib import Path
import re
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

FONT="C:/Windows/Fonts/msyh.ttc"
TAGS=("A_BOW_SELECTED","B_SPEAR_BUTTON","C_SHIELD_SELECTED",
      "D_SHIELD_CENTERED","E_SHIELD_ORDERED","F_SHIELD_MOVING")


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def difference(a,b):
    mask=np.any(np.asarray(a)!=np.asarray(b),axis=2)
    points=np.argwhere(mask)
    if not len(points):
        return {"pixels":0,"bounds":None}
    y0,x0=points.min(axis=0)
    y1,x1=points.max(axis=0)
    return {"pixels":int(len(points)),"bounds":[int(x0),int(y0),int(x1+1),int(y1+1)]}


def parse(log):
    assert "[YCPANEL] DONE 6" in log and "[error]" not in log
    engine,zoom=re.search(r"\[YCPANEL\] BOOT (\S+) GAME_ZOOM (\d+)",log).groups()
    assert int(zoom)==55
    states,files,rays,guards,buttons={},{},[],[],[]
    for line in log.splitlines():
        if "[YCPANEL] " not in line:
            continue
        kind, *row=line.split("[YCPANEL] ",1)[1].split()
        if kind=="STATE":
            tag,squad,orders,phase,clock,eta,x,z=row
            states[tag]={"selected":int(squad),"orders":int(orders),"phase":phase,"clock":float(clock),
                         "shield_eta":float(eta),"shield_xz":[float(x),float(z)]}
        if kind=="FRAME":
            tag,t,w=row
            files[tag]={"capture_time":float(t),"report_size":w}
        if kind=="RAY":
            i,x,y,wx,wz,err=row
            rays.append({"squad":int(i),"pixel":[float(x),float(y)],"world_xz":[float(wx),float(wz)],"ray_error_H":float(err)})
        if kind=="GUARD":
            i,allowed=row
            guards.append((int(i),allowed=="true"))
        if kind=="BUTTON":
            buttons.append(" ".join(row))
    assert list(states)==list(files)==list(TAGS)
    assert [states[tag]["selected"] for tag in TAGS]==[1,2,3,3,3,3]
    assert [states[tag]["orders"] for tag in TAGS]==[2,2,2,2,1,1]
    assert guards==[(1,True),(3,False),(3,True)] and len(rays)==len(guards)
    for ray,guard in zip(rays,guards):
        assert ray["squad"]==guard[0]
        ray["original_guard_allowed"]=guard[1]
    moved=math.dist(states[TAGS[-1]]["shield_xz"],states[TAGS[-2]]["shield_xz"])
    assert 0<moved<=3.92001
    assert abs(states[TAGS[-1]]["shield_eta"]-states[TAGS[-2]]["shield_eta"]+1.6)<.00001
    return engine,int(zoom),states,files,rays,buttons,moved


def route_point(path,distance):
    text=path.read_text(encoding="utf-8")
    entries=re.findall(r'\["points"\]=\{((?:\{[-.0-9eE+,]+\},?)+)\}',text)
    assert len(entries)==16
    points=[tuple(map(float,p.split(","))) for p in re.findall(r"\{([^{}]+)\}",entries[8])]
    for a,b in zip(points,points[1:]):
        length=math.dist(a,b)
        if distance<=length:
            return [(1-distance/length)*x+distance/length*y for x,y in zip(a,b)]
        distance-=length
    raise ValueError("Path shorter than recorded advance")


def board(out,images,rays):
    canvas=Image.new("RGB",(1430,850),"#f6f1e8")
    d=ImageDraw.Draw(canvas)
    font=lambda size: ImageFont.truetype(FONT,size)
    ink="#27241d"
    d.text((29,22),"YC-012A 原调度面板与地图点选",font=font(35),fill=ink)
    d.text((31,76),"指挥初始缩放 55 · 框圈和短注为取证标注",font=font(21),fill="#5a5143")
    horizontal=(24,726)
    left=(30,730)
    main=(TAGS[2],TAGS[3])
    for i,(tag,title) in enumerate(zip(main,("初始取景 · 刀盾队在面板下","平移后 · 在地图上选中刀盾队"))):
        x=horizontal[i]
        d.text((x+3,116),title,font=font(25),fill=ink)
        shot=images[tag].resize((680,383),Image.Resampling.LANCZOS)
        canvas.paste(shot,(x,154))
        mouse=rays[i+1]["pixel"]
        px=x+mouse[0]*680/1280
        py=154+mouse[1]*383/720
        color="#e98645" if i==0 else "#247663"
        d.ellipse((px-10,py-10,px+10,py+10),outline=color,width=3)
        d.line((px+10,py-8,px+43,py-36),fill=color,width=2)
        d.rounded_rectangle((px+39,py-61,px+163,py-32),radius=5,fill="#f6f1e8")
        d.text((px+48,py-59),"队伍中心",font=font(17),fill=ink)
    for x,tag,label in zip(left,(TAGS[1],TAGS[4]),("面板选中枪队","刀盾队命令已登记")):
        d.text((x,563),label,font=font(21),fill=ink)
        im=images[tag].crop((16,113,300,230)).resize((568,234),Image.Resampling.NEAREST)
        canvas.paste(im,(x,600))
    canvas.save(out/"PANEL_MAP_COMPARE.png")


def main(out,fixture):
    engine,zoom,states,frames,rays,buttons,moved=parse((out/"DORA_PANEL.txt").read_text(encoding="utf-8-sig"))
    along=states[TAGS[-1]]["clock"]*2.45
    drawn_along=(states[TAGS[-1]]["clock"]-.1)*2.45
    expected=route_point(fixture/"tasks/YC-012A/march.lua",drawn_along)
    assert math.dist(expected,states[TAGS[-1]]["shield_xz"])<.00001
    manifest=json.loads((out/"PANEL_INPUTS.json").read_bytes())
    for lane in ("game_files","candidate_files"):
        for name,sha in manifest[lane].items():
            assert digest(fixture/"tasks/YC-012A"/name)==sha,name
    full,world={},{}
    for tag in TAGS:
        native=out/"full"/(tag+"_FULL.tga")
        rendered=out/"world"/(tag+".png")
        full[tag]=Image.open(native).convert("RGB")
        world[tag]=Image.open(rendered).convert("RGB")
        assert full[tag].size==world[tag].size==(1280,720)
        frames[tag].update({"screenshot_sha256":digest(native),"world_sha256":digest(rendered)})
    panel={tag:difference(full[tag],world[tag]) for tag in TAGS}
    assert all(v["pixels"]>10000 for v in panel.values())
    stable_world={x:difference(world[TAGS[0]],world[x]) for x in (TAGS[1],TAGS[2])}
    assert not any(v["pixels"] for v in stable_world.values())
    selected_diff=difference(full[TAGS[1]],full[TAGS[2]])
    assert selected_diff["bounds"][2]<=315 and selected_diff["bounds"][3]<=310
    for tag,i in ((TAGS[2],1),(TAGS[3],2)):
        px,py=(round(t) for t in rays[i]["pixel"])
        rays[i]["scene_pixel_rgb"]=world[tag].getpixel((px,py))
        rays[i]["screenshot_pixel_rgb"]=full[tag].getpixel((px,py))
        rays[i]["panel_changes_team_center_pixel"]=world[tag].getpixel((px,py))!=full[tag].getpixel((px,py))
    assert rays[1]["panel_changes_team_center_pixel"] and not rays[2]["panel_changes_team_center_pixel"]
    board(out,full,rays)
    data={"engine":engine,"command_zoom":zoom,"states":states,"frames":frames,"rays":rays,"button_callbacks":buttons,
          "map_without_simulated_click_overlays":stable_world,"full_selection_difference":selected_diff,
          "panel_overlays_vs_scene":panel,"shield_displacement_H":moved,"shield_state_path_progress_H":along,"shield_drawn_path_progress_H":drawn_along}
    (out/"RESULTS.json").write_text(json.dumps(data,ensure_ascii=False,indent=2)+"\n",encoding="UTF-8")
    print(json.dumps({"selected_diff":selected_diff,"panel":panel,"rays":rays,"shield_displacement_H":moved,"shield_state_path_progress_H":along,"shield_drawn_path_progress_H":drawn_along},ensure_ascii=False))


if __name__=="__main__":
    main(*map(Path,sys.argv[1:]))
