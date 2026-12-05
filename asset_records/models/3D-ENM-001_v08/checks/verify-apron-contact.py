"""Verify six apron parts stay on the waist and clear protected regions."""
import hashlib,json,sys
from collections import defaultdict
from pathlib import Path
out=Path(sys.argv[1])
folder=out/'checks'
read=lambda p:json.loads(p.read_bytes())
digest=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
d=read(folder/'CANDIDATE.json')
pouch=read(folder/'POUCH_RECHECK.json')
assert d['packed_sha256']==pouch['packed_sha256']==digest(out/'assembly/character.glb')
assert d['sample_count']==pouch['sample_count']==481
assert len(d['actions'])==len(pouch['actions'])==8
parts={x for x in d['parts'] if x.startswith(('Hips/central front apron','Hips/central rear apron'))}
assert len(parts)==6
result={}
for clip,pairs in d['actions'].items():
    assert not [(k,v['volume_overlap']) for k,v in pairs.items() if v['category']=='protected' and v['volume_overlap']]
    assert not [k for k,v in pouch['actions'][clip].items()
                if v['category'] in ('arm_clearance','leg_clearance') and v['volume_overlap']]
    graph=defaultdict(set)
    contacts=set()
    overlap=[]
    for key,v in pairs.items():
        ends=key.split(' | ')
        if v['category']=='apron_inside' and v['volume_overlap']==[[0,480]]:
            a,b=ends
            graph[a].add(b)
            graph[b].add(a)
        if v['category']=='belt_connection' and v['volume_overlap']==[[0,480]]:
            contacts.update(ends)
        if v['category']=='adjacent_garment' and v['volume_overlap']:
            overlap.append(v['max_penetration_BB'])
    assert contacts
    seen=set(contacts)
    pending=list(contacts)
    while pending:
        neighbors=graph[pending.pop()]-seen
        seen.update(neighbors)
        pending.extend(neighbors)
    assert parts<=seen,(clip,parts-seen)
    result[clip]={'connected_apron_parts':len(parts),'protected_overlap_count':0,
                  'adjacent_same_garment_max_bb':max(overlap,default=0)}
(folder/'APRON_CONNECTIONS.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
print(len(result),'clips with all six center parts attached and no protected overlap')
