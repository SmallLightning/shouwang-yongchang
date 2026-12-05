import json,sys,copy,hashlib,subprocess,shutil,uuid
from pathlib import Path
def load(p): return json.loads(p.read_bytes())
def save(p,x): p.write_text(json.dumps(x,ensure_ascii=False,indent=1)+'\n',encoding='utf-8')
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
repo,out=map(lambda s:Path(s).resolve(),sys.argv[1:3]); assert out.drive.upper()=='D:' and repo!=out
art=repo/'asset_records/models/3D-SOL-003_v01'; std=repo/'asset_records/standards/ASSET-BASE-001-R1'
lib=out/'fixture'; lib.mkdir(exist_ok=True); assert not (lib/'modules').exists()
for item in ['templates','tools']:shutil.copytree(std/item,lib/item)
shutil.copytree(std/'modules/body',lib/'modules/body');shutil.copytree(art/'modules',lib/'modules',dirs_exist_ok=True)
sys.path.insert(0,str(lib/'tools'));import library as R
a=load(art/'assembly/model.bbmodel'); pack=load(art/'assembly/packing.json'); st=repo/'tasks/TEAM-ASSET-001/B/r1-repro-v01/3D-SOL-003_stance.json'
def command(*args):subprocess.run([sys.executable,*[str(q) for q in args]],check=True,cwd=lib)
def bake(keys):
    command(lib/'tools/build.py','--name',a['name'],'--modules',*keys)
    p=lib/'assembled'/a['name']; m=load(p/'model.bbmodel');m['animations'].append(load(st));R.write(p/'model.bbmodel',m)
    with (p/'model.bbmodel').open('a',encoding='utf-8') as f:f.write('\n')
    return p
pre=bake(pack['inputs'])
for n in ['model.bbmodel','atlas.png','packing.json']:assert sha(pre/n)==sha(art/'assembly'/n)
base=lib/'modules/sol003_outfit/1'; mod=lib/'modules/sol003_outfit/2';shutil.copytree(base,mod)
m=load(mod/'model.bbmodel'); prev=copy.deepcopy(m); reg=load(mod/'module.json');reg['version']='2';save(mod/'module.json',reg)
named={e['name']:e for e in m['elements']};_,ns,_,own=R.index(m); plan=[]
# Each section is a single cuboid except the lower shell, whose narrower front/back flanges break its corner.
# X listed as positive on both arms, mirrored into model space via the joint sign. Units are BB.
rows=[
('upper short sleeve', (3.19,6.03,19.06,22.20,-1.61,1.5),'upper short sleeve',10),
('sleeve side fold',(3.24,6.17,20.81,22.08,-1.78,1.66),'upper shoulder drape',10),
('sleeve folded edge',(3.67,6.21,18.30,19.26,-1.83,1.73),'sleeve folded edge',8),
('sleeve shoulder cap',(3.22,5.89,21.65,22.81,-1.59,1.48),'upper shoulder drape',-15),
('sleeve outer hem',(3.24,6.65,19.29,20.61,-1.72,1.64),'upper short sleeve',10),
('sleeve hem front',(3.42,6.37,19.31,20.57,-2.00,-1.72),'upper short sleeve',10),
('sleeve hem rear',(3.42,6.37,19.31,20.57,1.64,1.88),'upper short sleeve',10),
('sleeve underfold',(3.37,6.57,19.12,19.45,-1.89,1.78),'sleeve side fold',10)]
for side,sg in [('R',1),('L',-1)]:
    orig={e['name']:copy.deepcopy(e) for e in prev['elements']};group=ns[own[named['upper short sleeve '+side]['uuid']]]
    for part,(xa,xb,y0,y1,z0,z1),mat,angle in rows:
        key=part+' '+side
        source=orig.get(mat+' '+side,orig.get(mat));assert source
        if key in named: e=named[key]
        else:
            e=copy.deepcopy(orig['upper short sleeve '+side]);e['uuid']=str(uuid.uuid5(uuid.NAMESPACE_URL,'yongchang/SOL003/outfit/sleeve-v02/'+key));e['name']=key;m['elements'].append(e);group['children'].append(e['uuid'])
        xs=sorted([sg*xa,sg*xb]);e['from']=[xs[0],y0,z0];e['to']=[xs[1],y1,z1];e['rotation']=[0,0,angle*sg];e['origin']=[4.4*sg,22.4,0];e['faces']=copy.deepcopy(source['faces'])
        plan.append({k:e[k] for k in ['name','from','to','origin','rotation']})
save(mod/'model.bbmodel',m);command(lib/'tools/lint.py',mod)
post=bake([k if k!='sol003_outfit' else 'sol003_outfit@2' for k in pack['inputs']]);b=load(post/'model.bbmodel'); other_changes=[]
namedA={e['uuid']:e for e in a['elements']}; namedB={e['uuid']:e for e in b['elements']}
changed=[e['name'] for id,e in namedA.items() if namedB[id]!=e];additions=[e['name'] for id,e in namedB.items() if id not in namedA];assert len(changed)==6 and len(additions)==10
assert len(b['elements'])==114 and set(namedA)<=set(namedB) and a['groups']==b['groups'] and a['animations']==b['animations'] and a['textures']==b['textures'] and sha(post/'atlas.png')==sha(art/'assembly/atlas.png')
assert {p['name'] for p in plan}==set(changed+additions)
shutil.copytree(mod,out/'modules/sol003_outfit/2');shutil.copytree(post,out/'assembly')
save(out/'SLEEVE_PLAN.json',{'target_size':{'fit_policy':'retain original yc-core-1 size, bone locations, scene axes and garment attachment; sleeve tier dimensions in BB only'},'texture':'existing garment local→same assembled RGBA atlas','cubes':plan})
save(out/'R1_PROOF.json',{'baseline_asset':str(art.relative_to(repo)),'baseline_bbmodel_sha256':sha(art/'assembly/model.bbmodel'),'baseline_module_sha256':sha(base/'model.bbmodel'),'original_rebuilt_byte_identical':['model.bbmodel','atlas.png','packing.json'],'module':sha(mod/'model.bbmodel'),'new_assembly_sha256':sha(post/'model.bbmodel'),'atlas_sha256_unchanged':sha(post/'atlas.png'),'actions_unchanged':[c['name'] for c in b['animations']],'unchanged_geometry_elements':len(namedA)-len(changed),'unchanged_group_definitions':len(a['groups']),'changed':changed,'added':additions,'team_lint':'passed','version':'2'})
print(changed,additions)
