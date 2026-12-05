"""Detect intersecting same-direction, parallel cube faces on each trouser leg."""
import json,sys,math,itertools
import numpy as np
from pathlib import Path
from PIL import Image
src,out=map(Path,sys.argv[1:3]);side=sys.argv[3];assert side in ['L','R'];d=json.loads(src.read_bytes());eds={e['name']:e for e in d['elements']}
def polyclip(sub,clip):
 def cross(a,b):return a[0]*b[1]-a[1]*b[0]
 for a,b in zip(clip,np.roll(clip,-1,axis=0)):
  if not len(sub):break
  new=[]
  for n,m in zip(sub,np.roll(sub,-1,axis=0)):
   h=cross(b-a,n-a);k=cross(b-a,m-a)
   if h>=-1e-9:new.append(n)
   if h*k<0:new.append(n+(m-n)*h/(h-k))
  sub=new
 return np.asarray(sub)
def area(p):return sum(a[0]*b[1]-a[1]*b[0] for a,b in zip(p,np.roll(p,-1,axis=0)))/2 if len(p)>=3 else 0
def faces(e):
 x,y,z=np.deg2rad(e.get('rotation',[0,0,0]));cx,cy,cz=np.cos((x,y,z));sx,sy,sz=np.sin((x,y,z))
 R=np.array([[cz*cy,cz*sy*sx-sz*cx,cz*sy*cx+sz*sx],[sz*cy,sz*sy*sx+cz*cx,sz*sy*cx-cz*sx],[-sy,cy*sx,cy*cx]])
 corners=np.array(list(itertools.product(*zip(e['from'],e['to']))));v=(corners-e['origin'])@R.T+e['origin']
 for j in range(3):
  for sign in (-1,1):
   coord=e['from' if sign<0 else 'to'][j];m=v[corners[:,j]==coord];n=R[:,j]*sign
   yield m,n
rows=[]
for x,y in itertools.combinations([e for n,e in eds.items() if n.endswith(' '+side) and any(t in n for t in ('trouser','hem cuff','wide thigh','shin','knee wrap','ankle band'))],2):
 for i,(f,n) in enumerate(faces(x)):
  for j,(g,h) in enumerate(faces(y)):
   if n@h<.99999999:continue
   dist=abs((g[0]-f[0])@n)
   if dist>.031:continue
   a=np.delete(f,np.argmax(abs(n)),axis=1);b=np.delete(g,np.argmax(abs(n)),axis=1)
   def order(p):return p[np.argsort(np.arctan2((p-p.mean(0))[:,1],(p-p.mean(0))[:,0]))]
   aa=area(polyclip(order(a),order(b)))
   if aa>1e-5:rows.append([x['name'],y['name'],i,j,round(dist,8),round(aa,5)])
out.write_text(json.dumps(rows,indent=2)+'\n')
print(rows)
