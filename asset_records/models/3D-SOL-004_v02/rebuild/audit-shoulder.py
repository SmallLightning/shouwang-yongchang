"""Audit the real shoulder-candidate triangles against every native actor cuboid."""
import sys,hashlib,json,runpy
from pathlib import Path
import numpy as np
repo,original,packed,out=map(Path,sys.argv[1:5]);side=sys.argv[5]
scope=runpy.run_path(str(repo/'asset_records/models/3D-ENM-004_v01/appearance-v14-review/fit-coat-motion.py'))
Model,glb,quat=(scope[k] for k in ('Model','glb','quaternion_matrix'))
def load(path):
 m=object.__new__(Model);m.doc,m.data=glb(path);m.nodes=m.doc['nodes'];m.parents={i:k for k,n in enumerate(m.nodes) for i in n.get('children',[])}
 return m
n,p=load(original),load(packed);skin=p.doc['skins'][0];bones=skin['joints'];IB=p.acc(skin['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1)
a,=p.doc['meshes'][0]['primitives'];xyz=p.acc(a['attributes']['POSITION']);joint=p.acc(a['attributes']['JOINTS_0']).astype(int)[:,0];indices=p.acc(a['indices']).ravel().astype(int)
def world(i):
 obj=n.nodes[i];t=np.eye(4);t[:3,:3]=quat(np.array(obj.get('rotation',[0,0,0,1])))*obj.get('scale',[1,1,1]);t[:3,3]=obj.get('translation',[0,0,0])
 return (world(n.parents[i]) if i in n.parents else np.eye(4))@t
items=[];access=[];off=ioff=0;protected_meshes={}
for i,obj in enumerate(n.nodes):
 if 'mesh' not in obj:continue
 prim,=n.doc['meshes'][obj['mesh']]['primitives'];x=n.acc(prim['attributes']['POSITION']);ix=n.acc(prim['indices']).ravel().astype(int);w=world(i);j=int(joint[off]);m=IB[j]@w;anchor=p.nodes[bones[j]]['name']
 assert np.all(joint[off:off+len(x)]==j)
 np.testing.assert_allclose(xyz[off:off+len(x)],x@w[:3,:3].T+w[:3,3],rtol=0,atol=3e-7);assert np.array_equal(ix+off,indices[ioff:ioff+len(ix)])
 v=x@m[:3,:3].T+m[:3,3];off+=len(x);ioff+=len(ix)
 if obj['name'].startswith('SOL004 '):
  assert anchor=='UpperArm'+side
  tri=ix.reshape(-1,3);access.append((obj['name'],j,v[tri]));d,r=np.unique(np.round(v,7),axis=0,return_inverse=True)
  es=np.sort(r[tri][:,[(0,1),(1,2),(2,0)]].reshape(-1,2),axis=1);counts=np.unique(es,axis=0,return_counts=True)[1]
  assert np.all(counts==2),obj['name']
  protected_meshes[obj['name']]=dict(vertices=len(d),triangles=len(tri),closed=True)
 else:
  lo,hi=x.min(0),x.max(0);assert len(np.unique(x,axis=0))==8 and len(ix)==36
  scale=np.linalg.norm(m[:3,:3],axis=0)
  items.append((anchor+'/'+obj['name'],j,m[:3,:3]@((lo+hi)*.5)+m[:3,3],m[:3,:3]/scale,(hi-lo)*scale*.5))
assert off==len(xyz) and ioff==len(indices) and len(access) in (7,18)
def inside(V,extent):
 rot_edges=np.stack((V[:,1]-V[:,0],V[:,2]-V[:,1],V[:,0]-V[:,2]),axis=1)
 cross=np.cross(rot_edges[:,:,None,:],np.eye(3)[None,None,:,:]).reshape(len(V),9,3)
 normal=np.cross(rot_edges[:,0],rot_edges[:,1])[:,None]
 axes=np.concatenate((np.broadcast_to(np.eye(3),(len(V),3,3)),normal,cross),axis=1)
 span=np.linalg.norm(axes,axis=-1);r=abs(axes)@extent
 dv=np.einsum('fki,fti->fkt',axes,V)
 gap=np.maximum(dv.min(-1)-r,-r-dv.max(-1))
 return np.max(np.where(span>1e-10,gap/np.maximum(span,1e-20),-999),axis=1)<-1e-6
names,js,cs,axs,hs=zip(*items);cs,axs,hs=map(np.array,(cs,axs,hs));js=list(js);result={}
t_joint=access[0][1];mesh_tags=sum([[n]*len(t) for n,j,t in access],[]);T=np.concatenate([t for n,j,t in access])
for clip in p.doc['animations']:
 name=clip['name'];duration=max(float(p.acc(s['input'])[-1,0]) for s in clip['samplers']);curve=p.curves(name)
 ts=np.linspace(0,duration,241);m=np.array([[M[k] for k in bones] for t in ts for M in [p.world(curve,t)]])
 M=m[:,js];C=np.einsum('ftij,tj->fti',M[:,:,:3,:3],cs)+M[:,:,:3,3];A=M[:,:,:3,:3]@axs;bb=np.einsum('ftij,tj->fti',abs(A),hs)
 Tr=T@m[:,t_joint,:3,:3].transpose(0,2,1)[:,None]+m[:,t_joint,None,None,:3,3]
 low,high=Tr.min(2),Tr.max(2);allhits={}
 for i,nm in enumerate(names):
  j,k=np.where(((high>=C[:,i,None]-bb[:,i,None])&(low<=C[:,i,None]+bb[:,i,None])).all(2))
  if not len(j):continue
  success=inside((Tr[j,k]-C[j,i,None])@A[j,i],hs[i]);sel=np.where(success)[0]
  if len(sel):
   parts=sorted({mesh_tags[k[o]] for o in sel});allhits[nm]=dict(samples=int(len(set(j[sel]))),parts=parts)
 result[name]=dict(duration=duration,contacts=allhits)
out.write_text(json.dumps(dict(runtime=hashlib.sha256(packed.read_bytes()).hexdigest(),side=side,samples=241,modeled_piece_topology=protected_meshes,clips=result),indent=2),encoding='utf8')
print({k:list(v['contacts']) for k,v in result.items()})
