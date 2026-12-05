from pathlib import Path
import json,sys,collections
base,new,out=map(Path,sys.argv[1:4]);a,b=[json.loads(p.read_bytes()) for p in (base,new)]
target={n for n in b['parts'] if n.startswith('HairRoot/')};bad={};attachments={}
def volumes(clip,roles):
 return {k:v for k,v in clip.items() if v['category'] in roles and v['volume_overlap']}
for clip, pairs in b['actions'].items():
 bounds=volumes(pairs,['hair_face_feature','hair_arm','hair_neck','hair_body'])
 bad[clip]=dict(baseline=volumes(a['actions'][clip],['hair_face_feature','hair_arm','hair_neck','hair_body']),candidate=bounds)
 overlaps=volumes(pairs,['hair_hair','hair_scalp_underlay'])
 result=collections.defaultdict(list)
 for t in range(b['sample_count']):
  graph=collections.defaultdict(set)
  for k,v in overlaps.items():
   if not any(lo<=t<=hi for lo,hi in v['volume_overlap']):continue
   x,y=k.split(' | ',1);graph[x].add(y);graph[y].add(x)
  connected={n for n in graph if n.startswith('Head/')};pending=list(connected)
  while pending:
   k=pending.pop()
   for q in graph[k]-connected:connected.add(q);pending.append(q)
  for n in target-connected:result[n].append(t)
 attachments[clip]=result
r=dict(base=a['packed_sha256'],candidate=b['packed_sha256'],protected=bad,attachment_missing_samples=attachments,poses=b['metrics'],hair_solids=len(target),samples=b['sample_count'],tests_per_sample=b['checked_pairs_per_sample'])
out.write_text(json.dumps(r,indent=2),encoding='utf-8')
print('Hair solids',len(target),'detached', {q:len(t) for q,t in attachments['Idle'].items()}, 'forbidden test pair hits by clip', {k:len(v['candidate']) for k,v in bad.items()})
