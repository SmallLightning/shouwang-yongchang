"""Verify state selection, empty/full comparisons, and restoration using native Dora captures."""
from pathlib import Path
import hashlib
import json
import sys
import numpy as np
from PIL import Image,ImageDraw,ImageFont

def main(stage,log,out):
    poses={}
    states={}
    frames={}
    version=None
    for line in log.read_text(encoding="utf-8-sig").splitlines():
        if "[STATES] " not in line:
            continue
        event,*p=line.split("[STATES] ",1)[1].split()
        if event=="VERSION":
            version=p[0]
        elif event=="MODEL":
            name,num,arrows,bow,bag=p
            states[name]={"material_slots":int(num),"arrows":arrows if arrows!="-" else "",
                          "bow":bow=="true","bag":bag=="true"}
        elif event=="POSE":
            key,act,t,state=p
            poses[key]={"clip":act,"elapsed":float(t),"state":state}
        elif event=="FRAME":
            key,time,size=p
            assert size=="1280x720"
            path=stage/(key+".png")
            frames[key]={"clock":float(time),"sha256":hashlib.sha256(path.read_bytes()).hexdigest()}
    assert version and len(frames)==15 and frames.keys()==poses.keys()
    assert states["full"]["arrows"]=="12345" and states["one"]["arrows"]=="1245"
    assert states["empty"]["bag"] and states["wornempty"]["bag"]
    assert not states["worn"]["bow"] and not states["wornempty"]["bow"]
    pictures={key:Image.open(stage/(key+".png")).convert("RGB") for key in frames}

    def diff(a,b):
        assert (poses[a]["clip"],poses[a]["elapsed"])==(poses[b]["clip"],poses[b]["elapsed"])
        x=np.array(pictures[a],np.int16)
        y=np.array(pictures[b],np.int16)
        delta=np.abs(x-y)
        cy,cx=np.where(np.any(delta>0,axis=-1))
        bounds=[] if not len(cx) else [int(cx.min()),int(cy.min()),int(cx.max()),int(cy.max())]
        return {"pixels":len(cx),"bounds_xyxy":bounds,"peak_rgb_channel":int(delta.max())}

    pairs=(("FULL_REAR","ONE_REAR"),("FULL_REAR","EMPTY_REAR"),("ONE_REAR","EMPTY_REAR"),
           ("FULL_REAR","RESTORE_REAR"),("FULL_HIGH","EMPTY_HIGH"),("FULL_HIGH","RESTORE_HIGH"),
           ("FULL_WALK","ONE_WALK"),("FULL_WALK","EMPTY_WALK"),
           ("CROSS_OLD","WORN_CROSS"),("WORN_CROSS","WORN_EMPTY_CROSS"))
    comparisons={a+" → "+b:diff(a,b) for a,b in pairs}
    assert comparisons["FULL_REAR → RESTORE_REAR"]["pixels"]==0
    assert comparisons["FULL_HIGH → RESTORE_HIGH"]["pixels"]==0
    assert comparisons["FULL_REAR → ONE_REAR"]["pixels"]>0
    assert comparisons["FULL_HIGH → EMPTY_HIGH"]["pixels"]>0
    assert comparisons["WORN_CROSS → WORN_EMPTY_CROSS"]["pixels"]>0
    doc={"engine":version,"states":states,"poses":poses,"frames":frames,"same_pose_pixels":comparisons}
    (out/"DORA_STATE_RESULTS.json").write_text(json.dumps(doc,ensure_ascii=False,indent=2)+"\n",encoding="UTF-8")

    paper="#f5efe5"
    ink="#29251f"
    font=lambda n:ImageFont.truetype("C:/Windows/Fonts/msyh.ttc",n)
    board=Image.new("RGB",(1318,854),paper)
    d=ImageDraw.Draw(board)
    d.text((22,17),"Dora 原机 · 同姿切换满囊、四箭和空囊",font=font(34),fill=ink)
    panels=(("FULL_REAR","五箭满囊 · 后斜"),("ONE_REAR","移除第 3 支 · 同姿"),("EMPTY_REAR","全部移除 · 同姿"),
            ("FULL_HIGH","五箭满囊 · 高俯"),("EMPTY_HIGH","空囊开口 · 同姿"),("WORN_CROSS","屈臂 · 满囊、去弓"))
    for i,(key,title) in enumerate(panels):
        x=14+438*(i%3)
        y=70+389*(i//3)
        d.text((x,y),title,font=font(23),fill=ink)
        crop=pictures[key].crop((491,28,785,680))
        if key in ("FULL_HIGH","EMPTY_HIGH"):
            crop=pictures[key].crop((461,109,809,500))
        if key=="WORN_CROSS":
            crop=pictures[key].crop((483,12,830,681))
        crop.thumbnail((410,342),Image.Resampling.LANCZOS)
        board.paste(crop,(x+(411-crop.width)//2,y+31))
    board.save(out/"DORA_STATES_COMPARE.png")
    print(comparisons)

if __name__=="__main__":
    main(*map(Path,sys.argv[1:]))
