"""Compare real occupied-volume intervals, plus attachment chains to the same limb's base pieces.
Usage: compare-lower.py reference-audit candidate-audit summary [--compare-clip {old}:{new}] [--only-changed ...].
"""
from pathlib import Path
import numpy as np,sys,json,hashlib,argparse
from collections import defaultdict,Counter
P=argparse.ArgumentParser();P.add_argument('old',type=Path);P.add_argument('new',type=Path);P.add_argument('out',type=Path);P.add_argument('--clip',action='append');args=P.parse_args()
x,y=[json.loads(p.read_bytes()) for p in [args.old,args.new]]
N=y['sample_count'];assert N==x['sample_count']
clips=[(c,c) for c in y['actions'] if c in x['actions']] if not args.clip else [tuple(k.split(':')) for k in args.clip]
assert clips
pnames=set(y['parts']);changes={};all_anchors={};allfloat={}
def decode(z):
 m=np.zeros(N,dtype=bool)
 for i,j in z:m[i:j+1]=True
 return m
def enc(v):
 a=np.diff(np.r_[False,v,False].astype(int));return list(map(list,zip(np.nonzero(a==1)[0].tolist(),(np.nonzero(a==-1)[0]-1).tolist())))
heads={'Thigh':['dark wide thigh'],'Shin':['tapered shin'],'Skirt':['front short coat panel','rear short coat panel'],'Foot':['thick rough sole']}
for ref,cl in clips:
 prev=x['actions'][ref];now=y['actions'][cl];categories={};arm_cluster=defaultdict(lambda:[np.zeros(N,dtype=bool),np.zeros(N,dtype=bool)]);anchor={}
 for key in sorted(set(prev)|set(now)):
  cat=(now.get(key,prev.get(key)))['category']
  row=categories.setdefault(cat,{'existing_positive_pairs':0,'new_positive_pairs':0,'added_sampled_part_pairs':{},'removed_sampled_part_pairs':{}})
  old=decode(prev.get(key,{}).get('volume_overlap',[]));new=decode(now.get(key,{}).get('volume_overlap',[]))
  row['existing_positive_pairs']+=int(old.any());row['new_positive_pairs']+=int(new.any())
  if np.any(new&~old):row['added_sampled_part_pairs'][key]={'new_only':enc(new&~old),'peak_candidate_BB':now[key]['max_penetration_BB']}
  if np.any(old&~new):row['removed_sampled_part_pairs'][key]=enc(old&~new)
  if cat=='arm_lower_body':
   n,m=key.split(' | ');parts=sorted((n,m),key=lambda s:0 if s.startswith(('Hand','Forearm','UpperArm')) else 1);cluster=parts[0]+' | '+parts[1].split('/')[0]
   arm_cluster[cluster][0]|=old;arm_cluster[cluster][1]|=new
 # Prove same-bone decoration chains stay joined to a primary piece. Ignore chance touches with an opposite limb or hand.
 for side in 'LR':
  for role,anchors in heads.items():
   bone=role+side;pieces={n for n in pnames if n.startswith(bone+'/')};start={bone+'/'+a+' '+side for a in anchors};assert start <= pieces
   graph=defaultdict(set)
   for key,val in now.items():
    aa,bb=key.split(' | ')
    if aa in pieces and bb in pieces and val['contact']==[[0,N-1]]:graph[aa].add(bb);graph[bb].add(aa)
   connected=set(start);todo=list(start)
   while todo:
    n=todo.pop()
    for b in graph[n]-connected:connected.add(b);todo.append(b)
   anchor[bone]={'anchor':sorted(start),'full_clip_connected_to_any_anchor':sorted(connected),'not_connected_on_same_bone':sorted(pieces-connected)}
 all_anchors[cl]=anchor;allfloat[cl]=y['metrics'][cl]['detached_from_any_tested_part']
 changes[cl]={'reference_clip':ref,'categories':categories,'arm_by_body_region':{k:{'before':enc(u),'after':enc(v),'additional':enc(v&~u),'removed':enc(u&~v)} for k,(u,v) in arm_cluster.items()}}
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
data={'old_audit_sha256':sha(args.old),'new_audit_sha256':sha(args.new),'reference_runtime':x['packed_sha256'],'candidate_runtime':y['packed_sha256'],'pairs_per_new_sample':y['checked_pairs_per_sample'],'samples_per_clip':N,'classes':'same_bone_attachment, waist_coat_or_hip_root, coat_over_leg_same_side, same_knee_layers, same_shin_boot describe likely garment overlaps; cross-side legs/boots are distinct; arm_lower_body includes all sleeve/wrist/hand interaction with hips/coat/leg/boot. Additional pairs and phases are shown without substituting a screen-space visibility judgement.','actions':changes,'same_bone_attachment':all_anchors,'detached_from_every_tested_neighbor':allfloat}
args.out.write_text(json.dumps(data,indent=1)+'\n',encoding='utf-8')
for cl,entry in changes.items():
 print(cl,{k:r['new_positive_pairs'] for k,r in entry['categories'].items() if r['new_positive_pairs'] and k in ('opposite_legs','opposite_coat_halves','coat_over_leg_other_side','thigh_boot','arm_lower_body','other_body')}, 'detached decorative pieces',{k:[bone.split('/')[1] for bone in z['not_connected_on_same_bone']] for k,z in all_anchors[cl].items() if z['not_connected_on_same_bone']})

