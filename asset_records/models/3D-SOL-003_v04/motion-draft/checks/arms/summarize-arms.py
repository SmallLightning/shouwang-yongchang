from pathlib import Path
import sys,json,hashlib
import numpy as np
root,res,final,orig=map(Path,sys.argv[1:]);sh=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
data=[json.loads((res/(s+'.json')).read_bytes()) for s in ('CrossArms','CrossArmsDressedDraft')]
a,b=data
dd=lambda d:{s:q for s,q in next(iter(d['actions'].values())).items() if q['volume_overlap']}
old,new=map(dd,data);assert not (new.keys()-old.keys())
sm={}
for n in ['own_arm_join','upper_arm_shoulder_or_torso','arms_lower','opposite_arms','distal_arm_upper_body']:
 sm[n]={}
 for title,raw in [('template',old),('candidate',new)]:
  ds=[v['max_penetration_BB'] for v in raw.values() if v['category']==n];sm[n][title]={'pairs':len(ds),'max_depth_BB':max(ds,default=0)}
def m(t):return {k for f,l in t for k in range(f,l+1)}
tj=[p for p in new if m(new[p]['volume_overlap'])-m(old[p]['volume_overlap'])];greater=[(p,old[p]['max_penetration_BB'],new[p]['max_penetration_BB']) for p in new if new[p]['max_penetration_BB']-old[p]['max_penetration_BB']>.001]
s1=json.loads((final/'assembly/model.bbmodel').read_bytes());s0=json.loads((orig/'assembly/model.bbmodel').read_bytes());assert s0['animations']==s1['animations'][:9];reg=json.loads((root/'asset_records/standards/ASSET-BASE-001-R1/templates/core-rig.bbmodel').read_bytes())
def clip(d,n):return next(a for a in d['animations'] if a['name']==n)
assert clip(reg,'CrossArms')==clip(s1,'CrossArms');assert len(clip(s1,'CrossArmsDressedDraft')['animators'])==4
js={'actual_packed_sha256':sh(final/'assembly/character.glb'),'actual_native_sha256':sh(final/'native/character.glb'),'actual_editable_sha256':sh(final/'assembly/model.bbmodel'),
'baseline_and_candidate_part_count':len(b['parts']),'tested_segment':'1.0 second inclusive, 481 poses each','pairs_each_pose':b['checked_pairs_per_sample'],'categories':sm,'new_colliding_pairs':sorted(new.keys()-old.keys()),'existing_pairs_at_additional_phases':tj,'existing_pairs_with_increased_maximum_depth_BB':sorted(greater,key=lambda t:-t[2]+t[1]),'template_wrist':a['wrist_motion'],'candidate_wrist':b['wrist_motion'],'palm_centers_BB':{'template':a['peak_palm_centers'],'candidate':b['peak_palm_centers']},'nine_existing_clips_same_as_v03':True,'public_crossarms_same_as_team_core_template':True,'amended_bones':['UpperArmL','UpperArmR','ForearmL','ForearmR'],'candidate_hold_seconds':[.43,.57]}
assert js['actual_packed_sha256']==a['packed_sha256']==b['packed_sha256']
(res/'ARM_SUMMARY.json').write_text(json.dumps(js,indent=2),encoding='utf8');print(js['actual_packed_sha256'],js['pairs_each_pose'],len(b['parts']),len(tj),len(greater),sorted(greater,key=lambda t:-t[2]+t[1])[:2])
