from pathlib import Path
import csv
from PIL import Image,ImageDraw
root=Path(__file__).resolve().parent
src=next((root/'evidence').glob('routeHD-*'))
def read(f):return list(csv.DictReader((src/f).open()))
frames=read('frames.csv')
events=[e for e in read('perception.csv') if int(e['step'])<=6]
out=Image.new('RGB',(900,((len(events)+2)//3)*191),'#eee8da');d=ImageDraw.Draw(out)
for i,e in enumerate(events):
 t=float(e['wall_s'])+1
 row=min(frames,key=lambda r:abs(float(r['wall_s'])-t))
 with Image.open(src/('f%05d.tga'%int(row['frame']))) as im:
  im.thumbnail((300,168));x=(i%3)*300;y=(i//3)*191;out.paste(im,(x,y));d.text((x+4,y+169),e['event_id'],fill='#24221e')
out.save(root/'review/road-sightlines.jpg',quality=90)
