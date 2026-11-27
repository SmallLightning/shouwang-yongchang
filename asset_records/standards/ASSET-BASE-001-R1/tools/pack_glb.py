from pathlib import Path
import numpy as np,json,base64,struct,io,math
from PIL import Image
import sys
source,destination=map(Path,sys.argv[1:3]);g=json.loads(source.read_bytes());raw=base64.b64decode(g['buffers'][0]['uri'].split(',')[1]);nodes=g['nodes'];parents={c:i for i,n in enumerate(nodes) for c in n.get('children',[])}
def local(n):
 x,y,z,w=n.get('rotation',[0,0,0,1]);r=np.array([[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],[2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],[2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]])
 m=np.eye(4);m[:3,:3]=r@np.diag(n.get('scale',[1,1,1]));m[:3,3]=n.get('translation',[0,0,0]);return m
def world(i):return (world(parents[i]) if i in parents else np.eye(4))@local(nodes[i])
def read(a):
 a=g['accessors'][a];v=g['bufferViews'][a['bufferView']];dt=np.dtype({5126:'<f4',5123:'<u2',5121:'u1',5125:'<u4'}[a['componentType']]);k={'SCALAR':1,'VEC3':3,'VEC2':2,'VEC4':4}[a['type']];return np.ndarray((a['count'],k),dtype=dt,buffer=raw,offset=v.get('byteOffset',0)+a.get('byteOffset',0),strides=(v.get('byteStride',k*dt.itemsize),dt.itemsize)).copy()
bones=[i for i,n in enumerate(nodes) if 'mesh' not in n and '~' not in n['name']];idx={v:k for k,v in enumerate(bones)};jointNodes=[]
for i in bones:
 n=nodes[i].copy();n['children']=[idx[c] for c in n.get('children',[]) if c in idx]
 if not n['children']:del n['children']
 jointNodes.append(n)
pos=[];norm=[];uv=[];joints=[];indices=[];vcount=0
for i,n in enumerate(nodes):
 if 'mesh' not in n:continue
 m=world(i);owner=parents[i]
 while owner not in idx:owner=parents[owner]
 bone=idx[owner]
 for prim in g['meshes'][n['mesh']]['primitives']:
  a=prim['attributes'];xyz=read(a['POSITION']);ws=xyz@m[:3,:3].T+m[:3,3];pos.extend(ws);norm.extend(read(a['NORMAL'])@m[:3,:3].T);uv.extend(read(a['TEXCOORD_0']));joints.extend([[bone,0,0,0]]*len(xyz));indices.extend(vcount+read(prim['indices']).ravel());vcount+=len(xyz)
new=bytearray();views=[];acs=[]
def view(data,target=None):
 new.extend(bytes(-len(new)%4));v={'buffer':0,'byteOffset':len(new),'byteLength':len(data)};new.extend(data)
 if target:v['target']=target
 views.append(v);return len(views)-1
def acc(data,dt,ctype,kind,target=None,bounds=False):
 a=np.asarray(data,dtype=dt);ac=dict(bufferView=view(a.tobytes(),target),componentType=ctype,count=len(a),type=kind)
 if bounds:ac.update(min=a.min(axis=0).tolist(),max=a.max(axis=0).tolist())
 acs.append(ac);return len(acs)-1
A={'POSITION':acc(pos,'<f4',5126,'VEC3',34962,True),'NORMAL':acc(norm,'<f4',5126,'VEC3',34962),'TEXCOORD_0':acc(uv,'<f4',5126,'VEC2',34962),'JOINTS_0':acc(joints,'<u2',5123,'VEC4',34962),'WEIGHTS_0':acc([[1,0,0,0]]*vcount,'<f4',5126,'VEC4',34962)}
ix=acc(indices,'<u2',5123,'SCALAR',34963);assert max(indices)<65536
ws=np.array([world(i) for i in bones]);ib=np.linalg.inv(ws);ibacc=acc(ib.transpose(0,2,1),'<f4',5126,'MAT4');root=next(k for k,n in enumerate(jointNodes) if n['name']=='Root')

for anim in g['animations']:
 for channel in anim['channels']: channel['target']['node']=idx[channel['target']['node']]
 for sampler in anim['samplers']:
  for key in ('input','output'):
   aid=sampler[key];kind=g['accessors'][aid]['type'];values=read(aid)
   newidx=acc(values,'<f4',5126,kind,bounds=(key=='input'));sampler[key]=newidx

g.update(nodes=jointNodes+[{'name':destination.stem,'mesh':0,'skin':0}],scenes=[{'nodes':[root,len(bones)]}],scene=0,meshes=[{'primitives':[{'attributes':A,'indices':ix,'material':0}]}],skins=[{'name':'Yongchang Standard 01','skeleton':root,'joints':list(range(len(bones))),'inverseBindMatrices':ibacc}],accessors=acs,bufferViews=views)
for im in g['images']:
 pic=base64.b64decode(im.pop('uri').split(',')[1]);Image.open(io.BytesIO(pic)).verify();im.update(bufferView=view(pic),mimeType='image/png')
g['samplers']=[{'magFilter':9728,'minFilter':9728,'wrapS':33071,'wrapT':33071}];g['textures'][0]['sampler']=0;g['buffers']=[{'byteLength':len(new)}];new.extend(bytes(-len(new)%4));s=json.dumps(g,separators=(',',':')).encode();s+=b' '*(-len(s)%4);out=destination;out.write_bytes(struct.pack('<4sII',b'glTF',2,28+len(s)+len(new))+struct.pack('<I4s',len(s),b'JSON')+s+struct.pack('<I4s',len(new),b'BIN\0')+new)
# Decode the final file and evaluate bind pose and articulated limb movement.
data=out.read_bytes();nn=struct.unpack_from('<I',data,12)[0];doc=json.loads(data[20:20+nn]);blob=data[28+nn:];assert len(data)==struct.unpack_from('<I',data,8)[0]
def arr(k,dt):a=doc['accessors'][k];v=doc['bufferViews'][a['bufferView']];return np.frombuffer(blob,dtype=dt,count=v['byteLength']//np.dtype(dt).itemsize,offset=v['byteOffset']).reshape(a['count'],-1)
IB=arr(ibacc,'<f4').reshape(-1,4,4).transpose(0,2,1);P=arr(A['POSITION'],'<f4');J=arr(A['JOINTS_0'],'<u2')[:,0];assert np.allclose(arr(A['WEIGHTS_0'],'<f4').sum(1),1);assert np.allclose(ws@IB,np.eye(4),atol=1e-5)
for name in ['ShinR','ForearmL','Head']:
 bi=next(i for i,n in enumerate(jointNodes) if n['name']==name);mask=J==bi;pts=np.c_[P[mask],np.ones(mask.sum())];test=np.eye(4);test[:2,:2]=[[0,-1],[1,0]];deformed=pts@(ws[bi]@test@IB[bi]).T;assert np.max(abs(deformed[:,:3]-pts[:,:3]))>.01
print(len(bones),'joints',vcount,'vertices validated')

