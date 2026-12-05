"""Strict triangle intersections for CrossArms at 40/480 and peak; inspect all sash/pants or hand hits at their most intersecting pose."""
import sys,hashlib,runpy,json
from pathlib import Path
other=sys.argv[-1];sys.argv=sys.argv[:-1]
p=Path(__file__).with_name('audit-lower.py');exec(p.read_text(encoding='utf-8-sig').partition('# Positive controls')[0])
algo=runpy.run_path(str(r/'asset_records/models/3D-VMD-008_v01/runtime-attachment-v01/equipped-walk-v04/check-equipped-crossings.py'));algo['positive_control']()
q=json.loads(Path(other).read_bytes());sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();assert q['packed_sha256']==sha(args.packed)
ids={k:i for i,k in enumerate(names)};pindex={};start=0
for n in nat.nodes:
 if 'mesh' not in n:continue
 pr,=nat.doc['meshes'][n['mesh']]['primitives'];cnt=nat.doc['accessors'][pr['indices']]['count'];pindex[names[len(pindex)]]=ix[start:start+cnt].reshape(-1,3);start+=cnt
cache={};results={}
def evalhit(cl,n,ka,kb):
 key=(cl,n)
 if key not in cache:cache[key]=packed.world(packed.curves(cl),n/(q['sample_count']-1)*q['metrics'][cl]['duration_s'])
 w=cache[key]
 def worldtris(k):
  pi=pindex[k];j=J[pi[0,0],0];mt=w[sk['joints'][j]]@bind[j];return P[pi]@mt[:3,:3].T+mt[:3,3]
 a,b=algo['overlaps'](worldtris(ka),worldtris(kb));return {'clip':cl,'sample':n,'parts':[ka,kb],'strict_surface_crossing_pairs':len(a),'other_contact_triangle_pairs':len(b)}
for cl,rows in q['actions'].items():
 if cl.startswith('CrossArms'):
  for n in [40,240]:
   for side in 'LR':
    ka=f'Hand{side}/palm'
    for kb in names:
     if kb.startswith('Skirt') and 'front short coat panel' in kb:results[f'{cl}@{n} {ka} {kb}']=evalhit(cl,n,ka,kb)
 for key,row in rows.items():
  if row['category'] not in ('sash_thigh','sash_foot','sash_hand_arm','sash_shin') or not row['volume_overlap']:continue
  n=row['max_at'];a,b=key.split(' | ');results[f'{cl}@{n} {key}']=evalhit(cl,n,a,b)
args.output.write_text(json.dumps({'sha256':sha(args.packed),'probes':results},indent=1),encoding='utf8')
