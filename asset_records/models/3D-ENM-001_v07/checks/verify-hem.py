"""Verify hem components stay attached and do not deepen protected intersections."""
import json
import sys
from collections import defaultdict
from pathlib import Path

check=Path(sys.argv[1])
read=lambda p:json.loads(p.read_bytes())
baseline=read(check/'BASELINE.json')
current=read(check/'CANDIDATE.json')
pouch=read(check/'POUCH_RECHECK.json')
assert current['sample_count']==baseline['sample_count']==pouch['sample_count']==481
assert len(current['actions'])==len(baseline['actions'])==len(pouch['actions'])==8
assert current['packed_sha256']==pouch['packed_sha256']
def canonical(name):
    group,part=name.split('/',1)
    if part.startswith(('front upper','front inner','front middle hanging','front outside')):
        return f'{group}/front short coat panel {part[-1]}'
    if part.startswith(('front middle hem','front outer hem')):
        return f'{group}/front lower piping {part[-1]}'
    if part.startswith(('rear upper','rear inner','rear middle','rear outside','rear offset')):
        return f'{group}/rear short coat panel {part[-1]}'
    return name
def samples(ranges):
    return {i for a,b in ranges for i in range(a,b+1)}
def group_members(side,part):
    return {n for n in current['parts'] if n.startswith(f'Skirt{side}/{part} ')}
report={}
for clip,cur in current['actions'].items():
    old=baseline['actions'][clip]
    graph=defaultdict(set)
    actual=set()
    reference=set()
    worst=defaultdict(float)
    for pair,v in old.items():
        if v['category']=='protected':
            reference|=samples(v['volume_overlap'])
    for pair,v in cur.items():
        names=pair.split(' | ')
        if v['category']=='panel_layers' and v['volume_overlap']==[[0,480]]:
            x,y=names
            graph[x].add(y)
            graph[y].add(x)
        if v['category']!='protected' or not v['volume_overlap']:
            continue
        key=' | '.join(sorted(map(canonical,names)))
        expected=old.get(key,{'volume_overlap':[],'max_penetration_BB':0})
        touched=samples(v['volume_overlap'])
        assert touched<=samples(expected['volume_overlap']),(clip,pair)
        assert v['max_penetration_BB']<=expected['max_penetration_BB']+.001,(clip,pair)
        actual.update(touched)
        worst[key]=max(worst[key],v['max_penetration_BB'])
    networks={}
    for side in ('L','R'):
        for part in ('front','rear'):
            expected=group_members(side,part)
            root=f'Skirt{side}/{part} short coat panel {side}'
            connected={root}
            pending=[root]
            while pending:
                peers=(graph[pending.pop()] & expected)-connected
                connected.update(peers)
                pending.extend(peers)
            assert expected<=connected,(clip,root,expected-connected)
            seat=set()
            for pair,v in cur.items():
                if v['category']=='waist_contact' and (set(pair.split(' | ')) & connected):
                    seat|=samples(v['contact'])
            assert len(seat)==481,(clip,root,len(seat))
            networks[f'{part}_{side}']={'seated_panels':len(connected),'waist_contact_sample_points':len(seat)}
    report[clip]={'networks':networks,'old_protected_contact_sample_points':len(reference),
                  'new_protected_contact_sample_points':len(actual),'max_protected_depth_bb':max(worst.values(),default=0)}
    print(clip, len(reference), len(actual))
assert not [(clip,k) for clip,pairs in pouch['actions'].items() for k,v in pairs.items()
            if v['category'] in ('arm_clearance','leg_clearance') and v['volume_overlap']]
(check/'HEM_CLEARANCE.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
