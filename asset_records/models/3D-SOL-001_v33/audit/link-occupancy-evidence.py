"""Link pre-color and final action sweeps with the independently measured geometric/UV equivalence."""
from pathlib import Path
import sys,json,hashlib
prior,final,occ,eyes,dst=map(Path,sys.argv[1:])
a,b,c,d=(json.loads(p.read_bytes()) for p in (prior,final,occ,eyes))
assert c['reference_sha256']==a['runtime_sha256'] and c['runtime_sha256']==b['runtime_sha256']
assert a['reference_sha256']==b['reference_sha256']
assert len(a['actions'])==len(b['actions'])==7 and a['actions']==b['actions']
assert all(t['changed_pixels']==0 for item in d.values() for t in item['boxes'].values())
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
dst.write_text(json.dumps(dict(baseline_v32=a['reference_sha256'],precolor_glb=a['runtime_sha256'],colored_glb=b['runtime_sha256'],prior_action_sweep_sha256=sha(prior),final_action_sweep_sha256=sha(final),geometry_equivalence_evidence_sha256=sha(occ),actual_final_roi_measurement_sha256=sha(eyes),complete_per_pair_interval_data_equal=True,clips=sorted(a['actions']),sample_times_per_clip=b['samples_per_clip'],mesh_pairs_per_sample=b['pairs_per_clip'],total_pair_time_checks_per_model=len(b['actions'])*b['pairs_per_clip']*b['samples_per_clip'],eyes_roi_count=sum(len(v['boxes']) for v in d.values()),eye_roi_changed_pixels_total=0),indent=2)+'\n')