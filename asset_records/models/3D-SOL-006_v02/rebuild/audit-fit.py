"""Inspect actually exported wrap triangles and body solids in the packed R1 animations."""
import sys,json,runpy,hashlib,itertools
from pathlib import Path
import numpy as np
repo,native,path,out=map(Path,sys.argv[1:5]);side=sys.argv[5]
f=repo/'asset_records/models/3D-ENM-004_v01/appearance-v14-review/fit-coat-motion.py';h=runpy.run_path(str(f));M=h['Model'];read=h['glb'];qmat=h['quaternion_matrix'];raw_acc=h['accessor']
def shell(p):
 m=object.__new__(M);m.doc,m.data=read(p);m.nodes=m.doc['nodes'];m.ids={n['name']:i for i,n in enumerate(m.nodes)};m.parents={i:k for k,n in enumerate(m.nodes) for i in n.get('children',[])};return m
N,P=shell(native),shell(path);B=P.doc['skins'][0];J=B['joints'];IB=P.acc(B['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1)
geom=P.doc['meshes'][0]['primitives'][0];aa=geom['attributes'];positions=P.acc(aa['POSITION']);joints=P.acc(aa['JOINTS_0']).astype(int);indices=P.acc(geom['indices']).ravel().astype(int)
def nworld(i):
 d=N.nodes[i];a=np.eye(4);a[:3,:3]=qmat(np.asarray(d.get('rotation',[0,0,0,1])))*d.get('scale',[1,1,1]);a[:3,3]=d.get('translation',[0,0,0])
 return (nworld(N.parents[i])@a if i in N.parents else a)
cubes=[];nv=ni=0;strip=None
for k,n in enumerate(N.nodes):
 if 'mesh' not in n:continue
 a,=N.doc['meshes'][n['mesh']]['primitives'];x=N.acc(a['attributes']['POSITION']);tri=N.acc(a['indices']).astype(int).ravel();m=nworld(k);sl=slice(nv,nv+len(x))
 np.testing.assert_allclose(x@m[:3,:3].T+m[:3,3],positions[sl],rtol=0,atol=3e-7)
 assert np.array_equal(tri+nv,indices[ni:ni+len(tri)])
 jb=int(joints[nv,0]);assert np.all(joints[sl,0]==jb)
 bind=IB[jb]@m;name=P.nodes[J[jb]]['name'];v=x@bind[:3,:3].T+bind[:3,3]
 nv+=len(x);ni+=len(tri)
 if n['name'].startswith('SOL006 removable cloth'):
  strip=(jb,v,tri.reshape(-1,3));assert name=='Forearm'+side
 else:
  l,r=x.min(0),x.max(0);assert len(x)==24 and len(np.unique(x,axis=0))==8
  ss=np.linalg.norm(bind[:3,:3],axis=0)
  cubes.append((name+'/'+n['name'],name,jb,bind[:3,:3]@((l+r)/2)+bind[:3,3],bind[:3,:3]/ss,(r-l)*.5*ss))
assert nv==len(positions) and ni==len(indices) and strip
# Exact 15-axis cube/cube collision test from the checked-in R1 QA.
a=(repo/'asset_records/models/3D-SOL-003_v04/checks/standard/audit-lower.py').read_text(encoding='utf8')
ctx={'np':np,'itertools':itertools};exec(a[a.index('def sat('):a.index('# Positive controls')],ctx);sat=ctx['sat']
names,bones,bidx,cent,axis,half=zip(*cubes);bidx=np.array(bidx);cent,axis,half=map(np.array,(cent,axis,half));bc=np.arange(len(names))
jb,v,tri=strip;T=v[tri]
rounded=np.round(v,7);_,rmap=np.unique(rounded,axis=0,return_inverse=True);edges=np.sort(rmap[tri][:,[(0,1),(1,2),(2,0)]].reshape(-1,2),axis=1);edge_count=np.unique(edges,axis=0,return_counts=True)[1]
assert np.all(edge_count==2)
def tri_cube(V,ext):
 e=np.stack((V[:,1]-V[:,0],V[:,2]-V[:,1],V[:,0]-V[:,2]),axis=1)
 normal=np.cross(e[:,0],e[:,1])[:,None]
 cross=np.cross(e[:,:,None,:],np.eye(3)[None,None,:,:]).reshape(len(V),9,3)
 A=np.concatenate((np.broadcast_to(np.eye(3),(len(V),3,3)),normal,cross),axis=1)
 norm=np.linalg.norm(A,axis=-1);lam=np.einsum('fki,ft i->fkt'.replace(' ',''),A,V)
 r=abs(A)@ext
 gap=np.maximum(lam.min(-1)-r,-r-lam.max(-1))
 return np.max(np.where(norm>1e-10,gap/np.maximum(norm,1e-20),-1e3),axis=1)<-1e-6
def arm(b):return b.startswith(('Hand','Forearm','UpperArm'))
hand='Hand'+('R' if side=='L' else 'L');hp=next(i for i,n in enumerate(names) if n==hand+'/palm')
av=[i for i,b in enumerate(bones) if arm(b)];arms_x=[(i,j) for i,j in itertools.combinations(av,2) if bones[i][-1]!=bones[j][-1]]
body_pairs=arms_x+[(i,j) for i in av for j in bc if not arm(bones[j]) and bones[j] not in ('Root',)]
pi,pj=np.array(body_pairs).T
results={}
for clip in P.doc['animations']:
 cl=clip['name'];end=max(P.acc(s['input'])[-1,0] for s in clip['samplers']);ts=np.linspace(0,end,241);curves=P.curves(cl)
 ms=np.array([[W[i] for i in J] for t in ts for W in [P.world(curves,t)]])
 Mj=ms[:,bidx];Cc=np.einsum('fpij,pj->fpi',Mj[:,:,:3,:3],cent)+Mj[:,:,:3,3];Aa=Mj[:,:,:3,:3]@axis
 d=Cc[:,pj]-Cc[:,pi];g=sat(d,Aa[:,pi],Aa[:,pj],half[pi],half[pj])
 ab={}
 for z,(i,j) in enumerate(body_pairs):
  hit=np.where(g[:,z]<-1e-5)[0]
  if len(hit):ab[names[i]+' | '+names[j]]=dict(samples=len(hit),max_BB=round(float(-g[:,z].min()*16),5))
 Tris=T@ms[:,jb,:3,:3].transpose(0,2,1)[:,None]+ms[:,jb,None,None,:3,3]
 mn,mx=Tris.min(2),Tris.max(2);half_world=np.einsum('fpij,pj->fpi',abs(Aa),half)
 intersects={};distance=[]
 for i,name in enumerate(names):
  overlap=(mx>Cc[:,i,None]-half_world[:,i,None]+1e-7).all(2)&(mn<Cc[:,i,None]+half_world[:,i,None]-1e-7).all(2)
  ts0,tri0=np.where(overlap)
  if len(ts0):
   sub=(Tris[ts0,tri0]-Cc[ts0,i,None])@Aa[ts0,i];h0=tri_cube(sub,half[i]);hit=ts0[h0]
   if len(hit):intersects[name]=dict(samples=len(np.unique(hit)),triangle_time_pairs=int(h0.sum()))
 Va=(v@ms[:,jb,:3,:3].transpose(0,2,1)+ms[:,jb,None,:3,3]-Cc[:,hp,None])@Aa[:,hp]
 delta=np.maximum(abs(Va)-half[hp],0);distance=np.linalg.norm(delta,axis=-1).min(1)*16
 subset={k:v for k,v in ab.items() if k.split(' | ')[0].startswith('Hand') or k.split(' | ')[1].startswith('Hand')}
 results[cl]=dict(duration_s=float(end),cloth_contacts=intersects,body_pairs=ab,palm_pairs=subset,palm_nearest_vertex_BB=[round(float(distance.min()),4),round(float(distance.max()),4)])
out.write_text(json.dumps(dict(hash_sha256=hashlib.sha256(path.read_bytes()).hexdigest(),closed_triangles=len(tri),deduplicated_vertices=len(np.unique(rmap)),frames_per_clip=241,source_side=side,clips=results),indent=2),encoding='utf8')
for k,f in results.items():print(k,dict([(q,v['samples']) for q,v in f['cloth_contacts'].items()]),f['palm_nearest_vertex_BB'],list(f['palm_pairs'].items())[:12] if 'Support' in k else '')
