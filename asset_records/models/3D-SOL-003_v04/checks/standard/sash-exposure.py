"""Diagnostic surface visibility of the long waist sash. Parallel rays; physically placed rigid cuboids from actual GLB.
Args follow audit-lower.py; default checks 25 phases per clip, all visible facing surfaces, 7x7 interior samples per face."""
import sys,json,hashlib,re
from pathlib import Path
exec(Path(__file__).with_name('audit-lower.py').read_text(encoding='utf-8-sig').partition('# Positive controls')[0])
long=[i for i,nm in enumerate(names) if any(s in nm.lower() for s in ['sash long','sash lower fall','sash folded tip'])];assert long
hems=[i for i,nm in enumerate(names) if any(s in nm.lower() for s in ['linen middle drape','front lower piping','front linen corner'])];assert hems
dirs={'front':np.array([0.,.045,-1.]),'threeq':np.array([.515,.184,-.857])};dirs={k:v/np.linalg.norm(v) for k,v in dirs.items()}
fg=np.array([(x,y) for x in (np.arange(7)+.5)/7*2-1 for y in (np.arange(7)+.5)/7*2-1])
def measure(C,A,ray,i,hem):
 # nearest intersection distance along ray from surface toward camera; even objects enclosing origin block a target.
 rv=np.einsum('bji,j->bi',A,ray);parallel=abs(rv)<1e-10;ratio=np.where(parallel,1.,rv);visible=0.;tot=0.;below=0.;allbelow=0.;occ={};ymin=np.inf;yall=np.inf
 vloc=A[i].T@ray
 for axis,val in enumerate(vloc):
  if abs(val)<1e-7:continue
  j,k=(axis+1)%3,(axis+2)%3
  pt=np.zeros((len(fg),3));pt[:,axis]=np.sign(val)*rad[i,axis];pt[:,j]=fg[:,0]*rad[i,j];pt[:,k]=fg[:,1]*rad[i,k]
  weight=4*rad[i,j]*rad[i,k]*abs(val)/len(pt)
  pt=pt@A[i].T+C[i];rl=np.einsum('bpj,cbp->cbj',A,pt[:,None,:]-C[None,:,:])
  aa=(-rad-rl)/ratio;bb=(rad-rl)/ratio
  l=np.where(parallel,-np.inf,np.minimum(aa,bb)).max(-1);h=np.where(parallel,np.inf,np.maximum(aa,bb)).min(-1)
  blocking=((h>np.maximum(l,0)+.000003)&(~(parallel&(abs(rl)>rad+1e-7)).any(-1)));blocking[:,i]=False
  hit=np.where(blocking,np.maximum(l,0),np.inf);nb=np.argmin(hit,axis=1);dist=np.min(hit,axis=1);ok=np.isinf(dist)
  for n in np.unique(nb[~ok]):occ[names[n]]=occ.get(names[n],0)+weight*np.count_nonzero((nb==n)&(~ok))
  tot+=len(ok)*weight;visible+=int(ok.sum())*weight;allbelow+=int((pt[:,1]<hem).sum())*weight;below+=int((ok&(pt[:,1]<hem)).sum())*weight
  if np.any(ok):ymin=min(ymin,pt[ok,1].min())
  yall=min(yall,pt[:,1].min())
 return [tot,visible,allbelow,below,ymin,yall,occ]
records={};angles={}
for clip in packed.doc['animations']:
 cl=clip['name'];cv=packed.curves(cl);dur=max(packed.acc(s['input'])[-1,0] for s in clip['samplers']);times=np.linspace(0,dur,25);rows=[]
 for t in times:
  w=packed.world(cv,t);m=np.array([w[o[2]] for o in objs]);AC=m[:,:3,:3]@a;cen=np.einsum('bij,bj->bi',m[:,:3,:3],c)+m[:,:3,3]
  hem=np.min(cen[hems,1]-np.einsum('bj,bj->b',abs(AC[hems,1,:]),rad[hems]))
  d={}
  for nm,dr in dirs.items():
   result=[measure(cen,AC,dr,i,hem) for i in long];at,vis,ab,vb=np.sum(np.array([r[:4] for r in result]),axis=0);yd=min(q[4] for q in result);occ={}
   for q in result:
    for k,v in q[6].items():occ[k]=occ.get(k,0)+v
   d[nm]={'visible_fraction':round(vis/at,4),'visible_projected_surface_BB2':round(vis*256,4),'visible_below_hem_BB2':round(vb*256,4),'lowest_visible_sample_below_hem_BB':round(max(0,hem-yd)*16,4),'dominant_occluders':{k:round(v*256,2) for k,v in sorted(occ.items(),key=lambda z:-z[1])[:4]}}
  rows.append({'time':round(float(t),6),**d})
 records[cl]=rows
args.output.write_text(json.dumps({'model':hashlib.sha256(args.packed.read_bytes()).hexdigest(),'targets':[names[i] for i in long],'hem_comparison':[names[i] for i in hems],'directions_native':{k:v.tolist() for k,v in dirs.items()},'method':'49 midpoint rays per viewer-facing cuboid face. Native model front -Z; closer cuboid skin occludes. Sum over long-tail pieces; visible area is a projected diagnostic estimate. Cutoff is lowest point of selected front linen hem, shared plane not silhouette of hem at every column. No gameplay, formal camera, garment simulation or motion continuity claim.','records':records},indent=1)+'\n',encoding='utf8')
