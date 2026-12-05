from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
import sys,re,hashlib,json
w=Path(sys.argv[1]);rows=[];lookup={}
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
for n,act,t in re.findall(r'\[ACTION\] FRAME (\w+) (\w+) ([\d.]+) 1080x720',(w/'DORA_STDOUT.txt').read_text(encoding='utf-8-sig')):
 p=w/'frames'/(n+'.png');assert Image.open(p).size==(1080,720)
 rows.append(dict(frame=n,action=act,t=float(t),sha256=sha(p)));lookup[n]=float(t)
assert len(rows)==len(lookup)==24
for n,t in lookup.items():
 if n.endswith('_NEW'):assert t==lookup[n[:-4]+'_BASE']
(w/'ACTION_EVIDENCE.json').write_text(json.dumps(rows,indent=2),encoding='utf8')
board=Image.new('RGB',(1280,878),'#f5f0e6');draw=ImageDraw.Draw(board);ft='C:/Windows/Fonts/msyh.ttc'
def wr(x,y,s,sz):draw.text((x,y),s,font=ImageFont.truetype(ft,sz),fill='#29281f')
wr(18,8,'3D-SOL-003  |  交臂开始时的掌与前摆 · v02 / v03',24)
wr(18,49,'上下依次为旧版 v02 / 新候选 v03。裁切来自 Dora 截帧。全部 24 张原帧另存。',17)
for j,(key,label) in enumerate([('EARLY_B_THREEQ','交臂 · 斜侧'),('EARLY_B_SIDE','同一时刻 · 侧面'),('EARLY_C_THREEQ','稍后 · 斜侧'),('EARLY_D_FRONT','稍后 · 正面')]):
 x=12+j*317;wr(x,83,label+'  %.3fs'%lookup[key+'_BASE'],16)
 for i,n in enumerate(['BASE','NEW']):
  src=Image.open(w/'frames'/(key+'_'+n+'.png')).convert('RGB').crop((415,230,660,475));src=src.resize((310,310),Image.Resampling.NEAREST);board.paste(src,(x,112+373*i));wr(x+6,115+373*i,n,13)
board.save(w/'ACTION_COMPARISON.png')