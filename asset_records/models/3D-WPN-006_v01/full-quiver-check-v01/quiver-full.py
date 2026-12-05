import argparse
import hashlib
import json
import re
import struct
from pathlib import Path


SCALE = .28
CENTER_SLOT = 3
Y_OFFSET = 5.68


def load_glb(path):
    raw = path.read_bytes()
    assert struct.unpack_from('<4sII', raw) == (b'glTF', 2, len(raw))
    length, kind = struct.unpack_from('<I4s', raw, 12)
    assert kind == b'JSON'
    return json.loads(raw[20:20+length]), raw[20+length:]


def write_glb(doc, remainder, target):
    payload = json.dumps(doc,separators=(',',':')).encode()
    payload += b' ' * (-len(payload)%4)
    with target.open('xb') as fp:
        fp.write(struct.pack('<4sII',b'glTF',2,20+len(payload)+len(remainder)))
        fp.write(struct.pack('<I4s',len(payload),b'JSON')+payload+remainder)


def bounds(element, scale=1, offset=(0,0,0)):
    assert not any(element.get('rotation') or [0,0,0])
    return tuple(a*scale+b for a,b in zip(element['from'],offset)),tuple(a*scale+b for a,b in zip(element['to'],offset))


def intersects(a,b):
    return all(min(a[1][i],b[1][i]) > max(a[0][i],b[0][i])+1e-7 for i in range(3))


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def measure(root,out):
    models=root/'asset_records/models'
    ap=models/'3D-WPN-005_v01/3D-WPN-005_arrow_DRAFT_v01.bbmodel'
    qp=models/'3D-WPN-006_v01/3D-WPN-006_quiver_DRAFT_v01.bbmodel'
    arrow=json.loads(ap.read_bytes())['elements']
    quiver=json.loads(qp.read_bytes())
    model=quiver['elements']
    slots={}
    for item in model:
        match = re.fullmatch(r'tail visual peg ([1-5])', item['name'])
        if match:
            slots[int(match[1])] = item
    assert set(slots)==set(range(1,6))
    base_y=slots[CENTER_SLOT]['to'][1]
    body_group, = (g['uuid'] for g in quiver['groups'] if g['name']=='quiver_body')
    body_tree, = (g for g in quiver['outliner'] if g['uuid']==body_group)
    casing = [e for e in model if e['uuid'] in body_tree['children']]
    assert len(arrow)==23 and len(casing)==35
    positions={}
    for i,slot in sorted(slots.items()):
        low,high=bounds(slot)
        positions[i]=((low[0]+high[0])/2, Y_OFFSET+high[1]-base_y,(low[2]+high[2])/2)
    placed={i:[(e['name'],bounds(e,SCALE,pos)) for e in arrow] for i,pos in positions.items()}
    pairs=[]
    for a in placed:
        for b in placed:
            if b<=a:
                continue
            overlaps=[(x,y) for x,xb in placed[a] for y,yb in placed[b] if intersects(xb,yb)]
            if overlaps:
                pairs.append({'slots':[a,b],'intersecting_cube_pairs':len(overlaps),'first_example':overlaps[0]})
    shell=[]
    for i,boxes in placed.items():
        overlaps=[(n,e['name']) for n,nbox in boxes for e in casing if intersects(nbox,bounds(e))]
        if overlaps:
            shell.append({'slot':i,'intersecting_cube_pairs':len(overlaps),'first_example':overlaps[0]})

    doc,remainder=load_glb(qp.with_suffix('.glb'))
    target, = (i for i,n in enumerate(doc['nodes']) if n.get('name')=='visible_tail_markers')
    main=doc['scenes'][doc['scene']]['nodes']
    assert len(main)==3 and target in main
    main.remove(target)
    empty=out/'quiver-empty.glb'
    write_glb(doc,remainder,empty)
    rows=['return {scale=0.28, offsets={']
    rows += ['    {'+','.join(f'{x:.8f}' for x in pos)+'},' for pos in positions.values()]
    rows += ['} }']
    with (out/'slots.lua').open('x',encoding='utf-8',newline='\n') as f:
        f.write('\n'.join(rows)+'\n')

    data={'scope':'candidate game cuboids; rigid quiver body only; BB editor coordinates','scale_relative_to_prop':SCALE,
          'existing_center_sample_y':Y_OFFSET,'stagger_source':'quiver tail visual peg top relative to slot 3',
          'placements':positions,'prop_prop_overlaps':pairs,'prop_quiver_overlaps':shell,
          'inputs':{p.relative_to(root).as_posix():sha(p) for p in (ap,ap.with_suffix('.glb'),qp,qp.with_suffix('.glb'))},
          'outputs':{p.name:sha(p) for p in (empty,out/'slots.lua')}}
    with (out/'FIT.json').open('x',encoding='utf-8',newline='\n') as f:
        json.dump(data,f,indent=2)
        f.write('\n')
    print(json.dumps({'pairs':pairs,'quiver':shell},ensure_ascii=False))


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('repo',type=Path)
    parser.add_argument('output',type=Path)
    args=parser.parse_args()
    if not __debug__:
        raise SystemExit('Run without Python optimization so audit checks execute.')
    measure(args.repo,args.output)
