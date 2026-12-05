import sys,json,hashlib,runpy
from pathlib import Path
from PIL import Image
import numpy as np
repo,root=map(Path,sys.argv[1:3]);r=repo/'asset_records/models'
fn=runpy.run_path(str(r/'3D-ENM-004_v01/appearance-v14-review/fit-coat-motion.py'));read,A=fn['glb'],fn['accessor']
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def source(p): return json.loads((p/'assembly/model.bbmodel').read_bytes())
def runtime(p): return read(p/'assembly/character.glb')
def joint(p): return [p['nodes'][i]['name'] for i in p['skins'][0]['joints']]
def channels(d,b):
 out={}
 for a in d['animations']:
  row={}
  for c in a['channels']:
   k=c['target'];sam=a['samplers'][c['sampler']]
   row[d['nodes'][k['node']]['name']+'/'+k['path']]=[A(d,b,sam[z]) for z in ('input','output')]
  out[a['name']]=row
 return out
out={}
for role,side in [('002','L'),('002','R'),('003','R')]:
 ref=r/('3D-SOL-002_v01' if role=='002' else '3D-SOL-003_v08'); src=source(ref);d,b=runtime(ref);ns=joint(d);animations=channels(d,b);assert len(ns)==27
 rest=np.asarray(Image.open(ref/'assembly/atlas.png').convert('RGBA'));tab=None
 for label in ('tab','attached'):
  p=root/f'approved-test-{role}-{side}-{label}';bb=source(p);n,g=runtime(p)
  assert bb['elements'][:len(src['elements'])]==src['elements'] and bb['animations']==src['animations']
  if label=='tab':tab=bb['elements'][len(src['elements']):];assert len(tab)==7
  else:assert [e for e in bb['elements'] if e['name'].startswith('SOL004 tab ')]==tab
  assert joint(n)==ns
  for m,q in [(d,b),(n,g)]:assert len(m['skins'])==len(m['meshes'])==len(m['images'])==1
  assert np.array_equal(A(d,b,d['skins'][0]['inverseBindMatrices']),A(n,g,n['skins'][0]['inverseBindMatrices']))
  nsrc=channels(n,g);assert nsrc.keys()==animations.keys()
  for clip,tracks in animations.items():
   assert tracks.keys()==nsrc[clip].keys()
   for k,(t,v) in tracks.items():
    t2,v2=nsrc[clip][k]
    np.testing.assert_allclose(t,t2,rtol=0,atol=1e-7)
    if k.endswith('/rotation'):v2=v2*np.where((v*v2).sum(1,keepdims=True)>0,1,-1)
    np.testing.assert_allclose(v,v2,rtol=0,atol=5e-7)
  other=np.asarray(Image.open(p/'assembly/atlas.png').convert('RGBA'))
  mask=np.ones(rest.shape[:2],bool);mask[4:68,151:215]=False
  assert np.array_equal(rest[mask],other[mask])
  if label=='attached':assert np.array_equal(other,np.asarray(Image.open(root/f'approved-test-{role}-{side}-tab/assembly/atlas.png').convert('RGBA')))
  out[f'{role}-{side}-{label}']=dict(body=ref.name,runtime=sha(p/'assembly/character.glb'),edit=sha(p/'assembly/model.bbmodel'),preserved_bones=len(ns),animation_channels={k:len(v) for k,v in animations.items()},base_parts=len(src['elements']),fitted_parts=len(bb['elements'])-len(src['elements']),unchanged_base_atlas_region=True)
(root/'LOCK_STRUCTURE.json').write_text(json.dumps(out,indent=2),encoding='utf8')
print({k:(v['fitted_parts'],len(v['animation_channels'])) for k,v in out.items()})
