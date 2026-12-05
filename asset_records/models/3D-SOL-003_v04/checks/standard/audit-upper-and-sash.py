import sys
from pathlib import Path
p=Path(__file__).with_name('audit-lower.py');src=p.read_text(encoding='utf-8-sig');lo=src.index('def kind(');hi=src.index('pairs=[',lo)
new="""def issash(i):
 name=names[i].lower();return 'sash' in name or 'linen square knot' in name
def kind(i,j):
 x,y=bones[i],bones[j];sx,sy=issash(i),issash(j)
 arms=('UpperArm','Forearm','Hand');legs=('Thigh','Shin','Foot')
 if sx or sy:
  if sx and sy:return 'sash_internal'
  s,k=(i,j) if sx else (j,i);b=bones[k];name=names[k].lower()
  if b.startswith(arms):return 'sash_hand_arm'
  if b.startswith(legs):return 'sash_'+('foot' if b.startswith('Foot') else 'shin' if b.startswith('Shin') else 'thigh')
  if b.startswith('Skirt'):return 'sash_outerwear'
  if 'belt' in name:return 'sash_anchor_waistbelt'
  return 'sash_other'
 if x.startswith(arms) and y.startswith(arms):
  if x==y:return None
  return 'arm_opposite_arm' if x[-1]!=y[-1] else 'arm_joint_layers_same_side'
 if x.startswith(arms) or y.startswith(arms):
  other=y if x.startswith(arms) else x
  if other in ('Chest','Spine','Neck','Head','HairRoot'):return 'arm_'+other
 return None
"""
src=src[:lo]+new+src[hi:];exec(compile(src,str(p),'exec'))
