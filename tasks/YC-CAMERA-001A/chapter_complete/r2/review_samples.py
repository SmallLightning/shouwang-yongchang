from pathlib import Path
from PIL import Image,ImageDraw
import csv,sys
r=Path(__file__).resolve().parent
p=sorted((r/'evidence').glob('filmFinal-*'),key=lambda p:p.stat().st_mtime)[-1]
frames=list(csv.DictReader((p/'frames.csv').open()))
keys=[('03','Death',.45),('03','Death',1.48),('03','Death',2.8),('04','Death',3),
      ('07','ComaBreath',1.5),('08','ComaBreath',2.),('09','ComaBreath',.5),('09','Wake',.3),
      ('09','Wake',1.35),('09','Wake',2.4),('09','Wake',3.45),('09','Wake',4.9)]
out=Image.new('RGB',(1024,3*167),'#f4f1eb');d=ImageDraw.Draw(out)
for idx,(shot,clip,t) in enumerate(keys):
 choices=[x for x in frames if x['shot']==shot and x['clip']==clip]
 if not choices:continue
 f=min(choices,key=lambda x:abs(float(x['clip_s'])-t))
 with Image.open(p/('f%05d.tga'%int(f['frame']))) as im:
  im.thumbnail((256,144));x=(idx%4)*256;y=(idx//4)*167;out.paste(im,(x,y))
  d.text((x+2,y+144),f"{shot} | {clip} {f['clip_s']}",fill='#32291d')
(r/'review').mkdir(exist_ok=True);out.save(r/'review/R2-performance-beats.jpg',quality=92)
