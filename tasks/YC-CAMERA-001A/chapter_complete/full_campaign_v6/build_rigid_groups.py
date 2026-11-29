"""Compile rigid compound props and warning glyphs from audited native transforms."""
from pathlib import Path
import sys, csv, math, re, io
import numpy as np
from PIL import Image
here = Path(__file__).resolve().parent
chapter = here.parent
tasks = chapter.parents[1]
sys.path.insert(0,str(tasks/'YC-012A/tools'))
from glb import GLB
model = GLB(tasks/'YC-012A'/'PLACEHOLDER_unit.glb') if (tasks/'YC-012A'/'PLACEHOLDER_unit.glb').exists() else GLB(next(p/'PLACEHOLDER_unit.glb' for p in [chapter/'r7',chapter,chapter.parent,tasks/'YC-011A'] if (p/'PLACEHOLDER_unit.glb').exists()))
primitive=model.d['meshes'][0]['primitives'][0]
assert 'indices' not in primitive
positions,normals=(model.read(primitive['attributes'][k]) for k in ('POSITION','NORMAL'))
groups={}
for r in csv.DictReader((here/'rigid_sources.csv').open()):
    groups.setdefault(r['group'],[]).append(r)
groups['village-props'] = groups.pop('props') + groups.pop('mat')
for key,rows in groups.items():
    out=GLB(); vv=[];nn=[];cc=[]
    for r in rows:
        pos=np.array([float(r[k]) for k in 'xyz'])
        scale=np.array([float(r['s'+k]) for k in 'xyz'])
        xyz=np.radians([float(r['a'+k]) for k in 'xyz'])
        assert np.count_nonzero(xyz)<=1
        x,y,z=xyz
        rot=np.array([[math.cos(y),0,math.sin(y)],[0,1,0],[-math.sin(y),0,math.cos(y)]]) if y else np.array([[math.cos(z),-math.sin(z),0],[math.sin(z),math.cos(z),0],[0,0,1]]) if z else np.array([[1,0,0],[0,math.cos(x),-math.sin(x)],[0,math.sin(x),math.cos(x)]])
        vv.extend((positions*scale)@rot.T+pos)
        n=(normals/scale)@rot.T;nn.extend(n/np.linalg.norm(n,axis=1)[:,None])
        rgb=np.array(list(bytes.fromhex(r['tint'])))/255
        cc.extend([rgb]*len(positions))
    out.d['materials']=model.d['materials']
    attrs={a:out.acc(v,'VEC3') for a,v in [('POSITION',vv),('NORMAL',nn),('COLOR_0',cc)]}
    out.d['nodes']=[{'mesh':0}]
    out.d['meshes']=[{'primitives':[{'attributes':attrs,'material':0}]}]
    out.save(here/f'quality_models/rigid-{key}.glb')
# The existing battle-only casings are exact, opaque geometry with point-sampled palette textures.
# Use their original texels and triangle indices without touching the independently controlled parts.
files=sorted((chapter/'quality_models').glob('tactical-*.glb'))
assert len(files)==10
out=GLB();blocks=[];pixels=[];offset=0
for f in files:
    g=GLB(f);p=g.d['meshes'][0]['primitives'][0];a=p['attributes']
    view=g.d['bufferViews'][g.d['images'][0]['bufferView']];k=view['byteOffset']
    tex=np.asarray(Image.open(io.BytesIO(g.buf[k:k+view['byteLength']])).convert('RGB'))
    assert tex.shape[0]==1
    uv=g.read(a['TEXCOORD_0'])
    pixels.append(tex[0,np.clip((uv[:,0]*tex.shape[1]).astype(int),0,tex.shape[1]-1)])
    pos,norm=(g.read(a[att]) for att in ['POSITION','NORMAL'])
    blocks.append((pos,norm,g.read(p['indices']).ravel().astype(int)+offset));offset+=len(pos)
pal,uv=np.unique(np.concatenate(pixels),axis=0,return_inverse=True)
out.texture(Image.fromarray(pal[None,:,:]))
uv=uv.ravel()
attrs={'POSITION':out.acc(np.concatenate([b[0] for b in blocks]),'VEC3'),'NORMAL':out.acc(np.concatenate([b[1] for b in blocks]),'VEC3'),'TEXCOORD_0':out.acc(np.column_stack(((uv+.5)/len(pal),np.full(len(uv),.5))),'VEC2')}
out.d['nodes']=[{'mesh':0}]
out.d['meshes']=[{'primitives':[{'attributes':attrs,'material':0,'indices':out.acc(np.concatenate([b[2] for b in blocks]),'SCALAR',5125 if offset>65535 else 5123)}]}]
out.save(here/'quality_models/tactical-rigid.glb')
