"""Build four double-sided glTF flag faces from the delivered icon pixels."""
from pathlib import Path
from PIL import Image
import hashlib, io, json, struct
R=Path(__file__).resolve().parent
icons=R.parents[3]/'assets/ui/icons'
def pad(b, fill=b'\0'):return b+fill*((-len(b))%4)
def sha(b):return hashlib.sha256(b).hexdigest()
expected={p.strip():h for h,p in (l.split(None,1) for l in (icons/'SHA256SUMS.txt').read_text(encoding='utf-8-sig').splitlines() if l.strip())}
(R/'flags').mkdir(exist_ok=True)
ids='jade grain crate weapon intel basket map bag codex pause guide unit_archer unit_spear unit_shield unit_reserve'.split()
lines=['asset_id,filename,sha256']
for id in ids:
 name='icon_'+id+'.png';raw=(icons/name).read_bytes();im=Image.open(io.BytesIO(raw))
 assert sha(raw)==expected[name].lower() and im.size==(64,64) and im.mode=='RGBA',name
 lines.append(f'{id},{name},{sha(raw)}')
 if not id.startswith('unit_'):continue
 positions=struct.pack('<12f',-.5,0,0,.5,0,0,.5,1,0,-.5,1,0)
 uv=struct.pack('<8f',0,1,1,1,1,0,0,0);indices=struct.pack('<6H',0,1,2,0,2,3)
 parts=[positions,uv,indices,raw];blob=b'';views=[]
 for part in parts:
  views.append(dict(buffer=0,byteOffset=len(blob),byteLength=len(part)));blob+=pad(part)
 doc=dict(asset=dict(version='2.0'),scene=0,scenes=[dict(nodes=[0])],nodes=[dict(mesh=0)],buffers=[dict(byteLength=len(blob))],bufferViews=views,
  accessors=[dict(bufferView=0,componentType=5126,count=4,type='VEC3',min=[-.5,0,0],max=[.5,1,0]),dict(bufferView=1,componentType=5126,count=4,type='VEC2'),dict(bufferView=2,componentType=5123,count=6,type='SCALAR')],
  images=[dict(bufferView=3,mimeType='image/png')],samplers=[dict(magFilter=9728,minFilter=9728,wrapS=33071,wrapT=33071)],textures=[dict(source=0,sampler=0)],extensionsUsed=['KHR_materials_unlit'],
  materials=[dict(doubleSided=True,alphaMode='MASK',alphaCutoff=.2,pbrMetallicRoughness=dict(baseColorTexture=dict(index=0),metallicFactor=0,roughnessFactor=1),extensions=dict(KHR_materials_unlit={}))],
  meshes=[dict(primitives=[dict(attributes=dict(POSITION=0,TEXCOORD_0=1),indices=2,material=0)])])
 j=pad(json.dumps(doc,separators=(',',':')).encode(),b' ')
 (R/'flags'/(id+'.glb')).write_bytes(struct.pack('<4sII',b'glTF',2,28+len(j)+len(blob))+struct.pack('<I4s',len(j),b'JSON')+j+struct.pack('<I4s',len(blob),b'BIN\0')+blob)
(R/'ICON_SOURCES.csv').write_text('\n'.join(lines)+'\n',encoding='utf-8-sig')
