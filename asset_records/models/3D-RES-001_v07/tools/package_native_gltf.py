"""Consolidate actual native Blockbench glTF into registered house-instance GLBs.
Run from asset folder: python tools/package_native_gltf.py --contract PATH
No runtime bindings, map coordinates or collision data are modified.
"""
import argparse,base64,copy,io,json,struct
from pathlib import Path
import numpy as np
from PIL import Image
parser=argparse.ArgumentParser();parser.add_argument('--contract',type=Path,required=True);args=parser.parse_args()
folder=Path(__file__).resolve().parent.parent
asset_name=folder.name
doc=json.loads((folder/'SOURCE_NATIVE.gltf').read_text(encoding='utf-8'))
contract=json.loads(args.contract.read_text(encoding='utf-8'))
def data_uri(uri):
    if not uri.startswith('data:'):raise ValueError('Export is expected to embed resources')
    return base64.b64decode(uri.split(',',1)[1],validate=True)
buffers=[data_uri(b['uri']) for b in doc['buffers']]
types={5120:'i1',5121:'u1',5122:'<i2',5123:'<u2',5125:'<u4',5126:'<f4'}
widths={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4,'MAT4':16}
def access(index):
    a=doc['accessors'][index];v=doc['bufferViews'][a['bufferView']]
    if a.get('sparse'):raise ValueError('Sparse accessors are not used by this export')
    dtype=np.dtype(types[a['componentType']]);n=widths[a['type']]
    offset=v.get('byteOffset',0)+a.get('byteOffset',0)
    stride=v.get('byteStride',dtype.itemsize*n)
    return np.ndarray((a['count'],n),dtype=dtype,buffer=buffers[v['buffer']],offset=offset,
                      strides=(stride,dtype.itemsize)).copy()
def local(node):
    if 'matrix' in node:return np.array(node['matrix']).reshape((4,4),order='F')
    x,y,z,w=node.get('rotation',[0,0,0,1])
    m=np.eye(4);m[:3,:3]=np.array([
        [1-2*y*y-2*z*z,2*x*y-2*z*w,2*x*z+2*y*w],
        [2*x*y+2*z*w,1-2*x*x-2*z*z,2*y*z-2*x*w],
        [2*x*z-2*y*w,2*y*z+2*x*w,1-2*x*x-2*y*y]])@np.diag(node.get('scale',[1,1,1]))
    m[:3,3]=node.get('translation',[0,0,0]);return m
world={}
def walk(index,parent):
    world[index]=parent@local(doc['nodes'][index])
    for child in doc['nodes'][index].get('children',[]):walk(child,world[index])
for index in doc['scenes'][doc.get('scene',0)]['nodes']:walk(index,np.eye(4))
def gather(index):
    node=doc['nodes'][index];result=[]
    if 'mesh' in node:
        for primitive in doc['meshes'][node['mesh']]['primitives']:
            if primitive.get('mode',4)!=4:raise ValueError('Expected triangle primitive')
            attrs=primitive['attributes'];p=access(attrs['POSITION']).astype(float)
            n=access(attrs['NORMAL']).astype(float);uv=access(attrs['TEXCOORD_0']).astype(float)
            transform=world[index]
            p=(np.c_[p,np.ones(len(p))]@transform.T)[:,:3]
            n=n@np.linalg.inv(transform[:3,:3]);n/=np.maximum(np.linalg.norm(n,axis=1)[:,None],1e-12)
            ids=access(primitive['indices']).reshape(-1).astype(np.uint32)
            result.append((p,n,uv,ids))
    for child in node.get('children',[]):result.extend(gather(child))
    return result

canonical='south-house-01'
slot_names=contract['building_instances'][canonical]['assemblyVariantIds']
slot_nodes={n['name']:i for i,n in enumerate(doc['nodes']) if n.get('name') in slot_names}
assert set(slot_nodes)==set(slot_names)
raw={name:gather(slot_nodes[name]) for name in slot_names}
all_pos=np.concatenate([p for pieces in raw.values() for p,n,uv,ids in pieces])
assert np.isclose(np.ptp(all_pos[:,0]),6.76,atol=1e-5),'Native units must already be H'
image=data_uri(doc['images'][0]['uri'])
saved=np.array(Image.open(folder/'albedo.png').convert('RGBA'))
assert np.array_equal(np.array(Image.open(io.BytesIO(image)).convert('RGBA')),saved)

def make(instance,destination,only_slot=None):
 info=contract['building_instances'][instance]
 assert info['asset_id']=='3D-RES-001'
 assert info['WHD']==contract['building_instances'][canonical]['WHD']
 out={'asset':{'version':'2.0','generator':'Blockbench 5.2.2 native glTF; per-slot static consolidation'},
  'scene':0,'scenes':[{'name':instance,'nodes':[]}],'nodes':[],'meshes':[],'accessors':[],'bufferViews':[],
  'materials':[{'name':'limewash_chestnut_slate','pbrMetallicRoughness':{'baseColorTexture':{'index':0},'metallicFactor':0,'roughnessFactor':1},'doubleSided':True}],
  'samplers':[{'magFilter':9728,'minFilter':9728,'wrapS':33071,'wrapT':33071}],
  'textures':[{'sampler':0,'source':0}],'images':[],
  'extras':{'unit':'H','front':'+Z','up':'+Y','roofSocket':info['roofSocket'],'status':'candidate; team and Dora review pending','instance':instance}}
 binary=bytearray();checks=[];alterations=[]
 def append(data,target=None):
  binary.extend(b'\0'*((-len(binary))%4));offset=len(binary);binary.extend(data)
  v={'buffer':0,'byteOffset':offset,'byteLength':len(data)}
  if target:v['target']=target
  out['bufferViews'].append(v);return len(out['bufferViews'])-1
 def accessor(array,kind,component,target):
  i={'bufferView':append(array.tobytes(),target),'componentType':component,'count':len(array),'type':kind}
  if kind=='VEC3':i.update(min=array.min(0).tolist(),max=array.max(0).tolist())
  out['accessors'].append(i);return len(out['accessors'])-1
 for name in ([only_slot] if only_slot else info['assemblyVariantIds']):
  suffix=name[len(instance):];source=canonical+suffix
  pieces=list(raw[source]);pivot=world[slot_nodes[source]][:3,3].copy()
  if info['access']!='enterable' and suffix=='_front':
   # Ambient registrations have six rigid slots. Bake closed articulated pieces
   # into the front wall, inset only their depth to its frozen visual envelope.
   for extra in ['_door','_window']:
    extra_raw=raw[canonical+extra];highest=max(p[:,2].max() for p,n,u,i in extra_raw)
    shift=min(0,contract['visual_variants'][name]['bounds'][1][2]-highest)
    for p,n,u,i in extra_raw:pieces.append((p+np.array([0,0,shift]),n,u,i))
    alterations.append({'part':extra,'depth_shift_H':float(shift),'reason':'closed rigid ambient front, no interaction slot'})
  positions=[];normals=[];uvs=[];indices=[];offset=0
  for p,n,u,i in pieces:
   positions.append(p-pivot);normals.append(n);uvs.append(u);indices.append(i+offset);offset+=len(p)
  p=np.concatenate(positions).astype('<f4');n=np.concatenate(normals).astype('<f4');u=np.concatenate(uvs).astype('<f4');i=np.concatenate(indices).astype('<u4')
  prim={'mode':4,'material':0,'attributes':{'POSITION':accessor(p,'VEC3',5126,34962),'NORMAL':accessor(n,'VEC3',5126,34962),'TEXCOORD_0':accessor(u,'VEC2',5126,34962)},'indices':accessor(i,'SCALAR',5125,34963)}
  out['meshes'].append({'name':name,'primitives':[prim]})
  out['nodes'].append({'name':name,'mesh':len(out['meshes'])-1,'translation':([0,0,0] if only_slot else pivot.tolist()),'extras':{'asset_id':contract['visual_variants'][name]['asset_id'],'variant':name}})
  out['scenes'][0]['nodes'].append(len(out['nodes'])-1)
  bounds=[p.min(0).tolist(),p.max(0).tolist()];expected=contract['visual_variants'][name]['bounds']
  error=float(np.max(np.abs(np.array(bounds)-np.array(expected))))
  checks.append({'slot':name,'vertices':len(p),'triangles':len(i)//3,'pivot_H':pivot.tolist(),'bounds_H':bounds,'frozen_bounds_H':expected,'max_abs_error_H':error,'pass':error<.012})
 out['images']=[{'bufferView':append(image),'mimeType':'image/png','name':'albedo'}]
 out['buffers']=[{'byteLength':len(binary)}]
 jd=json.dumps(out,separators=(',',':')).encode();jd+=b' '*((-len(jd))%4);binary.extend(b'\0'*((-len(binary))%4))
 total=12+8+len(jd)+8+len(binary)
 blob=struct.pack('<4sII',b'glTF',2,total)+struct.pack('<I4s',len(jd),b'JSON')+jd+struct.pack('<I4s',len(binary),b'BIN\0')+binary
 destination.parent.mkdir(exist_ok=True,parents=True);destination.write_bytes(blob)
 report={'file':destination.relative_to(folder).as_posix(),'instance':instance,'format':'GLB 2.0','self_contained':True,'runtime_meshes':len(out['meshes']),'runtime_primitives':len(out['meshes']),'materials':1,'embedded_images':1,'texture_size':list(saved.shape[1::-1]),'texture_pixels_match_saved_albedo':True,'vertices':sum(c['vertices'] for c in checks),'triangles':sum(c['triangles'] for c in checks),'animations':0,'skins':0,'byte_length':total,'slot_checks':checks,'closed_ambient_adjustments':alterations,'Dora':'not run'}
 assert all(c['pass'] for c in checks),report
 return report
reports=[]
for instance,info in contract['building_instances'].items():
 if info['asset_id']=='3D-RES-001':reports.append(make(instance,folder/'instances'/(instance+'.glb')))
part_reports=[]
for instance,info in contract['building_instances'].items():
 if info['asset_id']=='3D-RES-001':
  for slot in info['assemblyVariantIds']:part_reports.append(make(instance,folder/'parts'/(slot+'.glb'),slot))
(folder/'PART_GLB_VALIDATION.json').write_text(json.dumps({'parts':part_reports,'origin_policy':'Individual files have node translation zero; articulated geometry is local to its registered pivot. Assembled GLBs retain pivots.'},indent=2)+'\n',encoding='utf-8')
main=make(canonical,folder/(asset_name+'.glb'))
(folder/'GLB_VALIDATION.json').write_text(json.dumps(main,indent=2)+'\n',encoding='utf-8')
(folder/'INSTANCE_COVERAGE.json').write_text(json.dumps({'asset':'3D-RES-001','instances':reports,'individual_part_files':[r['file'] for r in part_reports],'runtime_bindings_modified':False,'shared_source':asset_name+'.bbmodel','placements':'Read from original contract by integrator; world placement not baked'},indent=2)+'\n',encoding='utf-8')
print(json.dumps({'canonical_slots':len(main['slot_checks']),'instances':len(reports),'instance_slots':sum(len(r['slot_checks']) for r in reports),'all_frozen_bounds_pass':True,'vertices':main['vertices'],'triangles':main['triangles']}))
