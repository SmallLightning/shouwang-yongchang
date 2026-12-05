"""Verify shoe-block attachment using common face area (BB²) or positive solid volume."""
from pathlib import Path
import numpy as np, itertools,sys,json
exec(Path(__file__).with_name('audit-lower.py').read_text(encoding='utf-8-sig').partition('# Positive controls')[0])
def face(i,ax,sg):
 A=a[i];h=rad[i];o=c[i];u,v=[j for j in range(3) if j!=ax];cc=o+A[:,ax]*h[ax]*sg
 return np.array([cc+p*h[u]*A[:,u]+q*h[v]*A[:,v] for p,q in [(-1,-1),(1,-1),(1,1),(-1,1)]]),A[:,ax]*sg,A[:,u],A[:,v]
def area(poly):
 if len(poly)<3:return 0
 return .5*sum(x[0]*y[1]-x[1]*y[0] for x,y in zip(poly,poly[1:]+poly[:1]))
def cross2(a,b):return a[0]*b[1]-a[1]*b[0]
def overlap_area(a,b):
 measured=list(a);cl=list(b)
 if area(cl)<0:cl.reverse()
 for s,e in zip(cl,cl[1:]+cl[:1]):
  prev=measured;measured=[];edge=e-s
  for u,v in zip(prev,prev[1:]+prev[:1]):
   f,g=cross2(edge,u-s),cross2(edge,v-s)
   if f>=-1e-10:measured.append(u)
   if (f>1e-10 and g<-1e-10) or (g>1e-10 and f<-1e-10):measured.append(u+(v-u)*(f/(f-g)))
 return abs(area(measured))
out={}
for side in ('L','R'):
 ids=[i for i,n in enumerate(names) if n.startswith('Foot'+side+'/')];anchor=next(i for i in ids if names[i].endswith('thick rough sole '+side));connections={}
 for i,j in itertools.combinations(ids,2):
  gap=float(sat(c[j]-c[i],a[i],a[j],rad[i],rad[j]));ar=0.
  if gap>1e-5:continue
  for ax,sg,bx,bs in itertools.product(range(3),(-1,1),range(3),(-1,1)):
   f,n,u,v=face(i,ax,sg);h,m,_,_=face(j,bx,bs)
   if n@m>-1+1e-7 or abs((h[0]-f[0])@n)>2e-7:continue
   uv=np.stack((u,v),axis=1)
   ar=max(ar,overlap_area(f@uv,h@uv)*256)
  if gap<-1e-5 or ar>1e-6:
   connections[' | '.join((names[i],names[j]))]={'type':'positive volume' if gap<-1e-5 else 'opposing face area','overlap_depth_BB':max(0.,-gap*16),'opposing_coplanar_face_area_BB2':ar}
  else:
   connections[' | '.join((names[i],names[j]))]={'type':'point/edge or numeric contact only','gap_BB':gap*16}
 adjacent={names[k]:set() for k in ids}
 for k,p in connections.items():
  if p['type'].startswith('point'):continue
  n,m=k.split(' | ');adjacent[n].add(m);adjacent[m].add(n)
 ins={names[anchor]};todo=[names[anchor]]
 while todo:
  u=todo.pop()
  for v in adjacent[u]-ins:ins.add(v);todo.append(v)
 out[side]={'anchor':names[anchor],'pieces':sorted(adjacent),'verified_connections':connections,'not_reachable_from_sole':sorted(set(adjacent)-ins)}
data={'native':args.native.name,'packed_sha256':hashlib.sha256(args.packed.read_bytes()).hexdigest(),'units':'BB and BB^2. Cuboids validated from packed vertices. Rigid single-joint assignments preserve each foot network for every clip. Point/edge-only contacts do not join the graph.','feet':out}
args.output.write_text(json.dumps(data,indent=1)+'\n',encoding='utf-8')
print({s:(len(k['pieces']),k['not_reachable_from_sole']) for s,k in out.items()})

