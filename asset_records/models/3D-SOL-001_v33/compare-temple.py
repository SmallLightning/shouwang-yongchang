"""Record the temple failure using one explicit three-quarter window, plus artifact size."""
import sys,json,struct,hashlib
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import numpy as np
base,root=map(Path,sys.argv[1:])
ref=root/'REJECTED_3Q.png';fin=root/'frames'/'HEAD_3Q_NEW.png';box=(673,184,717,266)
board=Image.new('RGB',(830,395),'#efe9df');draw=ImageDraw.Draw(board)
font=lambda s:ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',s)
def w(pt,t,s):draw.text(pt,t,font=font(s),fill='#29352d')
w((17,14),'同一斜侧机位中的鬓角发根',27)
w((17,60),'几何检查后仍露肤的试件',17);w((427,60),'补上发色后的实机图',17)
out={}
for x,l,p in [(15,'rejected',ref),(425,'final',fin)]:
 im=Image.open(p).convert('RGB')
 r,g,b=np.array(im.crop(box)).astype(int).transpose(2,0,1)
 n=int(((r>150)&(r-g>35)&(g-b>15)).sum())
 out[l]={'skin_hue_pixels':n,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()}
 tile=im.crop((566,125,793,311)).resize((363,298),Image.Resampling.LANCZOS)
 board.paste(tile,(x,89))
 # mark region discretely with four open corner marks
 for xx,yy,dx,dy in [(box[0],box[1],1,1),(box[2],box[1],-1,1),(box[0],box[3],1,-1),(box[2],box[3],-1,-1)]:
  px=x+round((xx-566)*363/227);py=89+round((yy-125)*298/186)
  draw.line([(px+8*dx,py),(px,py),(px,py+8*dy)],fill='#e9c476',width=2)
board.save(root/'TEMPLE_REPAIR.png',optimize=True)
def meshinfo(p):
 raw=p.read_bytes();n=struct.unpack_from('<I',raw,12)[0];d=json.loads(raw[20:20+n])
 return {'bytes':len(raw),'triangle_count':sum(d['accessors'][v['indices']]['count']//3 for m in d['meshes'] for v in m['primitives']),'meshes':len(d['meshes']),'sha256':hashlib.sha256(raw).hexdigest()}
out.update({'region_xyxy':box,'v32_asset':meshinfo(base),'v33_asset':meshinfo(root/'3D-SOL-001_v33_FRINGE_DORA.glb')})
(root/'TEMPLE_REPAIR.json').write_text(json.dumps(out,indent=2)+'\n',encoding='utf-8');print(out)
