"""Map the new visible subdivisions to their original source envelopes."""
import json,sys
from pathlib import Path

f=Path(sys.argv[1]); a,b=[json.loads((f/f'{n}.json').read_bytes()) for n in ('BASELINE','CANDIDATE')]
names={
 'dark wide thigh':('knee front central pleat','knee inner short pleat','knee outer billow',
                    'knee rear diagonal volume','lower trouser gathering'),
 'worn hem cuff':('trouser cuff binding',),
 'shin front rolled cloth':('shin wrap high turn','shin wrap middle turn','shin wrap low turn','shin wrap end fold'),
}
alias={child:parent for parent,group in names.items() for child in group}
def canonical(x):
    bone,part=x.split('/',1)
    key=part[:-2]
    return f'{bone}/{alias[key]}{part[-2:]}' if key in alias and part.endswith((' L',' R')) else x
def samples(x):
    return {i for lo,hi in x for i in range(lo,hi+1)}
result={}
for clip,pairs in b['actions'].items():
    old=a['actions'][clip]
    changes=[]
    for pair,v in pairs.items():
        if v['category']!='protected' or not v['volume_overlap']:continue
        k=' | '.join(sorted(canonical(x) for x in pair.split(' | ')))
        reference=old.get(k,{'volume_overlap':[],'max_penetration_BB':0})
        extra=len(samples(v['volume_overlap'])-samples(reference['volume_overlap']))
        deeper=v['max_penetration_BB']-reference['max_penetration_BB']
        if extra or deeper>.001:
            changes.append((pair,extra,round(deeper,5)))
    result[clip]=changes
    print(clip,len(changes),changes[:10])
(f/'REGRESSION.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
