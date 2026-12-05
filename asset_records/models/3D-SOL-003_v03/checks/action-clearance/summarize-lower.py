"""Consolidate observed data without collapsing fabric joins into gameplay collision success."""
import json,sys,hashlib
from pathlib import Path
p=Path(sys.argv[1]); get=lambda n:json.loads((p/n).read_bytes())
H=lambda n:hashlib.sha256((p/n).read_bytes()).hexdigest()
y=get('FINAL.json');x=get('BASELINE.json');m=get('MODERATE_baseline.json')
z=get('DIFF_FINAL.json');zm=get('DIFF_FINAL_MODERATE.json');shoe=get('FINAL_SHOES.json');hips=get('FINAL_PELVIS.json')
assert y['packed_sha256']==shoe['packed_sha256']==z['candidate_runtime']==zm['candidate_runtime']==hips['packed_sha256']
assert set(y['actions'])==set(z['actions'])|set(zm['actions']) and not (z['actions'].keys()&zm['actions'].keys())
kinds=['arm_lower_body','opposite_legs','opposite_coat_halves','coat_over_leg_other_side','thigh_boot','same_shin_boot','coat_over_leg_same_side','same_knee_layers','waist_coat_or_hip_root']
cl={}
for name,row in (z['actions']|zm['actions']).items():
 pairs=row['categories']
 cl[name]={k:{'v02_positive_pairs':pairs.get(k,{}).get('existing_positive_pairs',0),'v03_positive_pairs':pairs.get(k,{}).get('new_positive_pairs',0),'number_of_component_pairs_with_added_samples':len(pairs.get(k,{}).get('added_sampled_part_pairs',{}))} for k in kinds}
 for k in ('arm_lower_body','opposite_legs','opposite_coat_halves','coat_over_leg_other_side','thigh_boot'):
  assert cl[name][k]['number_of_component_pairs_with_added_samples']==0
 assert not any((z|{})['detached_from_every_tested_neighbor'].get(name,{}))
 for r in (z if name in z['actions'] else zm)['same_bone_attachment'][name].values():assert not r['not_connected_on_same_bone']
for r in shoe['feet'].values():assert not r['not_reachable_from_sole']
assert not hips['hips']['Hips']['not_reachable_from_hip_lining']
data={'final_runtime_sha256':y['packed_sha256'],'reference_eight_standard_clips_sha256':x['packed_sha256'],'reference_added_moderate_clip_sha256':m['packed_sha256'],'sampled_clips':len(cl),'samples_per_clip':y['sample_count'],'candidate_pairs_per_sample':y['checked_pairs_per_sample'],'candidate_part_pair_timepoints':len(cl)*y['sample_count']*y['checked_pairs_per_sample'],'unit':'depth in BB; 1 GLB unit = 16 BB in the art fixture. Gameplay scale/collision unapproved.','verified_solid_parts':len(y['parts']),'control_count':len(x['parts']),'digest':{n:H(n) for n in ['BASELINE.json','MODERATE_baseline.json','FINAL.json','DIFF_FINAL.json','DIFF_FINAL_MODERATE.json','FINAL_SHOES.json','FINAL_PELVIS.json']},'standard_control':'8 v02 original clips compared only to the corresponding v03 clips at identical normalized times.','pose_control':'ModerateIdleDraft compared to same clip with old clothes and old footwear.','class_notes':'opposite_legs covers both legs across thigh, shin and shoes; waist_coat_or_hip_root includes torso-attached garments and trouser underlayer. Counts of overlapping component pairs depend on how many facets the art uses, and do not measure visible area.','actions':cl}
(p/'LOWER_TECH_SUMMARY.json').write_text(json.dumps(data,indent=2)+'\n',encoding='utf-8');print(data['final_runtime_sha256'],data['candidate_part_pair_timepoints'])

