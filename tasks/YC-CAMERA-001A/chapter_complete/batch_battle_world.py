"""Generate spatial batches for tactical rendering. Keep animated doors and characters separate."""
import json,math,io,sys
from collections import defaultdict
from pathlib import Path
import numpy as np
from PIL import Image
from build_quality import BASE,GLB,OUT,C,R
def build():
    groups=defaultdict(list);registry=[];decor=[]
    for obj in C['instances']:
        if obj['logical'] in ('terrain','bridge','npc','player') or obj.get('role') in ('floor','window','door'):continue
        registry.append(obj['id'])
        path=BASE/C['variants'][obj['variant']]['gray']
        groups[(int(obj['position'][0]//26),int(obj['position'][2]//26))].append((path,obj['position'],obj['yaw']))
    for obj in json.loads((OUT/'objects.json').read_bytes()):
        if not obj['owner']:continue
        decor.append(obj['id']);x,y,z=obj['pos']
        groups[(int(x//26),int(z//26))].append((OUT/(obj['id']+'.glb'),obj['pos'],obj['yaw']))
    files=[]
    for (i,j),entries in groups.items():
        verts=[];norms=[];indices=[];vertex_colors=[];offset=0
        for path,pos,yaw in entries:
            g=GLB(path);d=g.d;prim=d['meshes'][0]['primitives'][0];at=prim['attributes']
            v=g.read(at['POSITION']);n=g.read(at['NORMAL']);uv=g.read(at['TEXCOORD_0'])
            view=d['bufferViews'][d['images'][0]['bufferView']];a=view.get('byteOffset',0)
            pal=np.array(Image.open(io.BytesIO(g.buf[a:a+view['byteLength']])).convert('RGB'))
            tint=pal[0,np.minimum((uv[:,0]*pal.shape[1]).astype(int),pal.shape[1]-1)]
            r=math.radians(yaw);rot=np.array([[math.cos(r),0,math.sin(r)],[0,1,0],[-math.sin(r),0,math.cos(r)]])
            verts.append(v @ rot.T+pos);norms.append(n @ rot.T);vertex_colors.append(tint)
            ids=g.read(prim['indices']).ravel() if 'indices' in prim else np.arange(len(v))
            indices.append(ids.astype('int32')+offset);offset+=len(v)
        colors,inverse=np.unique(np.concatenate(vertex_colors),axis=0,return_inverse=True)
        img=Image.fromarray(colors[None,:,:].astype('uint8'));coords=np.column_stack(((inverse+.5)/len(colors),np.full(len(inverse),.5)))
        g=GLB();g.texture(img);g.d['asset']['generator']='YC-R1 tactical aggregation'
        g.d['meshes']=[{'primitives':[{'attributes':{'POSITION':g.acc(np.concatenate(verts),'VEC3'),'NORMAL':g.acc(np.concatenate(norms),'VEC3'),'TEXCOORD_0':g.acc(coords,'VEC2')},'indices':g.acc(np.concatenate(indices),'SCALAR',5125 if offset>65535 else 5123),'material':0}]}]
        name=f'tactical-{i}-{j}';g.d['nodes']=[{'mesh':0}];g.save(OUT/(name+'.glb'));files.append(name)
    def arr(items):return '{'+','.join(json.dumps(x) for x in items)+'}'
    (R/'BattleWorldBatches.lua').write_text('return {models='+arr(files)+',registry='+arr(registry)+',decor='+arr(decor)+'}',encoding='ascii')
    print(len(files),'batches',len(registry),'registry parts',len(decor),'trim groups')
if __name__=='__main__':build()
