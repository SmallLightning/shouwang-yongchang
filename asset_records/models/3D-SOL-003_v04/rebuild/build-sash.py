"""Build the v04 tied sash in the existing R1 outfit; no animation edits."""
import sys,shutil,json,copy,math,uuid,hashlib,subprocess
from pathlib import Path
repo,out=map(lambda v:Path(v).resolve(),sys.argv[1:3]);assert out.drive.upper()=='D:'
std=repo/'asset_records/standards/ASSET-BASE-001-R1';r=repo/'asset_records/models';v=r/'3D-SOL-003_v03';v1=r/'3D-SOL-003_v01';lib=out/'fixture'
def tree(a,b):shutil.copytree(a,b,dirs_exist_ok=True)
def read(p):return json.loads(p.read_bytes())
def write(p,d):p.write_text(json.dumps(d,ensure_ascii=False,indent=1)+'\n',encoding='utf8')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
for k in ['tools','templates','modules/body']:tree(std/k,lib/k)
tree(v1/'modules',lib/'modules');tree(v/'modules',lib/'modules');mod=lib/'modules/sol003_outfit/4';tree(lib/'modules/sol003_outfit/3',mod)
d=read(mod/'model.bbmodel');meta=read(mod/'module.json');meta['version']='4';write(mod/'module.json',meta);sys.path.insert(0,str(lib/'tools'));import library as R
orig=copy.deepcopy(d);named={e['name']:e for e in d['elements']};_,ns,_,own=R.index(d)
belt=own[named['linen square knot']['uuid']];skirt=own[named['front short coat panel L']['uuid']]
plan=[]
def add(name,material,group,center,size,rotation):
 isold=name in named;s=named[material];e=named[name] if isold else copy.deepcopy(s)
 if not isold:
  e['uuid']=str(uuid.uuid5(uuid.NAMESPACE_URL,'yongchang/sol003/sash-v04/'+name));e['name']=name;d['elements'].append(e)
 if isold and own[e['uuid']]!=group:ns[own[e['uuid']]]['children'].remove(e['uuid'])
 if not isold or own[e['uuid']]!=group:ns[group]['children'].append(e['uuid'])
 e['faces']=copy.deepcopy(s['faces'])
 e['from']=[round(c-h*.5,7) for c,h in zip(center,size)];e['to']=[round(c+h*.5,7) for c,h in zip(center,size)];e['origin']=[round(q,7) for q in center];e['rotation']=[round(q,7) for q in rotation]
 plan.append(dict(name=name,group='Hips' if group==belt else ('SkirtL' if group==skirt else 'SkirtR'),origin=e['origin'],rotation=e['rotation'],bounds=[e['from'],e['to']],material_template=material))
def ribbon(name,source,g,a,b,width,thick):
 # straight fold: endpoints top and bottom; rotate positive local down-y vector onto b-a
 dx,dy,dz=[j-i for i,j in zip(a,b)];dist=math.sqrt(dx*dx+dy*dy+dz*dz)
 ax=math.degrees(math.asin(-dz/dist));az=math.degrees(math.atan2(dx,-dy));center=[(i+j)/2 for i,j in zip(a,b)]
 add(name,source,g,center,[width,dist+.065,thick],[ax,0,az])
add('linen square knot','belt face pipe',belt,[-1.51,15.55,-2.47],[1.48,1.23,.54],[5,-3,-2])
add('sash knot turn','sash long tag',belt,[-2.21,15.44,-2.22],[.49,.83,.54],[-7,-11,5])
add('sash tie fold','sash short tag',belt,[-.84,15.43,-2.28],[.51,.91,.48],[4,12,8])
# The secondary tucked end is visible left of the knot on the design's front.
right_skirt=own[named['front short coat panel R']['uuid']]
# folded-back upper part of tucked end, buried at belt level, same skirt joint
ribbon('sash tucked anchor','main waist belt',right_skirt,[1.14,15.29,-1.17],[1.13,15.10,-2.46],.42,.27)
ribbon('sash tucked tab','sash long tag',right_skirt,[1.12,15.28,-2.34],[1.25,14.44,-2.73],.65,.25)
# both dangling ends are set into the same fabric joint, on the wearer's left skirt.
ribbon('sash long tag','sash long tag',skirt,[-1.51,15.67,-2.40],[-1.80,12.26,-3.42],1.09,.35)
ribbon('sash lower fall','sash long tag',skirt,[-1.80,12.30,-3.43],[-1.91,9.84,-3.99],1.13,.32)
ribbon('sash folded tip','main waist belt',skirt,[-1.91,9.88,-4.00],[-1.94,9.12,-4.06],1.08,.31)
ribbon('sash short tag','belt face pipe',skirt,[-1.21,15.69,-2.48],[-.71,11.95,-3.44],.84,.33)
write(mod/'model.bbmodel',d);subprocess.run([sys.executable,str(lib/'tools/lint.py'),str(mod)],cwd=lib,check=True)
old=read(v/'assembly/model.bbmodel');key=read(v/'assembly/packing.json')['inputs'];keys=['sol003_outfit@4' if k.startswith('sol003_outfit') else k for k in key]
subprocess.run([sys.executable,str(lib/'tools/build.py'),'--name',old['name'],'--modules',*keys],cwd=lib,check=True)
head=lib/'assembled'/old['name'];j=read(head/'model.bbmodel');assert j['animations']==old['animations'][:len(j['animations'])]
j['animations']=old['animations'];R.write(head/'model.bbmodel',j)
assert j['groups']==old['groups'] and sha(head/'atlas.png')==sha(v/'assembly/atlas.png')
a={e['uuid']:e for e in old['elements']};b={e['uuid']:e for e in j['elements']};assert a.keys()<=b.keys()
assert {e['name'] for k,e in b.items() if a.get(k)!=e}=={q['name'] for q in plan}
tree(mod,out/'modules/sol003_outfit/4');tree(head,out/'assembly')
write(out/'SASH_PLAN.json',dict(reference_sha256=sha(v1/'REFERENCE_MAIN_DRAFT_v01.png'),source_sha256=sha(v/'assembly/model.bbmodel'),result_sha256=sha(head/'model.bbmodel'),original_animations_unchanged=len(j['animations']),cuboids=plan,long_tail_parts=['sash long tag','sash lower fall','sash folded tip'],short_tail_parts=['sash short tag'],units='Original R1 Blockbench units',front='-Z; image right corresponds to local -X. Y and depth fit the existing character, not official game dimensions.'))
print('SOURCE',sha(head/'model.bbmodel'))
