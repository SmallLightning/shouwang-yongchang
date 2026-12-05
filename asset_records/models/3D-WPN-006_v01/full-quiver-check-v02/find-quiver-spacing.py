
"""Find small planar offsets for the existing five virtual arrow meshes."""
import copy
import functools
import hashlib
import itertools
import json
import math
import sys
import uuid
from pathlib import Path

import numpy as np

STEP=.025
MARGIN=.025
SCALE=.28
ARROW='asset_records/models/3D-WPN-005_v01/3D-WPN-005_arrow_DRAFT_v01.bbmodel'
QUIVER='asset_records/models/3D-WPN-006_v01/3D-WPN-006_quiver_DRAFT_v01.bbmodel'
BASELINE='asset_records/models/3D-WPN-006_v01/full-quiver-check-v01/FIT.json'

def read(path):
    return json.loads(path.read_bytes())

def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def extents(elements,scale=1):
    assert all(not any(e.get('rotation',[])) for e in elements)
    return np.asarray([[e['from'],e['to']] for e in elements],dtype=float)*scale

def gaps(a,b):
    return np.maximum(a[:,None,0,:]-b[None,:,1,:],b[None,:,0,:]-a[:,None,1,:])

def overlap_count(a,b):
    return int(np.sum(np.max(gaps(a,b),axis=-1)<-1e-7))

def distance(a,b):
    return float(np.min(np.linalg.norm(np.maximum(gaps(a,b),0),axis=-1)))

def solve(base,arrow,casing):
    @functools.lru_cache(None)
    def bounds_at(i,dx,dz):
        return arrow+base[i]+(STEP*dx,0,STEP*dz)

    @functools.lru_cache(None)
    def inside(i,dx,dz):
        bounds=bounds_at(i,dx,dz)
        # The lowest quiver chamber already includes the original five tips;
        # retaining the tips within that opening preserves their insertion.
        p=base[i]+(STEP*dx,0,STEP*dz)
        return abs(p[0])<=1.11 and abs(p[2])<=.71 and overlap_count(bounds,casing)==0

    @functools.lru_cache(None)
    def compatible(i,j,dx,dz):
        return distance(bounds_at(i,0,0),bounds_at(j,dx,dz))>=MARGIN-1e-8

    for radius in range(17):
        options=sorted(((x*x+z*z,x,z) for x,z in itertools.product(range(-radius,radius+1),repeat=2)
                        if x*x+z*z<=radius*radius),key=lambda v:(v[0],v[1],v[2]))
        feasible={i:[p for p in options if inside(i,p[1],p[2])] for i in range(5)}
        if any(not group for group in feasible.values()):
            continue
        # Test the two original conflicting pairs first, then the unchanged slot.
        order=(1,3,2,4,0)
        best=None
        def search(picked,cost):
            nonlocal best
            if best is not None and cost>=best[0]:
                return
            if len(picked)==len(order):
                best=(cost,picked.copy())
                return
            i=order[len(picked)]
            for weight,x,z in feasible[i]:
                if best is not None and cost+weight>=best[0]:
                    break
                if not all(compatible(j,i,x-xj,z-zj) for j,(xj,zj) in picked.items()):
                    continue
                picked[i]=(x,z)
                search(picked,cost+weight)
                picked.pop(i)
        search({},0)
        if best is not None:
            return np.asarray([[STEP*best[1][i][0],0,STEP*best[1][i][1]] for i in range(5)]),radius,best[0]
    raise ValueError('No tested layout fits the unchanged geometry')

def render_source(quiver,arrow,placements):
    doc=copy.deepcopy(quiver)
    tail=next(g['uuid'] for g in doc['groups'] if g['name']=='visible_tail_markers')
    tail_tree=next(g for g in doc['outliner'] if g['uuid']==tail)
    doc['elements']=[e for e in doc['elements'] if e['uuid'] not in tail_tree['children']]
    doc['groups']=[g for g in doc['groups'] if g['uuid']!=tail]
    doc['outliner']=[g for g in doc['outliner'] if g['uuid']!=tail]
    assert len(doc['textures'])==len(arrow['textures'])==1
    texture=copy.deepcopy(arrow['textures'][0])
    texture['id']='1'
    doc['textures'].append(texture)
    def uid(label):
        return str(uuid.uuid5(uuid.NAMESPACE_URL,'yongchang/quiver-fit-v02/'+label))
    doc['name']='Quiver full · five separate project arrows'
    for i,placement in enumerate(placements,1):
        group=uid(f'slot-{i}')
        children=[]
        doc['groups'].append(dict(uuid=group,name=f'arrow_slot_{i}',origin=placement.tolist(),
                                  rotation=[0,0,0],visibility=True,export=True,children=[]))
        for existing in arrow['elements']:
            cube=copy.deepcopy(existing)
            cube['uuid']=uid(f'{i}/{cube["uuid"]}')
            for field in ('from','to','origin'):
                cube[field]=(np.asarray(cube[field])*SCALE+placement).round(8).tolist()
            for face in cube['faces'].values():
                assert face.get('texture')==0
                face['texture']=1
            children.append(cube['uuid'])
            doc['elements'].append(cube)
        doc['outliner'].append(dict(uuid=group,children=children))
    return doc

def main(repo,out):
    out.mkdir(parents=True,exist_ok=False)
    base_doc=read(repo/BASELINE)
    arrow_file,quiver_file=repo/ARROW,repo/QUIVER
    for path,expected in base_doc['inputs'].items():
        assert digest(repo/path)==expected,path
    assert base_doc['scale_relative_to_prop']==SCALE
    arrow,quiver=read(arrow_file),read(quiver_file)
    body=next(g['uuid'] for g in quiver['groups'] if g['name']=='quiver_body')
    group=next(n for n in quiver['outliner'] if n['uuid']==body)
    casing=extents([e for e in quiver['elements'] if e['uuid'] in group['children']])
    arrows=extents(arrow['elements'],SCALE)
    base=np.asarray([base_doc['placements'][str(i)] for i in range(1,6)])
    delta,radius,cost=solve(base,arrows,casing)
    positions=(base+delta).round(8)
    old=[arrows+p for p in base]
    adjusted=[arrows+p for p in positions]
    pairings=list(itertools.combinations(range(5),2))
    before=[{'slots':[i+1,j+1],'pairs':n} for i,j in pairings if (n:=overlap_count(old[i],old[j]))]
    assert before==[{'slots':[2,4],'pairs':9},{'slots':[3,5],'pairs':18}]
    assert all(overlap_count(adjusted[i],adjusted[j])==0 for i,j in pairings)
    assert all(overlap_count(box,casing)==0 for box in adjusted)
    minima={'between_arrows':min(distance(adjusted[i],adjusted[j]) for i,j in pairings),
            'arrow_to_body':min(distance(b,casing) for b in adjusted)}
    assert minima['between_arrows']>=MARGIN-1e-7 and minima['arrow_to_body']>0
    placements={'scope':'static project art fixture, BB editor units, rigid shell and five separate models',
               'before':base.round(8).tolist(),'after':positions.tolist(),'translations':delta.round(8).tolist(),
               'scale':SCALE,'lattice_step':STEP,'clearance_requirement':MARGIN,
               'search_radius':STEP*radius,'movement_cost_grid_squared':cost,
               'before_overlap':before,'after_overlap':[],'after_body_overlap':[],
               'minimum_clearance':minima,'sha256_baseline':digest(repo/BASELINE),'inputs_sha256':base_doc['inputs']}
    (out/'FIT.json').write_text(json.dumps(placements,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
    rows=['return {','  scale=0.28,']
    for name,coords in (('before',base),('after',positions)):
        rows.append('  '+name+'={')
        rows.extend('    {'+','.join(f'{x:.8f}' for x in p)+'},' for p in coords)
        rows.append('  },')
    (out/'slots.lua').write_text('\n'.join(rows+['}'])+'\n',encoding='utf8')
    (out/'quiver-full-spaced.bbmodel').write_text(json.dumps(render_source(quiver,arrow,positions),ensure_ascii=False),encoding='utf8')
    print(json.dumps({'moves':delta.tolist(),'radius':radius*STEP,'clearance':minima}))

if __name__=='__main__':
    main(*map(Path,sys.argv[1:]))
