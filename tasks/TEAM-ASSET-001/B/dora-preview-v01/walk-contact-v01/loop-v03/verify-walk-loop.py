"""Verify native frames across the walking loop and preserve the source comparison."""
import hashlib
import json
from pathlib import Path
import re
import sys

import numpy as np
from PIL import Image,ImageDraw,ImageFont


SAMPLES=("CENTRAL_CONTROL","BEFORE_TWO","BEFORE_ONE","AT_SEAM","AFTER_ONE","AFTER_TWO","SECOND_CENTRAL")
SEAM=SAMPLES[1:-1]
ROLES=("3D-SOL-001","3D-SOL-002","3D-SOL-003","3D-ENM-001")
VARIANTS=("GROUNDED","LOOP")


def records(log,pattern):
    return re.findall(r"\[WLOOP\] "+pattern,log)


def board(images, phases, output):
    f="C:/Windows/Fonts/msyh.ttc"
    large=ImageFont.truetype(f,26)
    small=ImageFont.truetype(f,19)
    paper="#f8f5ee"
    ink="#222822"
    canvas=Image.new("RGB",(1160,525),paper)
    draw=ImageDraw.Draw(canvas)
    draw.text((24,15),"刀盾兵 · Dora 跨步行循环接缝实拍",fill=ink,font=large)
    for i,view in enumerate(SEAM):
        x=215+i*193
        time=phases[view]["3D-SOL-003"]["loop"]
        draw.text((x,72),f"{time:.3f} 秒",anchor="mt",fill=ink,font=small)
        for row,(kind,label) in enumerate(zip(VARIANTS,("v02","v03"))):
            y=111+193*row
            if i==0:
                draw.text((27,y+67),label,fill=ink,font=small)
            crop=images[f"{view}_{kind}"].crop((622,91,799,266))
            canvas.paste(crop,(x-88,y))
    draw.text((24,507),"画面按同一裁框保留原像素，保留头顶和肩部。",fill=ink,font=small,anchor="ls")
    canvas.save(output)


def main(path):
    log=(path/"DORA_WALK_LOOP.txt").read_text(encoding="utf8")
    assert "[WLOOP] DONE 14" in log
    version,=records(log,r"BOOT (\S+)")
    phases={}
    for sample,role,variant,t in records(log,r"PHASE (\S+) (\S+) (\S+) (\S+)"):
        phases.setdefault(sample,{}).setdefault(role,{})[variant]=float(t)
    assert len(phases)==7 and all(set(x)==set(ROLES) for x in phases.values())
    images={}
    image_records={}
    for name,clock,w,h in records(log,r"FRAME (\S+) (\S+) (\d+)x(\d+)"):
        file=path/"frames"/f"{name}.png"
        with Image.open(file) as image:
            assert image.size==(int(w),int(h))==(1152,648)
            images[name]=image.convert("RGB")
        image_records[name]={"clock":float(clock),"sha256":hashlib.sha256(file.read_bytes()).hexdigest()}
    assert len(images)==14
    metrics={}
    for sample in SAMPLES:
        for loaded in phases[sample].values():
            assert loaded["grounded"]==loaded["loop"]
        a,b=(np.asarray(images[f"{sample}_{k}"],dtype=np.int16) for k in VARIANTS)
        delta=int(np.any(a!=b,axis=2).sum())
        assert (delta==0)==(sample in ("CENTRAL_CONTROL","SECOND_CENTRAL"))
        head={}
        for group,matrix in zip(VARIANTS,(a,b)):
            backdrop=matrix[0,0]
            assert np.all(matrix[0]==backdrop)
            mask=np.max(np.abs(matrix-backdrop),axis=2)>=16
            head[group]={role:int(np.nonzero(mask[:220,i*288:(i+1)*288])[0].min())
                         for i,role in enumerate(ROLES)}
        metrics[sample]={"pixel_differences":delta,"head_top":head}
    time=[phases[x]["3D-SOL-001"]["loop"] for x in SEAM]
    assert time[1]<1<time[2] and np.allclose(np.diff(time),1/60,atol=2e-5,rtol=0)
    span={role:{} for role in ROLES}
    for role in ROLES:
        for name in VARIANTS:
            y=[metrics[state]["head_top"][name][role] for state in SEAM]
            span[role][name]=max(y)-min(y)
    board(images,phases,path/"WALK_LOOP_DORA.png")
    result={"engine":version,"phases":phases,"samples":metrics,"seam_head_vertical_span_px":span,"frames":image_records}
    (path/"DORA_WALK_LOOP.json").write_text(json.dumps(result,indent=2)+"\n",encoding="utf8")
    print(json.dumps(span))


if __name__=="__main__":
    main(Path(sys.argv[1]))
