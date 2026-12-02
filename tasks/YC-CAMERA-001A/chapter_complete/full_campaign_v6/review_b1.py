"""Assemble exactly two QHD plates from the B1 Dora framebuffer captures."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import csv
import hashlib
import numpy as np

root=Path(__file__).resolve().parent
review=root/'review'
native=max((root/'evidence').glob('v6B1-*'),key=lambda p:p.stat().st_mtime)
assert (native/'result.log').read_text().strip()=='true nil',native
font=Path(r'C:\Windows\Fonts\msyh.ttc')
large=ImageFont.truetype(str(font),44)
body=ImageFont.truetype(str(font),28)

plates=[
 ('v6s1-wallrun-gate-intercept-QHD','城防与主角操作',[
  ('wallrun','踏墙而上 · 二段蹬墙'),('gate','闭门受击 · 城门耐久'),
  ('intercept','遭遇敌军 · 行军计时暂停'),('guard','持剑格挡 · 本机 Block 动画')]),
 ('v6s1-rally-flame-and-battalion-icons-QHD','号令火焰与乡勇营编制',[
  ('rally-flame','众志成城 · 原生 Effekseer 火焰'),
  ('battalions','军务 · 主战排与支援连图标')]),
]
def read(key):
    with Image.open(native/(key+'.tga')) as image:
        assert image.size==(2560,1440)
        return image.convert('RGB')
with (review/'b1-frame-sources.csv').open('w',encoding='utf-8-sig',newline='') as out:
    w=csv.writer(out);w.writerow(['plate','frame','source','sha256'])
    for stem,title,frames in plates:
        im=Image.new('RGB',(2560,1440),'#282620')
        draw=ImageDraw.Draw(im)
        draw.text((36,14),title,fill='#f1eee4',font=large)
        draw.text((2075,28),'Dora 原生 QHD',fill='#c89b63',font=body)
        if len(frames)==4:
            for i,(key,label) in enumerate(frames):
                x=40+(i%2)*1274;y=80+(i//2)*675
                im.paste(read(key).resize((1136,639),Image.Resampling.LANCZOS),(x,y))
                draw.text((x,y+639),label,fill='#f1eee4',font=body)
        else:
            crops=[(780,345,1770,1130),(680,160,1760,840)]
            for i,(key,label) in enumerate(frames):
                x=42+i*1260
                raw=read(key)
                im.paste(raw.resize((1176,661),Image.Resampling.LANCZOS),(x,82))
                draw.text((x,748),label,fill='#f1eee4',font=body)
                detail=raw.crop(crops[i])
                detail.thumbnail((1176,568),Image.Resampling.LANCZOS)
                im.paste(detail,(x+(1176-detail.width)//2,812))
        im.save(review/(stem+'.png'))
        for key,_ in frames:
            p=native/(key+'.tga')
            w.writerow([stem,key,p.relative_to(root).as_posix(),hashlib.sha256(p.read_bytes()).hexdigest()])

before=np.asarray(read('rally-before'),dtype=np.int16)
after=np.asarray(read('rally-flame'),dtype=np.int16)
def warm(pic):
    r,g,b=pic.transpose(2,0,1)
    return (r>116)&(r>1.38*g)&(g>1.20*b+5)
delta=warm(after)&~warm(before)
center=int(delta[410:985,850:1710].sum())
edges=sum(int(delta[y:y+180,x:x+235].sum()) for y in (0,1260) for x in (0,2325))
assert center>500 and edges>30,(center,edges)
print(native.name,f'rally new warm pixels: center {center}, corners {edges}')
