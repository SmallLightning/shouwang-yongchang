"""Shape the side edges of six EXISTING garment solids around the unchanged R1 arm sweep.
Outputs an editable plan of rectangular cloth, not an altered hand or a hidden pose.
Distances are expressed in the original Blockbench model unit."""
import sys,json,math,itertools,hashlib
from pathlib import Path
import numpy as np
repo,v3,out=map(Path,sys.argv[1:4]);assert out.resolve().drive.upper()=='D:';out.mkdir(exist_ok=True,parents=True)
audit=v3/'checks/action-clearance/audit-lower.py';s=audit.read_text(encoding='utf-8-sig')
sys.argv=['audit',str(repo),str(v3/'native/character.glb'),str(v3/'assembly/character.glb'),str(out/'UNUSED.json')]
env={};exec(s[:s.index('# Positive controls')],env)
globals().update({k:env[k] for k in ['names','bones','packed','sk','joint','c','a','rad','sat']})
doc=json.loads((v3/'assembly/model.bbmodel').read_bytes());els={e['name']:e for e in doc['elements']}
curve=packed.curves('CrossArms');ts=np.linspace(0,1,481)
m=np.array([[gg[q] for q in sk['joints']] for t in ts for gg in [packed.world(curve,t)]])[:,joint]
C=np.einsum('fpij,pj->fpi',m[:,:,:3,:3],c)+m[:,:,:3,3];A=m[:,:,:3,:3]@a
arm=[i for i,b in enumerate(bones) if b.startswith(('Hand','UpperArm','Forearm'))];Ac=A[:,arm];Cc=C[:,arm];r=rad[arm];ext=np.einsum('ftij,tj->fti',abs(Ac),r)
targets=['front short coat panel L','front short coat panel R','dark wide thigh L','dark wide thigh R','main waist belt','belt face pipe']
def minclear(i,lo,hi,mid):
 cc=C[:,i]+A[:,i]@((lo+hi-2*mid)/32);rr=(hi-lo)/32;ex=abs(A[:,i])@rr;d=Cc-cc[:,None];mask=(abs(d)<=ext+ex[:,None]+.020/16).all(axis=2);fi,bi=np.where(mask)
 if len(fi)==0:return 100
 return float(sat(d[fi,bi],A[fi,i],Ac[fi,bi],rr,r[bi]).min()*16)
def bucket(e):
 l=np.array(e['from'],float);h=np.array(e['to'],float);m=(l+h)/2
 if 'thigh' in e['name']:Y=[l[1],11.4,12.55,h[1]];Z=[l[2],-.6,.55,h[2]]
 elif 'coat panel' in e['name']:Y=[l[1],13.12,13.83,14.48,h[1]];Z=[l[2],-1.94,h[2]]
 else:Y=[l[1],h[1]];Z=[l[2],-1.42,-.46,.55,1.48,h[2]]
 sides=([-1] if h[0]<0 else [1] if l[0]>0 else [-1,1])
 return l,h,m,Y,Z,sides
plans={};allcells={}
for name in targets:
 l,h,mid,Y,Z,sides=bucket(els[name]);i=next(i for i,n in enumerate(names) if n.endswith('/'+name));assert np.allclose(rad[i],(h-l)/32,atol=1e-6)
 cells={}
 for sign,y,z in itertools.product(sides,range(len(Y)-1),range(len(Z)-1)):
  x1=l[0] if len(sides)==1 or sign<0 else mid[0];x2=h[0] if len(sides)==1 or sign>0 else mid[0]
  lo=np.array([x1,Y[y],Z[z]]);hi=np.array([x2,Y[y+1],Z[z+1]])
  for k in range(23):
   sh=k*.10;L=lo.copy();H=hi.copy()
   if sign<0:L[0]+=sh
   else:H[0]-=sh
   if H[0]-L[0]<.12:raise ValueError((name,sign,y,z))
   g=minclear(i,L,H,mid)
   if g>=.018:break
  else:raise ValueError((name,sign,y,z,'no fit'))
  cells[sign,y,z]=k
 allcells[name]=cells
# mirror left and right tailoring so the same sleeve passage works from either side
for name in targets:
 cells=allcells[name];mirror=(name[:-1]+('R' if name[-1]=='L' else 'L')) if name[-2:] in [' L',' R'] else name
 for (sig,iy,iz),k in list(cells.items()):
  k=max(k,allcells[mirror][-sig,iy,iz]);cells[sig,iy,iz]=k;allcells[mirror][-sig,iy,iz]=k
for name in targets:
 l,h,mid,Y,Z,sides=bucket(els[name]);cells=allcells[name];pieces=[]
 for sig in sides:
  used=set()
  for iy,iz in itertools.product(range(len(Y)-1),range(len(Z)-1)):
   if (iy,iz) in used:continue
   k=cells[sig,iy,iz];z2=iz+1
   while z2<len(Z)-1 and cells[sig,iy,z2]==k and (iy,z2) not in used:z2+=1
   y2=iy+1
   while y2<len(Y)-1 and all(cells[sig,y2,z]==k and (y2,z) not in used for z in range(iz,z2)):y2+=1
   used.update(itertools.product(range(iy,y2),range(iz,z2)))
   x1=l[0] if len(sides)==1 or sig<0 else mid[0];x2=h[0] if len(sides)==1 or sig>0 else mid[0]
   if sig<0:x1+=k*.1
   else:x2-=k*.1
   pieces.append(dict(lo=np.round([x1,Y[iy],Z[iz]],6).tolist(),hi=np.round([x2,Y[y2],Z[z2]],6).tolist(),cut_bb=round(k*.1,2)))
 # belt: merge both halves across center when they share y-z interval, eliminating needless split down the face
 if len(sides)==2:
  for p in pieces[:]:
   if p not in pieces or abs(p['hi'][0]-mid[0])>1e-4:continue
   q=next((q for q in pieces if abs(q['lo'][0]-mid[0])<1e-4 and p['lo'][1:]==q['lo'][1:] and p['hi'][1:]==q['hi'][1:]),None)
   if q:p['hi'][0]=q['hi'][0];pieces.remove(q)
 V=lambda p:np.prod(np.array(p['hi'])-np.array(p['lo']))
 pieces.sort(key=V,reverse=True)
 plans[name]=dict(source_bounds=[l.tolist(),h.tolist()],source_uuid=els[name]['uuid'],parts=pieces,retained_volume_ratio=round(sum(V(q) for q in pieces)/np.prod(h-l),6))
(out/'CUT_PLAN.json').write_text(json.dumps(plans,indent=1),encoding='utf8')
print([(k,len(p['parts']),p['retained_volume_ratio'],max(q['cut_bb'] for q in p['parts'])) for k,p in plans.items()])