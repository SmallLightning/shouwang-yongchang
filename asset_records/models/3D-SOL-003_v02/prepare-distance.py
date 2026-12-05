import sys,hashlib,json,shutil
from pathlib import Path
repo,work,host,slug=Path(sys.argv[1]),Path(sys.argv[2]),Path(sys.argv[3]),sys.argv[4]
stage=host/'SmokeAssets'/slug;stage.mkdir();d=repo/'tasks/TEAM-ASSET-001/B/dora-preview-v01/readability-v01/equipped-v01'; old=host/'SmokeAssets/b-equipped-readability-v01-r2';r=json.loads((d/'INPUTS.json').read_bytes())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
inputs={}
def cp(src,rel,expected):
 assert sha(src)==expected;dst=stage/rel;dst.parent.mkdir(exist_ok=True,parents=True);shutil.copyfile(src,dst);assert sha(dst)==expected;inputs[str(rel).replace('\\','/')]=expected
cp(old/'ground.glb','ground.glb',r['ground_sha256'])
for role,v in r['roles'].items():
 for filename,key in [('actor.glb','actor_sha256'),('held.glb','isolated_sha256'),('equipment_track.lua','track_sha256')]:
  if key in v:cp(old/role/filename,Path(role)/filename,v[key])
proof=json.loads((work/'EXPORT_PROOF.json').read_bytes())
for src,n,key in [(work/'pack-intermediates/character.glb','base','BASE'),(work/'assembly/character.glb','new','NEW')]:
 cp(src,Path('3D-SOL-003')/(n+'.glb'),proof[key]['packed']['glb_sha256'])
lua=(d/'equipped-readability.lua').read_text(encoding='utf-8-sig')
def edit(old,new):
 global lua
 assert lua.count(old)==1,(old,lua.count(old))
 lua=lua.replace(old,new)
edit('b-equipped-readability-v01-r2',slug)
edit('local trial={actor=actor}', '''local trial={actor=actor}
    if i==3 then
      trial.variants={ARCHIVE=actor}
      for _,k in ipairs({"BASE","NEW"}) do
        local m=assert(D.Model3D(D.Path(path,k:lower()..".glb")));assert(m.materialCount>0)
        m.scale=V(scale,scale,scale);m.angleY=180;m.visible=false;scene:addChild(m)
        assert(m:play("Idle",true)>0);trial.variants[k]=m
      end
    end''')
start=lua.index('    {name="LOW3"');end=lua.index('local index,state,settle')
prefix=lua[start:end]; keep=[l for l in prefix.splitlines() if 'name="FAR15' in l];assert len(keep)==2
lua=lua[:start]+'\n'.join(keep)+'\n}\nlocal states={"EMPTY","ARCHIVE","BASE","NEW","BASE_BARE","NEW_BARE","EMPTY_AGAIN","BASE_AGAIN"}\n'+lua[end:]
edit('print("[EQUIPVIEW] DONE 35")','print("[EQUIPVIEW] DONE 16")')
edit('capturedPose[i]=trial.actor.elapsed','''capturedPose[i]=trial.actor.elapsed
            if trial.variants then for k,m in pairs(trial.variants) do m:pause();assert(math.abs(m.elapsed-capturedPose[i])<.000001);print(string.format("[SLEEVE] IDLE %s %.8f",k,m.elapsed)) end end''')
edit('trial.actor.visible=mode~="EMPTY"','''local isempty=mode=="EMPTY" or mode=="EMPTY_AGAIN"
            trial.actor.visible=not isempty
            if trial.variants then
              local label=(mode=="BASE_AGAIN" and "BASE" or mode:gsub("_BARE",""))
              for k,m in pairs(trial.variants) do m.position=trial.actor.position;m.visible=not isempty and k==label end
            end''')
edit('mode=="GEAR" or mode==gearNames[i]:upper()', 'not isempty and not mode:find("_BARE")')
(work/'distance/equipped-sleeve.lua').write_text(lua,encoding='utf8')
(work/'distance/STAGE_INPUTS.json').write_text(json.dumps({'assets':inputs,'baseline_lua_sha256':sha(d/'equipped-readability.lua')},indent=2)+'\n',encoding='utf8')

