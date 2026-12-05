"""Measure changes inside hand-selected eye/brow regions of matching Dora captures.
Coordinates are normalized to a 500 by 281 preview of the original 1280 by 720 native frame.
Rectangles are selective and cannot stand for other views, crops, or continuous motion.
"""
import json,sys,hashlib
from pathlib import Path
from PIL import Image,ImageDraw
import numpy as np
w,out=map(Path,sys.argv[1:])
boxes={
 "HEAD_FRONT": {"left_iris":[210,154,223,162],"right_iris":[278,154,292,162],
 "left_eye":[198,151,228,163],"right_eye":[272,151,301,163],"left_brow_core":[203,140,224,144],"right_brow_core":[276,140,298,144]},
 "HEAD_3Q":{"left_iris":[681-500,155,692-500,164],"right_iris":[730-500,159,741-500,169],"left_brow_core":[679-500,145,695-500,148],"right_brow_core":[725-500,149,742-500,153]},
 "HEAD_HIGH":{"left_iris":[191,461-300,202,468-300],"right_iris":[243,471-300,253,479-300],"left_brow_core":[189,449-300,201,453-300],"right_brow_core":[237,461-300,251,465-300]},
 "TURN_FRONT":{"left_iris":[759-500,454-300,771-500,463-300],"right_iris":[811-500,451-300,821-500,461-300],"left_brow_core":[749-500,440-300,768-500,445-300],"right_brow_core":[809-500,440-300,821-500,444-300]},
 "DEEP_HEAD":{"left_iris":[187,737-600,197,745-600],"right_iris":[243,739-600,253,748-600],"left_brow_core":[184,725-600,201,729-600],"right_brow_core":[240,727-600,254,731-600]},
}
pieces=[]
data={}
for cam,rs in boxes.items():
 pngs=[w/"frames"/(cam+"_"+tag+".png") for tag in ("OLD","NEW")]
 p,q=[np.asarray(Image.open(f).convert("RGB")) for f in pngs];assert p.shape==q.shape==(720,1280,3)
 diff=np.any(p!=q,axis=2); stats={}
 preview=Image.open(pngs[0]).convert("RGB");mark=ImageDraw.Draw(preview)
 for label,bb in rs.items():
  x1,y1,x2,y2=[round(c*s) for c,s in zip(bb,(1280/500,720/281,1280/500,720/281))]
  stats[label]=dict(old_frame_box_inclusive=[x1,y1,x2,y2],pixel_count=int((1+x2-x1)*(1+y2-y1)),changed_pixels=int(np.count_nonzero(diff[y1:y2+1,x1:x2+1])))
  mark.rectangle([x1,y1,x2,y2],outline=(14,240,255),width=2)
 crop=preview.crop((390,300,900,502)).resize((510,202))
 pieces.append((cam,crop))
 data[cam]=dict(native_old_sha256=hashlib.sha256(pngs[0].read_bytes()).hexdigest(),native_new_sha256=hashlib.sha256(pngs[1].read_bytes()).hexdigest(),boxes=stats)
out.mkdir(exist_ok=True)
im=Image.new('RGB',(660,len(pieces)*202),(255,255,255));dr=ImageDraw.Draw(im)
for i,(n,pic) in enumerate(pieces):
 im.paste(pic,(150,i*202));dr.text((5,i*202+95),n,fill=(0,0,0))
im.save(out/'EYE_ROI_GUIDE.png')
(out/'EYE_ROI.json').write_text(json.dumps(data,indent=2)+'\n')
print({c:{l:s['changed_pixels'] for l,s in v['boxes'].items()} for c,v in data.items()})
