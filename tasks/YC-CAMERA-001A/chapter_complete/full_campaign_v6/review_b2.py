"""Publish the two requested QHD plates from native Dora framebuffers."""
import csv
import hashlib
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent
BASE = ROOT/'evidence/portable-b2/evidence'
NATIVE = max(BASE.glob('v6B2-*'),key=lambda p:p.stat().st_mtime)
assert (NATIVE/'result.log').read_text().strip()=='true nil'
review=ROOT/'review'
font=Path(r'C:\Windows\Fonts\msyh.ttc')
big=ImageFont.truetype(str(font),44)
caption=ImageFont.truetype(str(font),28)
plates=[
 ('v6s2-arch-bridge-and-dock-QHD','江南石拱桥与栈道泊位',[
  ('civil-under-arch','民船经过主桥 · 保守净空 0.870H'),
  ('raider-under-arch','敌船过洞演练 · 保守净空 0.720H'),
  ('secure-berth','老船家候在木栈道 · 岸桩与船艏相连'),
  ('dock-road','从旧石板路望向码头 · 清除路上旧桩和散缆')]),
 ('v6s2-ancestral-and-sacrifice-QHD','王沛、王德追记与宗祠',[
  ('remember-date','嘉靖三十七年 · 王沛掩护撤离'),
  ('remember-together','王德接应 · 两人先后殉国'),
  ('oath-at-ancestral','王叔杲、王叔果在宗祠立誓'),
  ('ancestral-spaced','第三章宗祠 · 两位讲话者相距 1.718H')]),
]
with (review/'b2-frame-sources.csv').open('w',encoding='utf-8-sig',newline='') as f:
    w=csv.writer(f);w.writerow(['plate','frame','source','sha256'])
    for name,title,frames in plates:
        plate=Image.new('RGB',(2560,1440),'#292822')
        draw=ImageDraw.Draw(plate)
        draw.text((40,15),title,font=big,fill='#f1eee4')
        draw.text((2120,29),'Dora 原生 QHD',font=caption,fill='#c89b63')
        for i,(frame,text) in enumerate(frames):
            path=NATIVE/(frame+'.tga')
            x=28+1280*(i%2)
            y=77+677*(i//2)
            with Image.open(path) as img:
                assert img.size==(2560,1440)
                plate.paste(img.convert('RGB').resize((1136,639),Image.Resampling.LANCZOS),(x+48,y))
            draw.text((x+49,y+639),text,font=caption,fill='#f1eee4')
            w.writerow([name,frame,path.relative_to(ROOT),hashlib.sha256(path.read_bytes()).hexdigest()])
        plate.save(review/(name+'.png'))
print(NATIVE.name, 'two QHD plates')
