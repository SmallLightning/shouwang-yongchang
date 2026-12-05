"""Add dark hair roots on the existing upper scalp surface without thickening the head."""
from pathlib import Path
from copy import deepcopy
import json,sys,math
src,dst,material,report=map(Path,sys.argv[1:])
d=json.loads(src.read_bytes());by={e['name']:e for e in d['elements']}
base={e['name']:e for e in json.loads(material.read_bytes())['elements']}
scalp=by['scalp inset']
for side,t in scalp['faces'].items():
 t['uv']=base['fringe left run']['faces'][side]['uv'][:]
face=by['face block'];vertices=face['vertices'];fs=face['faces']
origin=face['origin']
def sig(x):return tuple(round(a,8) for a in x)
lookup={sig(v):k for k,v in vertices.items()}
def add(p):
 k=sig(p)
 if k not in lookup:
  name='hair_root_'+str(len(lookup));lookup[k]=name;vertices[name]=list(k)
 return lookup[k]
def split(poly,sgn):
 # Over the left/right temple the boundary descends toward the ear.
 def val(pt):return pt[0][1]+origin[1]-(32.68-sgn*.57*(pt[0][0]+origin[0]))
 def clip(invert):
  out=[]
  for a,b in zip(poly,poly[1:]+poly[:1]):
   da,db=val(a)*invert,val(b)*invert
   if da>=-1e-11:out.append(a)
   if da*db<-1e-18:
    q=da/(da-db)
    u=[[x+q*(y-x) for x,y in zip(ar,br)] for ar,br in zip(a,b)]
    out.append(u)
  return out
 return clip(1),clip(-1)
paint=base['fringe left run']['faces']['north'];uv=paint['uv']
c=[(uv[0]+uv[2])/2,(uv[1]+uv[3])/2]
new={};lineage={};stats={'split':0,'painted_triangles':0,'original_triangles':len(fs)}
for f,rec in fs.items():
 vv=rec['vertices'];assert len(vv)==3
 orig=[(vertices[k],rec['uv'][k]) for k in vv]
 parts=[(orig,False)]
 for side in (-1,1):
  todo=[]
  for poly,col in parts:
   if col:todo.append((poly,True));continue
   inside,outside=split(poly,side)
   for po,colour in [(inside,True),(outside,False)]:
    if len(po)>=3:todo.append((po,colour))
  parts=todo
 if len(parts)==1 and not parts[0][1]:
  new[f]=rec;lineage[f]=f;continue
 stats['split']+=int(len(parts)>1)
 for i,(poly,col) in enumerate(parts):
  for j in range(1,len(poly)-1):
   tr=[poly[0],poly[j],poly[j+1]]
   ids=[add(q[0]) for q in tr]
   if len(set(ids))!=3:continue
   attr={**rec,'vertices':ids,'uv':dict(zip(ids,[q[1] for q in tr]))}
   if col:
    attr['uv']=dict(zip(ids,[[c[0]-.13,c[1]-.13],[c[0]+.13,c[1]-.13],[c[0],c[1]+.13]]));stats['painted_triangles']+=1
   k=f+'_root_'+str(i)+'_'+str(j);new[k]=attr;lineage[k]=f
face['faces']=new
stats['final_triangles']=len(new)
dst.write_text(json.dumps(d,ensure_ascii=False,separators=(',',':'))+'\n',encoding='utf-8')
report.write_text(json.dumps({'threshold_y':'32.68 - 0.57 * abs(x) in Blockbench units, upper temple only','scalp':'six face UVs use the existing hair atlas','face':stats,'triangle_source':lineage},indent=2)+'\n',encoding='utf-8')
