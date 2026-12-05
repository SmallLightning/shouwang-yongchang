"""Use rendered surface triangle intersections to spot-check physical positive volume overlaps.
This is separate from the exhaustive cuboid SAT test. A triangle entirely contained in an
overlap is not a transverse surface crossing in the project's test.
"""
from pathlib import Path
import sys,json
exec(Path(__file__).with_name('audit-lower.py').read_text(encoding='utf-8-sig').partition('# Positive controls')[0])
tri=runpy.run_path(str(r/'asset_records/models/3D-VMD-008_v01/runtime-attachment-v01/equipped-walk-v04/check-equipped-crossings.py'))
tri['positive_control']()
ps={};start=0
for i,n in enumerate(nat.nodes):
 if 'mesh' not in n:continue
 pr,=nat.doc['meshes'][n['mesh']]['primitives'];cnt=nat.doc['accessors'][pr['indices']]['count'];pi=ix[start:start+cnt].reshape(-1,3);j=len(ps);ps[names[j]]=pi;start+=cnt
assert start==len(ix)
cases=[('CrossArms',40/480,'HandL/palm','SkirtL/front short coat panel L'),('CrossArms',40/480,'HandR/palm','SkirtR/front short coat panel R'),('Walk',.5,'FootL/thick rough sole L','FootR/thick rough sole R'),('DeepBend',.5,'HandL/palm','SkirtL/front short coat panel L'),('Idle',.5,'HandR/palm','SkirtR/front short coat panel R')]
out={}
for clip,t,n,m in cases:
 w=packed.world(packed.curves(clip),t)
 def placed(n):
  pi=ps[n];k=J[pi[0,0],0];j=sk['joints'][k];ww=w[j]@bind[k]
  return P[pi]@ww[:3,:3].T+ww[:3,3]
 proper,edge=tri['overlaps'](placed(n),placed(m))
 out[f'{clip}_{t:.6f}_{n}_{m}']={'clip':clip,'time':t,'pair':[n,m],'transverse_triangle_pairs':len(proper),'contact_triangle_pairs_remaining':len(edge)}
assert any(q['transverse_triangle_pairs'] for q in out.values() if q['clip']=='CrossArms')
assert all(not q['transverse_triangle_pairs'] for q in out.values() if q['clip']!='CrossArms')
args.output.write_text(json.dumps({'packed_sha256':hashlib.sha256(args.packed.read_bytes()).hexdigest(),'selected_only':out},indent=2)+'\n');print({k:v['transverse_triangle_pairs'] for k,v in out.items()})

