import collections,json,sys
from pathlib import Path
base,new,bh,nh,out=map(Path,sys.argv[1:]);a,b,g,h=[json.loads(x.read_bytes()) for x in [base,new,bh,nh]]
assert a['packed_sha256']==g['packed_sha256'] and b['packed_sha256']==h['packed_sha256'];n=b['sample_count'];assert n==h['sample_count']==481
def active(v,t):return any(lo<=t<=hi for lo,hi in v['volume_overlap'])
def evaluate(table,t,root):
 graph=collections.defaultdict(set)
 for key,v in table.items():
  if not active(v,t):continue
  a,b=key.split(' | ',1)
  graph[a].add(b);graph[b].add(a)
 seen=set(root);queue=list(root)
 while queue:
  for r in graph[queue.pop()]-seen:seen.add(r);queue.append(r)
 return seen
def parts(l,prefix):return [s for s in l['parts'] if s.startswith(prefix)]
def clip_pairs(x,*kind):return {k:v for k,v in x.items() if v.get('category') in kind and v['volume_overlap']}
result={}
for clip,table in b['actions'].items():
 hd=h['actions'][clip];prev=a['actions'][clip]
 head_parts=parts(b,'Head/');hair_parts=parts(h,'HairRoot/')
 face_detached=collections.defaultdict(list);hair_detached=collections.defaultdict(list)
 neck_ok=0
 for t in range(n):
  x=evaluate(table,t,['Head/sculpted face'])
  y=evaluate(clip_pairs(hd,'hair_hair','hair_scalp_underlay'),t,head_parts)
  for part in set(head_parts)-x:face_detached[part].append(t)
  for part in set(hair_parts)-y:hair_detached[part].append(t)
  neck_ok+=any(p.startswith('Neck/') for p in x)
 hits=clip_pairs(hd,'hair_face_feature','hair_arm','hair_neck','hair_body')
 body=clip_pairs(table,'head_body');pbody=clip_pairs(prev,'head_body')
 result[clip]={'body_previous_or_new':{'old':pbody,'new':body},'protected_hair_contacts':hits,'head_parts_without_volume_link':face_detached,'hair_parts_without_volume_link':hair_detached,'neck_attached_samples':neck_ok,'head_parts':len(head_parts),'hair_parts':len(hair_parts)}
assert all(not r['protected_hair_contacts'] and not r['head_parts_without_volume_link'] and not r['hair_parts_without_volume_link'] and r['neck_attached_samples']==n for r in result.values()),[k for k,r in result.items() if r['protected_hair_contacts'] or r['head_parts_without_volume_link'] or r['hair_parts_without_volume_link'] or r['neck_attached_samples']!=n]
out.write_text(json.dumps({'base':a['packed_sha256'],'candidate':b['packed_sha256'],'samples_each':n,'result':result},indent=2),encoding='utf8')
print([(clip,len(r['body_previous_or_new']['old']),len(r['body_previous_or_new']['new']),r['neck_attached_samples']) for clip,r in result.items()])
