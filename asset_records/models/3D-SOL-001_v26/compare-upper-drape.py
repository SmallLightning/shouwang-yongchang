from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import json,sys

p=Path(sys.argv[1])
clock=json.loads((p/'FOLLOW_CAPTURES.json').read_bytes())['same_pose']
font=lambda n:ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',n)
board=Image.new('RGB',(1050,1215),'#ece8df')
d=ImageDraw.Draw(board)
d.text((24,14),'深屈膝时前摆上段回贴',font=font(28),fill='#262926')
d.text((25,63),'同机位、同动作时点的 Dora 原帧局部',font=font(16),fill='#575c54')
for x,l in ((185,'v25 · 弯折下缘'),(610,'v26 · 上段回贴')):
 d.text((x,100),l,font=font(20),fill='#262926')
pairs=[('DEEP_L','左斜侧',(440,280,840,454)),('DEEP_R','右斜侧',(435,276,835,450)),('DEEP_FRONT','正面',(440,285,840,459)),('DEEP_RETURN','回位右侧',(439,280,839,454)),('DEEP_HELD','带弓斜俯',(436,344,856,521)),('DEEP_HELD_FRONT','带弓正面',(440,285,840,459))]
for i,(name,label,box) in enumerate(pairs):
 y=137+i*178
 d.text((24,y+27),label,font=font(19),fill='#262926')
 d.text((25,y+58),f"{clock[name]['pose']['t']:.3f} s",font=font(15),fill='#575c54')
 for x,side in ((185,'OLD'),(610,'NEW')):
  with Image.open(p/'frames'/f'{name}_{side}.png') as image:
   k=image.width/1280
   q=image.crop(tuple(round(v*k) for v in box))
   q.thumbnail((414,172),Image.Resampling.LANCZOS)
   board.paste(q,(x,y))
board.save(p/'DRAPE_COMPARISON.png',optimize=True)
