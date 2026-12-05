import sys,json,re,hashlib
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
out=Path(sys.argv[1]);txt=(out/'DORA_STDOUT.txt').read_text(encoding='utf-8-sig')
rr=re.findall(r'\[ACTION\] FRAME (\w+) (\w+) ([\d.]+) 1080x720',txt);assert len(rr)==24;res={n:{'t':float(t),'clip':('CrossArmsDressedDraft' if n.endswith('_NEW') else 'CrossArms'),'sha256':hashlib.sha256((out/'frames'/(n+'.png')).read_bytes()).hexdigest()} for n,clip,t in rr};assert all(abs(row['t']-res[n[:-4]+'_BASE']['t'])<.00001 for n,row in res.items() if n.endswith('_NEW'))
(out/'EVIDENCE.json').write_text(json.dumps(res,indent=2),encoding='utf8')
bd=Image.new('RGB',(1290,790),'#f1ede4');d=ImageDraw.Draw(bd)
def tx(x,y,s,z):d.text((x,y),s,font=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',z),fill='#213a33')
tx(16,9,'同一角色的两段动作  |  公共交臂测试与独立穿衣试姿',26)
tx(17,55,'上排保留团队原段，下排播放本地候选。相机、灯和角色几何相同；中段另有侧面原帧。',17)
for i,(stage,view,cap) in enumerate([('LIFT','THREEQ','抬手 · 斜侧'),('HOLD','FRONT','停留 · 正面'),('HOLD','THREEQ','停留 · 斜侧'),('HOLD','SIDE','停留 · 侧面')]):
 x=13+318*i;tx(x,96,cap+'  %.3fs'%res[stage+'_'+view+'_BASE']['t'],17)
 for j,m in enumerate(['BASE','NEW']):
  im=Image.open(out/'frames'/(stage+'_'+view+'_'+m+'.png')).convert('RGB').crop((340,65,740,476))
  im.thumbnail((305,303),Image.Resampling.LANCZOS);bd.paste(im,(x+(305-im.width)//2,128+j*316))
bd.save(out/'FOLDED_ARMS_COMPARISON.png')