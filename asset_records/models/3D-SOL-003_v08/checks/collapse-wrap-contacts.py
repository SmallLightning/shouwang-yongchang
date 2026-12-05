import sys,json,collections
from pathlib import Path
from itertools import chain
root,b0,b1=map(Path,sys.argv[1:]);load=lambda p:json.loads(p.read_bytes())
data={}
old={x['name']:x for x in load(b0)['elements']};new={x['name']:x for x in load(b1)['elements']}
material_fields=('from','to','origin','rotation')
subdivision={}
for name,n in new.items():
 if ' :: ' not in name and not name.startswith('linen wrap'):continue
 parent=name.split(' :: ')[0];o=old[parent]
 assert n['origin']==o['origin'] and n['rotation']==o['rotation']
 assert all(x>=y-1e-9 for x,y in zip(n['from'],o['from'])) and all(x<=y+1e-9 for x,y in zip(n['to'],o['to']))
 subdivision.setdefault(parent,[]).append(name)
assert len(subdivision)==4 and all(len(v)==11 for v in subdivision.values())
def intervals(tab,filter):
 d=collections.defaultdict(set)
 for nm,e in tab.items():
  if e['category'] not in filter or not e['volume_overlap']:continue
  a,b=nm.split(' | ',1)
  k=' | '.join(sorted((a.split(' :: ')[0],b.split(' :: ')[0])))
  d[k].update(i for x,y in e['volume_overlap'] for i in range(x,y+1))
 return d
filters={'UPPER':{'arm_Chest','arm_Spine','arm_Neck','arm_Head','arm_HairRoot','arm_opposite_arm','arm_joint_layers_same_side','sash_hand_arm'},'LOWER':{'arm_lower_body','opposite_legs','same_shin_boot'}}
for tag,kinds in filters.items():
 a=load(root/('BASE_'+tag+'.json'));b=load(root/('FINAL_'+tag+'.json'));z={}
 for clip,bmap in b['actions'].items():
  x,y=intervals(a['actions'][clip],kinds),intervals(bmap,kinds)
  z[clip]=dict(old_pair_count=len(x),new_pair_count=len(y),additional={k:sorted(v-x.get(k,set())) for k,v in y.items() if v-x.get(k,set())},removed={k:sorted(v-y.get(k,set())) for k,v in x.items() if v-y.get(k,set())})
 data[tag]=dict(base=a['packed_sha256'],final=b['packed_sha256'],samples=b['sample_count'],clips=z)
(root/'FINAL_MOTION.json').write_text(json.dumps(dict(subsets=subdivision,evidence=data),indent=2),encoding='utf8')
print({n:{k:[len(v['additional']),len(v['removed'])] for k,v in q['clips'].items()} for n,q in data.items()})
