"""Bake only audited immobile visuals. Source normals, winding and albedo samples are retained."""
from pathlib import Path
import csv, hashlib, io, json, math, sys
import numpy as np
from PIL import Image

root = Path(__file__).resolve().parent
chapter = root.parent
tasks = chapter.parents[1]
sys.path.insert(0, str(tasks / 'YC-012A/tools'))
from glb import GLB

search = [root, *(chapter / f'full_campaign_v{i}' for i in (4,3,2)), chapter/'full_campaign',
          *(chapter/f'r{i}' for i in range(8,1,-1)), chapter, chapter.parent, tasks/'YC-012A']
dest = root/'quality_models'
dest.mkdir(exist_ok=True)
records = list(csv.DictReader((root/'static_sources.csv').open()))
groups = {}
for row in records:
    groups.setdefault(row['group'], []).append(row)
lua = ['return {']
for name, rows in sorted(groups.items()):
    packed = []
    for row in rows:
        path = next(p/row['path'] for p in search if (p/row['path']).is_file())
        assert hashlib.sha256(path.read_bytes()).hexdigest() == row['sha256'], path
        g = GLB(path)
        assert len(g.d['nodes'])==1 and set(g.d['nodes'][0]) <= {'mesh','name'}
        prim, = g.d['meshes'][0]['primitives']
        attr = prim['attributes']
        assert set(attr)=={'POSITION','NORMAL','TEXCOORD_0'}
        xyz, normal, uv = (g.read(attr[k]) for k in ('POSITION','NORMAL','TEXCOORD_0'))
        ids = g.read(prim['indices']).ravel() if 'indices' in prim else np.arange(len(xyz))
        a = math.radians(float(row['yaw']))
        rot = np.array([[math.cos(a),0,math.sin(a)],[0,1,0],[-math.sin(a),0,math.cos(a)]])
        xyz = xyz @ rot.T + [float(row[t]) for t in 'xyz']
        normal = normal @ rot.T
        view = g.d['bufferViews'][g.d['images'][0]['bufferView']]
        k = view.get('byteOffset',0)
        img = Image.open(io.BytesIO(g.buf[k:k+view['byteLength']])).convert('RGBA')
        if name != 'decor':
            # Integer UV translations preserve REPEAT. Duplicate only indices spanning a wrap.
            tri = uv[ids].reshape(-1,3,2)
            tri = tri - np.floor(tri.min(axis=1,keepdims=True))
            keys = np.column_stack((ids,tri.reshape(-1,2)))
            unique, inv = np.unique(keys, axis=0, return_inverse=True)
            original = unique[:,0].astype(int)
            xyz,normal,uv,ids = xyz[original],normal[original],unique[:,1:],inv.ravel()
        packed.append((xyz,normal,uv,ids,img,g.d['materials'],g.d['samplers']))
    _,_,_,_,first,materials,samplers=packed[0]
    assert all((p[5],p[6])==(materials,samplers) for p in packed)
    if name=='decor':
        atlas=first
        assert all(np.array_equal(np.asarray(p[4]),np.asarray(first)) for p in packed)
    else:
        # Repeat texels into wide gutters. Power-of-two aligned rectangles preserve mip footprints.
        border=128
        boxes=[]
        for _,_,uv,_,img,_,_ in packed:
            size=np.ceil((uv.max(axis=0)*img.size+2*border)/128).astype(int)*128
            boxes.append(tuple(size))
        width=4096
        x=y=h=0
        placements={}
        for i in sorted(range(len(boxes)),key=lambda idx:-boxes[idx][1]):
            w,hh=boxes[i]
            assert w<=width
            if x+w>width: x,y,h=0,y+h,0
            placements[i]=(x,y);x+=w;h=max(h,hh)
        height=2**math.ceil(math.log2(y+h))
        atlas=Image.new('RGBA',(width,height))
        for i,(_,_,uv,_,img,_,_) in enumerate(packed):
            w,h=boxes[i];x,y=placements[i]
            tile=np.asarray(img)
            patch=tile[(np.arange(h)[:,None]-border)%img.height,(np.arange(w)-border)%img.width]
            atlas.paste(Image.fromarray(patch),(x,y))
            uv[:] = (uv*img.size+[x+border,y+border])/atlas.size
    out=GLB();out.texture(atlas)
    out.d['materials'],out.d['samplers']=materials,samplers
    inds=[];offset=0
    for xyz,_,_,ids,*_ in packed:
        inds.append(ids.astype(np.int64)+offset);offset+=len(xyz)
    attrs={key:out.acc(np.concatenate([p[i] for p in packed]),kind)
           for i,(key,kind) in enumerate((('POSITION','VEC3'),('NORMAL','VEC3'),('TEXCOORD_0','VEC2')))}
    out.d['meshes']=[{'primitives':[{'attributes':attrs,'indices':out.acc(np.concatenate(inds),'SCALAR',5125 if offset>65535 else 5123),'material':0}]}]
    out.d['nodes']=[{'mesh':0}]
    file=f'quality_models/static-{name}.glb'
    out.save(root/file)
    lua.append('{path='+json.dumps(file)+',decor='+str(name=='decor').lower()+',sources={')
    for r in rows:
        lua.append('{'+','.join([json.dumps(r['id']),json.dumps(r['path']),*(r[k] for k in ('x','y','z','yaw'))])+'},')
    lua.append('}},')
    print(name,len(rows),atlas.size,offset,sum(map(len,inds))//3)
(root/'StaticWorldData.lua').write_text('\n'.join(lua+['}']),encoding='utf8')
