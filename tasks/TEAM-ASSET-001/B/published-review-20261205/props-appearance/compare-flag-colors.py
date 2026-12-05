"""Verify same-camera flag color comparisons and make a viewable contact sheet."""
from hashlib import sha256
import json,re,sys
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw,ImageFont

def main(out):
    log=(out/"DORA_FLAG_COLOR.txt").read_text(encoding="utf-8")
    assert "[FLAGS20] DONE views=9 blank=1 Dora=1.10.2.17" in log
    frames=set(re.findall(r"\[FLAGS20\] FRAME (\w+\.png) 1080x720",log))
    assert len(frames)==10
    arrays={}
    for frame in sorted(frames):
        im=Image.open(out/"flag-frames"/frame).convert("RGB")
        assert im.size==(1080,720)
        arrays[frame]=np.asarray(im,dtype=np.int16)
    diff_results={}
    for view in ("FRONT","BACK","OBLIQUE"):
        base=arrays["BASE_"+view+".png"]
        mask=np.any(base!=arrays["EMPTY.png"],axis=2)
        for name in ("INDIGO","OCHRE"):
            fname=name+"_"+view+".png"
            match=arrays[fname]
            even_mask=np.any(match!=arrays["EMPTY.png"],axis=2)
            change=np.max(abs(match-base),axis=2)
            assert (change>=12).sum()>1000
            assert np.array_equal(mask,even_mask)
            diff_results[fname]={"pixels_changed":int((change>0).sum()),"pixels_delta_at_least_12":int((change>=12).sum()),
                                 "unchanged_silhouette":True,
                                 "sha256":sha256((out/"flag-frames"/fname).read_bytes()).hexdigest()}
    canvas=Image.new("RGB",(1050,692),"#f4f2ec")
    d=ImageDraw.Draw(canvas)
    font="C:/Windows/Fonts/msyh.ttc"
    d.text((26,17),"军旗与队旗 · 同机位替换已公开旗面贴图",fill="#2d3028",font=ImageFont.truetype(font,27))
    label=ImageFont.truetype(font,18)
    keys=(("BASE","中性"),("INDIGO","褪靛"),("OCHRE","暗赭"))
    for col,(key,name) in enumerate(keys):
        x=47+332*col
        d.text((x+145,68),name,fill="#2d3028",font=label,anchor="mt")
        for row,view in enumerate(("FRONT","BACK")):
            im=arrays[key+"_"+view+".png"]
            y,xs=np.where(np.any(arrays["BASE_"+view+".png"]!=arrays["EMPTY.png"],axis=2))
            crop=im[y.min():y.max()+1,xs.min():xs.max()+1]
            rendered=Image.fromarray(np.asarray(crop,dtype=np.uint8))
            ratio=min(290/rendered.width,257/rendered.height)
            w,h=round(ratio*rendered.width),round(ratio*rendered.height)
            canvas.paste(rendered.resize((w,h),Image.Resampling.LANCZOS),(x+(290-w)//2,105+row*280))
    canvas.save(out/"FLAG_COLOR_DORA.jpg",quality=94,subsampling=0)
    (out/"FLAG_COLOR_PIXELS.json").write_text(json.dumps(diff_results,indent=2)+"\n",encoding="utf-8")
    for frame,num in diff_results.items():
        print(frame,num["pixels_delta_at_least_12"])


if __name__=="__main__":
    main(Path(sys.argv[1]))
