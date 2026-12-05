from pathlib import Path
import sys,json,numpy as np
from PIL import Image,ImageDraw,ImageFont
stage,out=map(Path,sys.argv[1:])
def measure(image):
    a=np.asarray(image.convert("RGB"),np.int16)
    r,g,b=np.moveaxis(a,-1,0)
    def row(mask):
        y,x=np.where(mask)
        return {"pixels":int(len(x)),"center":[float(x.mean()),float(y.mean())] if len(x) else None}
    return {"Chest":row((r>220)&(g<120)&(b>190)),
            "HandL":row((r<120)&(g>202)&(b>222))}
names=("Idle","Walk","CrossArms")
variants=("NONE","ATTACHED","EXPECTED")
data={}
source={}
for n in names:
    items={}
    for key in variants:
        img=Image.open(stage/(n+"_"+key+".png"))
        source[n,key]=img
        items[key]=measure(img)
    offsets={}
    for bone in ("Chest","HandL"):
        a,b=(items[x][bone]["center"] for x in ("ATTACHED","EXPECTED"))
        offsets[bone]=float(np.linalg.norm(np.array(a)-b)) if a is not None and b is not None else None
    assert all(not items["NONE"][bone]["pixels"] for bone in ("Chest","HandL"))
    assert all(items["EXPECTED"][bone]["pixels"]>0 for bone in ("Chest","HandL"))
    assert offsets["Chest"]>200 and items["ATTACHED"]["HandL"]["pixels"]==0
    data[n]={"raw":items,"center_gap_pixels":offsets}
(out/"DORA_ATTACHMENT_RESULTS.json").write_text(json.dumps(data,indent=2)+"\n",encoding="UTF-8")
board=Image.new("RGB",(1120,951),"#f5efe5")
d=ImageDraw.Draw(board)
font=ImageFont.truetype("C:/Windows/Fonts/msyh.ttc",25)
d.text((20,11),"Dora 挂点探针 · 紫色 Chest，青色 HandL",font=font,fill="#272019")
for i,n in enumerate(names):
    for j,key in enumerate(variants):
        x=5+j*370
        y=51+i*298
        label={"NONE":"基线","ATTACHED":"引擎挂接","EXPECTED":"离线位置对照"}[key]
        d.text((x+30,y),n+" · "+label,font=font,fill="#272019")
        im=source[n,key].crop((460,200,827,638))
        im.thumbnail((325,252))
        board.paste(im,(x+(360-im.width)//2,y+35))
board.save(out/"DORA_ATTACHMENT_COMPARE.png")
print(data)
