"""Reference-driven cuboid authoring library. All units are project logical H.
Unknown integration dimensions remain candidate-only in model metadata.
"""
import copy,hashlib,json,math,uuid
from pathlib import Path
import numpy as np
REPO=Path(__file__).resolve().parents[4]
HOUSE=REPO/'asset_records/models/3D-RES-001_v07'
SOURCE=json.loads((HOUSE/'3D-RES-001_v07.bbmodel').read_text(encoding='utf-8'))
PLAN=json.loads((HOUSE/'MODEL_PLAN.json').read_text(encoding='utf-8'))
CONTRACT=json.loads((REPO/'tasks/TEAM-ASSET-001/YC012A_TEAM_CONTRACT.json').read_text(encoding='utf-8'))
ROLES=PLAN['material_roles'];BYNAME={e['name']:e for e in SOURCE['elements'] if e.get('type')=='cube'}
ROLE_NAMES={r:[n for n,v in ROLES.items() if v==r] for r in set(ROLES.values())}
CUSTOM={'cloth':('#D7C9AB','#CCBDA0','#E4D8BB'),'cloth_blue':('#7A7F8D','#717583','#878C98'),'cloth_red':('#975952','#814A45','#B27264'),'rope':('#9A7C52','#826747','#B29366'),'charred':('#4D4844','#3F3B39','#62584F'),'paper':('#D8CEB8','#C6BDA8','#E5DBC4'),'bronze':('#8D7447','#78613C','#A38A58')}
CUSTOM_UV={r:[(i%7)*20,600+(i//7)*20,(i%7)*20+16,600+(i//7)*20+16] for i,r in enumerate(CUSTOM)}
def uid():return str(uuid.uuid4())
def role_template(role,size):
 names=ROLE_NAMES.get(role,ROLE_NAMES['wood']);axis=int(np.argmax(size))
 same=[n for n in names if int(np.argmax(np.array(BYNAME[n]['to'])-BYNAME[n]['from']))==axis]
 return BYNAME[(same or names)[0]]
class Model:
 def __init__(self,asset):
  self.asset=asset;self.folder=REPO/('asset_records/models/'+asset+'_rebuild_candidate');assert not self.folder.exists(), 'Refusing to overwrite an existing candidate; choose a fresh output directory';self.groups=[];self.cubes=[];self.custom={};self.rules=[];self.variant_info=[];self.normalize_static=True
 def group(self,name,origin=(0,0,0)):
  g={'name':name,'uuid':uid(),'origin':[x*16 for x in origin],'rotation':[0,0,0],'export':True,'visibility':True,'children':[]};self.groups.append(g);return g
 def box(self,g,name,lo,hi,role='wood',rot=(0,0,0),pivot=None):
  assert all(b>a for a,b in zip(lo,hi)),(name,lo,hi)
  off=np.array(g['origin'])/16;lo=np.array(lo)+off;hi=np.array(hi)+off;pivot=np.array(pivot if pivot is not None else [0,0,0])+off
  size=np.array(hi)-lo;t=role_template(role,size);e=copy.deepcopy(t);e.update(name=name,uuid=uid(),type='cube',visibility=True,box_uv=False,from_=None)
  e.pop('from_',None);e['from']=[round(x*16,6) for x in lo];e['to']=[round(x*16,6) for x in hi];e['origin']=[round(x*16,6) for x in (pivot if pivot is not None else [0,0,0])];e['rotation']=list(rot)
  if role in CUSTOM:
   for f in e['faces'].values():f['uv']=CUSTOM_UV[role][:]
   self.custom.setdefault(role,(name,'south'))
  self.cubes.append(e);g['children'].append(e['uuid']);return e
 def cube(self,g,name,center,size,role='wood',rot=(0,0,0)):
  return self.box(g,name,[a-b/2 for a,b in zip(center,size)],[a+b/2 for a,b in zip(center,size)],role,rot,center)
 def clone(self,g,original,name=None,offset=(0,0,0),scale=(1,1,1),source_pivot=(0,0,0)):
  e=copy.deepcopy(original);e['uuid']=uid();e['name']=name or original['name']
  assert not any(abs(v)>1e-6 for v in original.get('rotation',[0,0,0])) or np.allclose(scale,[scale[0]]*3),'Nonuniform scaling rotated source needs geometry rebuild'
  for key in ['from','to','origin']:e[key]=[round((e[key][k]-source_pivot[k]*16)*scale[k]+offset[k]*16+g['origin'][k],6) for k in range(3)]
  self.cubes.append(e);g['children'].append(e['uuid']);return e
 def finish(self):
  if self.normalize_static:
   from geometry_checks import vertices
   byid={e['uuid']:e for e in self.cubes};signed={v['variant'] for v in self.variant_info}
   for g in self.groups:
    if g['name'] in signed:continue
    cubes=[byid[u] for u in g['children']];points=np.concatenate([vertices(e) for e in cubes]);low=points.min(0);high=points.max(0);centre=np.array([(low[0]+high[0])/2,low[1],(low[2]+high[2])/2]);shift=np.array(g['origin'])-centre
    for e in cubes:
     for key in ['from','to','origin']:e[key]=[round(x,6) for x in np.array(e[key])+shift]
  self.folder.mkdir(parents=True,exist_ok=True);d=copy.deepcopy(SOURCE);d['name']=self.folder.name;d['model_identifier']=self.folder.name;d['elements']=self.cubes;d['groups']=[{k:v for k,v in g.items() if k!='children'} for g in self.groups];d['outliner']=[{'uuid':g['uuid'],'isOpen':True,'children':g['children']} for g in self.groups];d['textures'][0]['name']=self.asset+'_albedo.png';d['textures'][0]['path']=''
  (self.folder/(self.folder.name+'.bbmodel')).write_text(json.dumps(d,separators=(',',':')),encoding='utf-8')
  import shutil
  shutil.copy2(HOUSE/'albedo.png',self.folder/'albedo.png')
  manifest=json.loads((REPO/'asset_records/images/TEAM-ASSET-001-C_REFERENCES_v01/MANIFEST.json').read_text(encoding='utf-8'))
  jobs=[j for j in manifest['jobs'] if j['asset_id']==self.asset]
  for i,j in enumerate(jobs):
   path=REPO/'asset_records/images/TEAM-ASSET-001-C_REFERENCES_v01'/j['output'].replace('\\','/');prompt=REPO/'asset_records/images/TEAM-ASSET-001-C_REFERENCES_v01'/j['prompt'].replace('\\','/')
   shutil.copy2(path,self.folder/f'REFERENCE_{i+1:02}.png');shutil.copy2(prompt,self.folder/f'REFERENCE_{i+1:02}_PROMPT.txt')
  paint=[];grids=[]
  for role,(name,face) in self.custom.items():
   base,shadow,light=CUSTOM[role];rows=[]
   for y in range(16):rows.append(''.join('l' if (x,y) in [(2,2),(3,2),(11,10)] else 's' if (x,y) in [(9,5),(10,5),(3,12),(4,12)] else 'b' for x in range(16)))
   pal={'b':base,'s':shadow,'l':light};paint.append({'target':name,'faces':[face],'ops':[{'op':'pixels','x':0,'y':0,'rows':rows,'palette':pal}]});grids.append({'cube':name,'face':face,'rows':rows,'palette':pal})
  if grids:
   import importlib.util
   sp=importlib.util.spec_from_file_location('compiler',str(Path.home()/'.codex/skills/blockbench-pixel-art/scripts/compile_texture_plan.py'));module=importlib.util.module_from_spec(sp);sp.loader.exec_module(module);module.compile_plan({'texture':self.asset+'_albedo.png','faces':grids})
  (self.folder/'CUSTOM_TEXTURE_PLAN.json').write_text(json.dumps({'texture':self.asset+'_albedo.png','faces':grids},indent=2),encoding='utf-8')
  (self.folder/'PAINT_ARGS.json').write_text(json.dumps({'paints':paint}),encoding='utf-8')
  meta={'asset':self.asset,'source_reference_approval':'Pending final joint review, local modeling expressly authorized by latest user instruction','unit':'logical H, 16 source units/H','front':'+Z','source_reuse':'Authored house v07 material atlas; deliberate role-based UV sharing, not a third-party texture','assumptions':self.rules,'variants':self.variant_info,'counts':{'cubes':len(self.cubes),'groups':len(self.groups)}}
  (self.folder/'DESIGN_CONTRACT.json').write_text(json.dumps(meta,ensure_ascii=False,indent=2),encoding='utf-8')
  return {'asset':self.asset,'cubes':len(self.cubes),'groups':len(self.groups),'custom_roles':list(self.custom)}
def beam_between(m,g,name,a,b,width=.12,role='wood'):
 a=np.array(a,float);b=np.array(b,float);delta=b-a;length=float(np.linalg.norm(delta));center=(a+b)/2
 # Long local Y axis. All builders use planar X/Y or Y/Z bracing.
 if abs(delta[2])<1e-8:rot=(0,0,-math.degrees(math.atan2(delta[0],delta[1])))
 elif abs(delta[0])<1e-8:rot=(math.degrees(math.atan2(delta[2],delta[1])),0,0)
 else:raise ValueError('Nonplanar beam unsupported')
 return m.cube(g,name,center,[width,length,width],role,rot)
