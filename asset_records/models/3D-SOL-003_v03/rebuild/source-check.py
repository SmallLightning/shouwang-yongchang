import sys,json,hashlib,struct
from pathlib import Path
base,final,out=map(Path,sys.argv[1:4]);sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def bb(z):return json.loads((z/'assembly/model.bbmodel').read_bytes())
def gl(z):
 p=z/'assembly/character.glb';b=p.read_bytes();h=struct.unpack_from('<3I',b,0);assert b[:4]==b'glTF' and h[1]==2 and h[2]==len(b);n=struct.unpack_from('<I',b,12)[0];return json.loads(b[20:20+n])
def getels(a):return {i['uuid']:i for i in a['elements']}
a,b=bb(base),bb(final);aa,bbg=gl(base),gl(final)
aels,bels=getels(a),getels(b);assert aels.keys()<=bels.keys()
changes=[v['name'] for k,v in bels.items() if k in aels and aels[k]!=v];new=[v['name'] for k,v in bels.items() if k not in aels]
assert a['groups']==b['groups'] and a['animations']==b['animations'][:len(a['animations'])] and len(a['animations'])+1==len(b['animations'])
assert len(bbg['skins'])==1 and len(bbg['skins'][0]['joints'])==len(aa['skins'][0]['joints'])==27
assert len(bbg['meshes'])==len(aa['meshes'])==1 and len(bbg['animations'])==9
s=[a['name'] for a in bbg['animations']];assert s[:8]==[a['name'] for a in aa['animations']] and s[-1]=='ModerateIdleDraft'
def gp(z):return [z['nodes'][k]['name'] for k in z['skins'][0]['joints']]
assert gp(bbg)==gp(aa)
def access(g,p,i):
 b=p.read_bytes();ln=struct.unpack_from('<I',b,12)[0];buf=b[28+ln:];a=g['accessors'][i];v=g['bufferViews'][a['bufferView']];i0=v.get('byteOffset',0)+a.get('byteOffset',0);dim={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4,'MAT4':16}[a['type']];step=dim*{5126:4,5125:4,5123:2,5121:1}[a['componentType']];stride=v.get('byteStride',step);return b''.join(buf[i0+j*stride:i0+j*stride+step] for j in range(a['count']))
def cliphash(g,p,idx):
 a=g['animations'][idx];d=hashlib.sha256()
 for c in a['channels']:
  sam=a['samplers'][c['sampler']];d.update(json.dumps([g['nodes'][c['target']['node']]['name'],c['target']['path'],sam.get('interpolation','LINEAR')]).encode())
  for tag in ('input','output'):d.update(access(g,p,sam[tag]))
 return d.hexdigest()
ac=[cliphash(aa,base/'assembly/character.glb',i) for i in range(8)];bc=[cliphash(bbg,final/'assembly/character.glb',i) for i in range(8)];assert ac==bc
assert access(aa,base/'assembly/character.glb',aa['skins'][0]['inverseBindMatrices'])==access(bbg,final/'assembly/character.glb',bbg['skins'][0]['inverseBindMatrices'])
assert sha(base/'assembly/atlas.png')==sha(final/'assembly/atlas.png')
p=bbg['meshes'][0]['primitives'][0];assert 'JOINTS_0' in p['attributes'] and 'WEIGHTS_0' in p['attributes']
result=dict(base_model=sha(base/'assembly/model.bbmodel'),final_model=sha(final/'assembly/model.bbmodel'),runtime_sha256=sha(final/'assembly/character.glb'),atlas_unchanged_sha256=sha(final/'assembly/atlas.png'),old_elements=len(aels),new_elements=len(bels),edited_old_elements=changes,added_elements=new,unchanged_elements=len(aels)-len(changes),bb_groups_identical=True,skin_order_and_inverse_bind_identical=True,joints=gp(bbg),old_animation_sources_equal=True,old_runtime_time_and_value_sha256=dict(zip(s[:8],ac)),all_clips=s,skin_count=1,mesh_count=1,triangles=int(bbg['accessors'][p['indices']]['count']/3),vertices=bbg['accessors'][p['attributes']['POSITION']]['count'])
out.write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf8');print(list(result)[:17])
