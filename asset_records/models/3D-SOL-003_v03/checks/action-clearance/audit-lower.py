"""Audit actual oriented garment solids across every animation, resolved from packed glTF.
Run: python audit-lower.py REPO NATIVE PACKED output.json [--clip NAME ...] [--samples N]
The R1 packer preserves native mesh order. Verify per-primitive positions, joint ownership,
indices and that twelve actual surface triangles exactly cover the six box faces before SAT.
"""
import json,sys,hashlib,runpy, argparse,itertools,time
from pathlib import Path
import numpy as np
from collections import Counter
ap=argparse.ArgumentParser();ap.add_argument('repo',type=Path);ap.add_argument('native',type=Path);ap.add_argument('packed',type=Path);ap.add_argument('output',type=Path);ap.add_argument('--clip',action='append');ap.add_argument('--samples',type=int,default=481);args=ap.parse_args()
r=args.repo;h=runpy.run_path(str(r/'asset_records/models/3D-ENM-004_v01/appearance-v14-review/fit-coat-motion.py'));M=h['Model'];quat=h['quaternion_matrix'];acc=h['accessor'];read=h['glb']
def bare(p):
 m=object.__new__(M);m.doc,m.data=read(p);m.nodes=m.doc['nodes'];m.ids={n['name']:i for i,n in enumerate(m.nodes)};m.parents={c:i for i,n in enumerate(m.nodes) for c in n.get('children',[])};return m
nat=bare(args.native);packed=bare(args.packed)
sk=packed.doc['skins'][0];bind=packed.acc(sk['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1)
p,=packed.doc['meshes'][0]['primitives'];attr=p['attributes'];P=packed.acc(attr['POSITION']);J=packed.acc(attr['JOINTS_0']).astype(int);W=packed.acc(attr['WEIGHTS_0']);ix=packed.acc(p['indices']).astype(int).ravel();assert np.all(W[:,0]==1) and np.all(W[:,1:]==0)
def world(i):
 n=nat.nodes[i];m=np.eye(4);m[:3,:3]=quat(np.array(n.get('rotation',[0,0,0,1])))*n.get('scale',[1,1,1]);m[:3,3]=n.get('translation',[0,0,0]);return (world(nat.parents[i]) @ m if i in nat.parents else m)
objs=[];tv=tt=0
for ni,n in enumerate(nat.nodes):
 if 'mesh' not in n:continue
 mat=world(ni);a,=nat.doc['meshes'][n['mesh']]['primitives'];v=nat.acc(a['attributes']['POSITION']);faces=nat.acc(a['indices']).astype(int).reshape(-1,3);rt=P[tv:tv+len(v)];assert np.allclose(v@mat[:3,:3].T+mat[:3,3],rt,rtol=0,atol=3.e-7)
 assert np.array_equal(ix[tt:tt+faces.size].reshape(-1,3)-tv,faces)
 bone=J[tv,0];assert np.all(J[tv:tv+len(v),0]==bone);tv+=len(v);tt+=faces.size
 axis_local=np.eye(3);lo=v.min(0);hi=v.max(0);assert np.all(hi>lo)
 # Original closed cube is the union of two triangles on each of six axis-aligned boundary faces.
 vv=np.unique(v,axis=0);assert len(vv)==8 and np.all(np.isclose(vv,lo,atol=2e-7)|np.isclose(vv,hi,atol=2e-7)),n['name']
 facet=v[faces];ar=np.linalg.norm(np.cross(facet[:,1]-facet[:,0],facet[:,2]-facet[:,0]),axis=1)/2
 for ax in range(3):
  for ref in (lo[ax],hi[ax]):
   mask=np.all(abs(facet[:,:,ax]-ref)<2e-7,axis=1);assert int(mask.sum())==2 and np.isclose(ar[mask].sum(),np.prod(np.delete(hi-lo,ax)),rtol=2e-6),n['name']
   # two complementary halves of quadrilateral, not two copies of same half
   a1,a2=facet[mask];A={tuple(x) for x in a1};B={tuple(x) for x in a2};assert len(A|B)==4 and len(A&B)==2
   edge=np.array(list(A&B));assert np.count_nonzero(abs(edge[1]-edge[0])>2e-7)==2
 bnode=sk['joints'][bone];loc=bind[bone]@mat;scale=np.linalg.norm(loc[:3,:3],axis=0);axes=loc[:3,:3]/scale;assert np.allclose(axes.T@axes,np.eye(3),atol=3e-6)
 bn=packed.nodes[bnode]['name'];owner=ni
 while owner in nat.parents and nat.nodes[owner]['name']!=bn:owner=nat.parents[owner]
 assert nat.nodes[owner]['name']==bn
 objs.append((bn+'/'+n['name'],bn,bnode,loc[:3,:3]@((lo+hi)/2)+loc[:3,3],axes,(hi-lo)*.5*scale))
assert tv==len(P) and tt==len(ix)
names=[o[0] for o in objs];assert len(names)==len(set(names))
bones=[o[1] for o in objs];joint=np.array([o[2] for o in objs]);c=np.array([o[3] for o in objs]);a=np.array([o[4] for o in objs]);rad=np.array([o[5] for o in objs]);assert np.all(rad>0)
def cat(x):
 if x.startswith(('Thigh','Shin','Skirt','Foot')):return x[:-1]
 if x.startswith(('Forearm','UpperArm','Hand')):return 'Arm'
 return x
def kind(i,j):
 x,y=bones[i],bones[j];a,b=cat(x),cat(y);leg={'Thigh','Shin','Foot'};low=leg|{'Skirt'}
 if a not in low and b not in low and not ('Hips' in {a,b} and 'Arm' in {a,b}):return None
 if x==y:return 'same_bone_attachment'
 if a in leg and b in leg and x[-1]!=y[-1]:return 'opposite_legs'
 if a in {'Skirt'} and b in {'Skirt'}:return 'opposite_coat_halves'
 if 'Skirt'in {a,b} and {a,b}&leg:return 'coat_over_leg_'+('same_side' if x[-1]==y[-1] else 'other_side')
 if {a,b}=={'Shin','Foot'}:return 'same_shin_boot'
 if {a,b}=={'Thigh','Shin'}:return 'same_knee_layers'
 if {a,b}=={'Thigh','Foot'}:return 'thigh_boot'
 if 'Arm'in {a,b}:return 'arm_lower_body'
 if a in {'Hips','Spine','Chest'} or b in {'Hips','Spine','Chest'}:return 'waist_coat_or_hip_root'
 return 'other_body'
pairs=[(i,j,kind(i,j)) for i,j in itertools.combinations(range(len(names)),2) if kind(i,j)]
def ranges(mask):
 z=np.diff(np.r_[False,mask,False].astype(int));return [[int(i),int(j-1)] for i,j in zip(np.where(z==1)[0],np.where(z==-1)[0])]
def sat(dx,A,B,ha,hb):
 # All 15 axes. Return signed maximum gap; negative is the minimum translation to separate.
 R=A.swapaxes(-2,-1)@B;absR=abs(R);da=np.einsum('...ji,...j->...i',A,dx);db=np.einsum('...ji,...j->...i',B,dx)
 ga=abs(da)-ha-np.einsum('...ij,...j->...i',absR,hb)
 gb=abs(db)-hb-np.einsum('...ij,...i->...j',absR,ha)
 gap=np.maximum(ga.max(-1),gb.max(-1))
 for i,j in itertools.product(range(3),repeat=2):
  u,v=(i+1)%3,(i+2)%3;m,n=(j+1)%3,(j+2)%3
  norm=np.sqrt(np.maximum(R[...,u,j]**2+R[...,v,j]**2,1e-30))
  d=abs(da[...,v]*R[...,u,j]-da[...,u]*R[...,v,j])-ha[...,u]*absR[...,v,j]-ha[...,v]*absR[...,u,j]-hb[...,m]*absR[...,i,n]-hb[...,n]*absR[...,i,m]
  gap=np.maximum(gap,np.where(norm>1e-6,d/norm,-np.inf))
 return gap
# Positive controls include a rotated thin diagonal pair with overlapping AABBs but separated OBBs.
eye=np.eye(3);s=np.sqrt(.5);A=np.array([[s,-s,0],[s,s,0],[0,0,1.]])
assert sat(np.array([0,0,0]),eye,eye,np.ones(3),np.ones(3)) < -1.99
assert abs(sat(np.array([2,0,0]),eye,eye,np.ones(3),np.ones(3))) < 1e-8
assert sat(np.array([-.2,.2,0]),A,A,np.array([1,.01,.2]),np.array([1,.01,.2]))>.2

EPS=1e-5
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
results={};metrics={}
for clip in packed.doc['animations']:
 cl=clip['name']
 if args.clip and cl not in args.clip:continue
 curve=packed.curves(cl)
 assert all(s.get('interpolation','LINEAR')=='LINEAR' for s in clip['samplers']),cl
 dur=max(packed.acc(s['input'])[-1,0] for s in clip['samplers']);ts=np.linspace(0,dur,args.samples)
 mats=np.array([[ww[i] for i in sk['joints']] for t in ts for ww in [packed.world(curve,t)]])
 MM=mats[:,joint];CC=np.einsum('fpij,pj->fpi',MM[:,:,:3,:3],c)+MM[:,:,:3,3];AA=MM[:,:,:3,:3]@a
 # Broad-phase per clip only. All non-trivial overlaps then use exact 15 separating-axis tests.
 rh=np.einsum('fpij,pj->fpi',abs(AA),rad)
 checked={};connect=np.zeros((len(ts),len(names)),dtype=bool)
 for start in range(0,len(pairs),64):
  pp=pairs[start:start+64];ii=np.array([i for i,j,_ in pp]);jj=np.array([j for i,j,_ in pp])
  dx=CC[:,jj]-CC[:,ii];may=(abs(dx)<=rh[:,jj]+rh[:,ii]+EPS).all(axis=-1)
  if not may.any():continue
  # Evaluate only broad-phase hits.
  bfr,bi=np.nonzero(may);i=ii[bi];j=jj[bi];dd=np.full(may.shape,np.inf);dd[bfr,bi]=sat(dx[bfr,bi],AA[bfr,i],AA[bfr,j],rad[i],rad[j])
  for k,(i,j,category) in enumerate(pp):
   gap=dd[:,k];hit=gap<-EPS;joined=gap<=EPS
   if not joined.any():continue
   connect[:,i]|=joined;connect[:,j]|=joined
   v={'category':category,'contact':ranges(joined),'volume_overlap':ranges(hit),'max_penetration_BB':round(max(0.,float(-gap.min()*16)),6),'max_at':int(gap.argmin())}
   key=' | '.join(sorted((names[i],names[j])));checked[key]=v
 results[cl]=checked
 metrics[cl]={'duration_s':dur,'samples':len(ts),'detached_from_any_tested_part':{n:ranges(~connect[:,i]) for i,n in enumerate(names) if cat(bones[i]) in ('Thigh','Shin','Skirt','Foot') and not np.all(connect[:,i])}}
out={'packed_sha256':sha(args.packed),'native_sha256':sha(args.native),'sample_count':args.samples,'checked_pairs_per_sample':len(pairs),'possible_classes':dict(Counter(c for _,_,c in pairs)),'epsilon_in_glb_units':EPS,'description':'Positive-volume oriented bounding cuboids validated directly against all six faces of the packed triangles; thresholds exclude tangent contact. Min separating translation in BB uses 1 GLB=16 BB. No equipment, project gameplay collision or continuous-time assertion.','parts':names,'actions':results,'metrics':metrics}
args.output.write_text(json.dumps(out,indent=1)+'\n',encoding='utf-8');print(args.packed.name,{k:len(v) for k,v in results.items()})

