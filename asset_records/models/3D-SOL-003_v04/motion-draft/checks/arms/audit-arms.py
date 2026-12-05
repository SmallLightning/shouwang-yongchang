"""Tests actual glTF exported poses against measured oriented solid meshes."""
from pathlib import Path
import sys, json,itertools,collections
root,stage,src,out=map(Path,sys.argv[1:5]);clip=sys.argv[5]
tool=root/'asset_records/models/3D-SOL-003_v03/checks/action-clearance/audit-lower.py'
code=tool.read_text(encoding='utf8')
sys.argv=[str(tool),str(root),str(stage/'native/character.glb'),str(stage/'assembly/character.glb'),str(out),'--clip',clip]
exec(code[:code.index('# Positive controls')])
def cls(i,j):
 x,y=bones[i],bones[j];arm=lambda n:n.startswith(('Hand','Forearm','UpperArm'))
 if x==y or not (arm(x) or arm(y)):return None
 if arm(x) and arm(y):
  if x[-1]==y[-1]:return 'own_arm_join'
  return 'opposite_arms'
 n=x if arm(x) else y
 if any(k.startswith(('Foot','Shin','Thigh','Skirt','Hips')) for k in (x,y)):return 'arms_lower'
 if n.startswith('UpperArm'):return 'upper_arm_shoulder_or_torso'
 return 'distal_arm_upper_body'
pairs=[(i,j,cls(i,j)) for i,j in itertools.combinations(range(len(names)),2) if cls(i,j)]
line=code[code.index('# Positive controls'):]
line=line.replace("if cat(bones[i]) in ('Thigh','Shin','Skirt','Foot') and not np.all(connect[:,i])","if False")
exec(line)
clip=args.clip[0];raw=json.loads(args.output.read_bytes());actual=packed.curves(clip)
pts={}
for q in np.linspace(0,1,481):
 world=packed.world(actual,q)
 for n in ['HandL','HandR','ForearmL','ForearmR','UpperArmL','UpperArmR']:
  pts.setdefault(n,[]).append((world[packed.ids[n]][:3,3]*16).tolist())
aa=raw['actions'][clip]
hit={k:v for k,v in aa.items() if v['volume_overlap']}
raw['category_positive']=dict(collections.Counter(x['category'] for x in hit.values()))
raw['wrist_motion']={}
for n,p in pts.items():
 p=np.array(p);raw['wrist_motion'][n]={'peak_BB':p[240].tolist(),'neutral_BB':p[0].tolist(),'at_quarters_BB':p[[0,120,240,360,480]].tolist(),'max_step_BB':np.linalg.norm(np.diff(p,axis=0),axis=1).max(),'final_matches_start':bool(np.allclose(p[0],p[-1]))}
raw['peak_palm_centers']={names[i]:(CC[240,i]*16).tolist() for i in range(len(names)) if names[i].endswith('/palm')}
args.output.write_text(json.dumps(raw,indent=1),encoding='utf8')
print(raw['category_positive'],raw['peak_palm_centers'])
if len(sys.argv)>100:pass
