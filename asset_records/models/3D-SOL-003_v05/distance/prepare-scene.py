"""Stage the controlled scenes. Only the temporary track copy aliases a selected clip to Idle."""
import sys,shutil,hashlib,copy,json,runpy
from pathlib import Path
repo,job,host,slug,base,pose,cloth,both=(*map(Path,sys.argv[1:4]),sys.argv[4],*map(Path,sys.argv[5:9]))
baseclip,poseclip=sys.argv[9:11];pants=Path(sys.argv[11])
stage=host/'SmokeAssets'/slug;stage.mkdir();r=repo/'tasks/TEAM-ASSET-001/B/dora-preview-v01/readability-v01/equipped-v01'
v02=repo/'asset_records/models/3D-SOL-003_v02'; legacy=v02/'assembly/character.glb'
m=json.loads((r/'INPUTS.json').read_bytes());old=host/'SmokeAssets/b-equipped-readability-v01-r2'
fns=runpy.run_path(str(r/'prepare-roles-readability.py'))
fixture,mounts=fns['load_mounts'](repo);fixture.PROPS=dict([mounts[2]]);pack=fixture.fixture
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
inputs={}
def cp(f,rel,h=None):
 if h:assert sha(f)==h,(f,sha(f),h)
 p=stage/rel;p.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(f,p);inputs[str(rel)]=sha(p);assert sha(p)==sha(f)
cp(old/'ground.glb','ground.glb',m['ground_sha256'])
for role,z in m['roles'].items():
 for fn,key in [('actor.glb','actor_sha256'),('held.glb','isolated_sha256'),('equipment_track.lua','track_sha256')]:
  if key in z:cp(old/role/fn,Path(role)/fn,z[key])
role='3D-SOL-003';act=stage/role;record={}
for k,src,clip in [('BASE',base,baseclip),('POSE',pose,poseclip),('CLOTH',cloth,baseclip),('BOTH',both,poseclip),('PANTS',pants,baseclip),('PANTSPOSE',pants,poseclip),('LEGACY',legacy,'Idle')]:
 cp(src,Path(role)/(k.lower()+'.glb'));doc,buf=pack.read_glb(src)
 use=copy.deepcopy(next(a for a in doc['animations'] if a['name']==clip));use['name']='Idle'
 walk=next(a for a in doc['animations'] if a['name']=='Walk');doc['animations']=[use,walk]
 tmp=job/(k+'-alias-track.glb');pack.write_glb(doc,buf,tmp)
 target=act/(k.lower()+'-track.lua');counts=fixture.write_track(tmp,target);record[k]={'sha256':sha(src),'clip':clip,'track_sha256':sha(target),'nodes_sampled':counts};inputs[str(Path(role)/target.name)]=sha(target)
assert record['BASE']['track_sha256']==record['CLOTH']['track_sha256'] and record['POSE']['track_sha256']==record['BOTH']['track_sha256']
orig=(v02/'distance/equipped-sleeve.lua').read_text(encoding='utf8');place=orig[orig.index('local function place('):orig.index('local views=')]
template=(job/'trial-template.lua').read_text(encoding='utf-8-sig')
(job/'scene.lua').write_text(template.replace('__PLACE__',place).replace('__STAGE__',slug).replace('__BASE__',baseclip).replace('__POSE__',poseclip),encoding='utf8')
(job/'STAGE_INPUTS.json').write_text(json.dumps({'variants':record,'fixtures':inputs,'mount_unchanged':m['roles'][role]['mount'],'template_sha256':sha(job/'trial-template.lua'),'renderer_lua_sha256':sha(job/'scene.lua')},indent=2)+'\n',encoding='utf8')

