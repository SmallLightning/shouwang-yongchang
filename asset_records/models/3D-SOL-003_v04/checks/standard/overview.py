from pathlib import Path
import json,sys,numpy as np
root=Path(sys.argv[1]);tag=sys.argv[2];get=lambda n:json.loads((root/n).read_bytes());ext=get(tag+'_EXTRA.json');dd=get(tag+'_extra_delta.json')['results'];vis=get(tag+'_VIS.json')['records'];old=get('base_VIS.json')['records']
sashes={p for p in ext['parts'] if 'sash' in p.lower() or 'linen square knot' in p};belts={p for p in ext['parts'] if 'belt' in p.lower() and ('main waist' in p or 'belt face' in p)};N=ext['sample_count'];targets={p for p in sashes if 'long tag' in p or 'lower fall' in p or 'short tag' in p or 'folded tip' in p or 'tucked tab' in p}
summary={}
for cl,rows in ext['actions'].items():
 adj={p:{} for p in sashes|belts}
 for k,row in rows.items():
  x,y=k.split(' | ')
  if x not in adj or y not in adj:continue
  m=np.zeros(N,bool)
  for i,j in row['volume_overlap']:m[i:j+1]=True
  adj[x][y]=adj[y][x]=m
 reach={p:np.zeros(N,bool) for p in adj}
 for x in belts:reach[x][:]=True
 for it in range(len(reach)):
  for p in adj:
   for nb,m in adj[p].items():reach[p]|=(reach[nb]&m)
 bad={p:np.flatnonzero(~reach[p]).tolist() for p in sorted(targets) if (~reach[p]).any()};record={}
 for name in ('sash_thigh','sash_shin','sash_foot','sash_hand_arm','arm_Chest','arm_Spine','arm_opposite_arm','sash_outerwear'):
  r=dd[cl].get(name,{});record[name]=[r.get('old_pairs',0),r.get('new_pairs',0),r.get('added_frames_across_pairs',0)]
 vv={nm:[min(t[nm]['visible_fraction'] for t in vis[cl]),max(t[nm]['visible_fraction'] for t in vis[cl]),round(float(vis[cl][6][nm]['lowest_visible_sample_below_hem_BB']),3)] for nm in ('front','threeq')}
 summary[cl]={'strict_positive_connection_to_waist_failed':bad,'pairs_v03_to_this_and_added_times':record,'long_visibility_minmax_fraction_then_below_hem_BB_at_quarter':vv}
 print(cl,'floating',[(k,len(v),v[0],v[-1]) for k,v in bad.items()],'bad', {k:v for k,v in record.items() if v[1] or v[2]},'vis',vv)
out=root/(tag+'_OVERVIEW.json');out.write_text(json.dumps({'model':ext['packed_sha256'],'root_anchors':sorted(belts),'integrity_check':'Positive volume link at a given sample from tags through sash geometry into any of the main waist belt blocks or belt edge. Edge-only tangencies do not count; zero result is not a claim the whole waist is watertight.','records':summary},indent=1),encoding='utf8')
