from collections import defaultdict
from pathlib import Path
import sys,json
check=Path(sys.argv[1])
old,cur=[json.loads((check/f'{label}.json').read_bytes()) for label in ('BASELINE','CANDIDATE')]
groups={
 'sleeve side fold':('shoulder upper face lap','shoulder upper outer lap','shoulder lower face lap','shoulder rear overlap'),
 'sleeve folded edge':('sleeve edge narrow ridge',),
 'wide folded front':('mid forearm short lap','cuff front turnback','cuff rear turnback','cuff outer turnback',
                      'cuff inner turnback','thin inner front fold','thin inner outer fold')
}
source={new:parent for parent,children in groups.items() for new in children}
def canonical(name):
    bone,part=name.split('/',1)
    if part.endswith((' L',' R')) and part[:-2] in source:
        return f'{bone}/{source[part[:-2]]}{part[-2:]}'
    return name
def indices(ranges):
    return {i for start,end in ranges for i in range(start,end+1)}
results={}
for clip,pairs in cur['actions'].items():
    before=old['actions'][clip]
    extra=[]
    seats=defaultdict(set)
    for key,pair in pairs.items():
        names=key.split(' | ')
        if pair['category']=='same_bone_seat' and pair['volume_overlap']==[[0,480]]:
            a,b=names
            seats[a].add(b)
            seats[b].add(a)
        if pair['category']!='protected' or not pair['volume_overlap']:continue
        source_key=' | '.join(sorted(map(canonical,names)))
        base=before.get(source_key,{'volume_overlap':[],'max_penetration_BB':0})
        count=len(indices(pair['volume_overlap'])-indices(base['volume_overlap']))
        deeper=pair['max_penetration_BB']-base['max_penetration_BB']
        if count or deeper>.001:
            extra.append((key,count,round(deeper,6)))
    groups_ok={}
    for part in ('L','R'):
        for joint,seed in [('UpperArm','upper short sleeve'),('Forearm','forearm volume')]:
            root=f'{joint}{part}/{seed} {part}'
            seen={root}
            todo=list(seen)
            while todo:
                next_nodes=seats[todo.pop()]-seen
                seen.update(next_nodes)
                todo.extend(next_nodes)
            expected=[p for p in cur['parts'] if p.startswith(f'{joint}{part}/') and canonical(p)!=p]
            groups_ok[f'{joint}{part}']={'expected':len(expected),'detached':sorted(set(expected)-seen)}
    assert not extra and all(not v['detached'] for v in groups_ok.values()), (clip,extra,groups_ok)
    results[clip]={'more_protected_overlap':extra,'connections':groups_ok}
    print(clip,len(extra),extra[:6],[(k,v['detached']) for k,v in groups_ok.items() if v['detached']])
p=json.loads((check/'POUCH_RECHECK.json').read_bytes())
remaining=[(k,v) for pairs in p['actions'].values() for k,v in pairs.items()
           if v['category'] in ('arm_clearance','leg_clearance') and v['volume_overlap']]
assert not remaining,remaining
(check/'CLEARANCE.json').write_text(json.dumps(results,indent=2)+'\n',encoding='utf-8')
