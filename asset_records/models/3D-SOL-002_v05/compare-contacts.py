from pathlib import Path
import sys,json
w,base=map(Path,sys.argv[1:])
a=json.loads(base.read_bytes())['actions']['Walk']
ignored={'same_bone_attachment','same_knee_layers','same_shin_boot'}
def pairs(steps):
 return {name:p for name,p in steps.items() if p['category'] not in ignored and p['volume_overlap']}
def sample(p):
 return {i for start,end in p.get('volume_overlap',[]) for i in range(start,end+1)}
original=pairs(a)
for label in ('legs','full','fixed-thigh'):
 motions=json.loads((w/label/'WALK_CONTACTS.json').read_bytes())['actions']['Walk']
 candidate=pairs(motions)
 print(label,len(original),len(candidate),[(k,p['max_penetration_BB'],len(sample(p))) for k,p in candidate.items() if k not in original])
 for c in sorted({x['category'] for x in candidate.values()}):
  old=[p for p in original.values() if p['category']==c]
  new=[p for p in candidate.values() if p['category']==c]
  print(c,len(old),len(new),max((p['max_penetration_BB'] for p in old),default=0),max((p['max_penetration_BB'] for p in new),default=0))