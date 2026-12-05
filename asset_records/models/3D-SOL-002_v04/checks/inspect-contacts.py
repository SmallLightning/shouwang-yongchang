from pathlib import Path
import json,sys,collections
w=Path(sys.argv[1])
base, new=[json.loads((w/n).read_bytes()) for n in ('BASELINE.json','CANDIDATE.json')]
def values(row):return {i for a,b in row.get('volume_overlap',[]) for i in range(a,b+1)}
for pose,b in new['actions'].items():
 a=base['actions'][pose]
 print(pose,collections.Counter(r['category'] for x,r in b.items() if r['volume_overlap']), 'excess')
 for x,r in b.items():
  if r['category'] in ('same_bone_attachment','same_shin_boot','same_knee_layers'): continue
  increase=values(r)-values(a.get(x,{}))
  if increase:print(x,r['category'],len(increase),r['max_penetration_BB'])