from pathlib import Path
import sys,json
import numpy as np
src,dst,out=map(Path,sys.argv[1:4]);x,y=[json.loads(i.read_bytes()) for i in (src,dst)];N=x['sample_count'];assert N==y['sample_count'];res={}
def mask(row):
 a=np.zeros(N,bool)
 if row:
  for i,j in row['volume_overlap']:a[i:j+1]=True
 return a
for cl,rows in y['actions'].items():
 oc=cl if cl in x['actions'] else 'CrossArms' if cl=='CrossArmsDressedDraft' else None
 if oc is None:continue
 old=x['actions'][oc];details={}
 for k in set(rows)|set(old):
  cat=(rows.get(k) or old.get(k))['category'];q=details.setdefault(cat,{'old_pairs':0,'new_pairs':0,'added_frames_across_pairs':0,'removed_frames_across_pairs':0,'added_pairs_or_times':[],'live_pairs':[]})
  a,b=mask(old.get(k)),mask(rows.get(k));q['old_pairs']+=int(a.any());q['new_pairs']+=int(b.any());q['added_frames_across_pairs']+=int(np.sum(b&~a));q['removed_frames_across_pairs']+=int(np.sum(a&~b))
  if (b&~a).any():q['added_pairs_or_times'].append([k,int(np.sum(b&~a)),rows[k]['max_penetration_BB']])
  if b.any():q['live_pairs'].append([k,int(b.sum()),rows[k]['max_penetration_BB']])
 for q in details.values():
  q['added_pairs_or_times'].sort();q['live_pairs'].sort()
 res[cl]=details
out.write_text(json.dumps({'old':x['packed_sha256'],'new':y['packed_sha256'],'results':res},indent=1)+'\n',encoding='utf8')
