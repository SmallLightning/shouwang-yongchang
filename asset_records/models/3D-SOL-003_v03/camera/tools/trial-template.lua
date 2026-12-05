local D=require("Dora")
local V,Director=D.Vec3,D.Director
local folder=D.Path(D.Content.assetPath,"SmokeAssets","__STAGE__")
local scene=Director.entry.scene
local roles={"3D-SOL-001","3D-SOL-002","3D-SOL-003","3D-ENM-001"}
local props={"bow","spear","shield"}
local scale=16/33.585
D.App.devMode=false
D.App.winSize=D.Size(1080,720)
Director.clearColor=D.Color(0xffeae3d7)
local camera=D.Camera3D();Director:pushCamera(camera)
local light=D.DirectionalLight3D();light.color,light.intensity=D.Color3(0xfffff2),.88
light.angleX,light.angleY,light.castShadow=-47,29,false;scene:addChild(light)
scene:addChild(assert(D.Model3D(D.Path(folder,"ground.glb"))))
local function node(p,x,y,z)local n=D.Node3D();n.angleX,n.angleY,n.angleZ=x or 0,y or 0,z or 0;p:addChild(n);return n end
local function actor(path,clip)
 local m=assert(D.Model3D(path));assert(m.materialCount>0);m.scale=V(scale,scale,scale);m.angleY=180;m.visible=false;scene:addChild(m);assert(m:play(clip,true)>0,clip);return m
end
local trials={}
for i,role in ipairs(roles) do
 local path=D.Path(folder,role)
 local t={};trials[i]=t
 if i==3 then
  t.variants={}
  for _,k in ipairs({"BASE","POSE","CLOTH","BOTH","PANTS","PANTSPOSE","LEGACY"}) do
   local clip=(k=="POSE" or k=="BOTH" or k=="PANTSPOSE") and "__POSE__" or ((k=="BASE" or k=="CLOTH" or k=="PANTS") and "__BASE__" or "Idle")
   t.variants[k]=actor(D.Path(path,k:lower()..".glb"),clip)
  end
  t.actor=t.variants.BASE
 else t.actor=actor(D.Path(path,"actor.glb"),"Idle") end
 if props[i] then
  local name=props[i];local data=assert(load(D.Content:load(D.Path(path,"equipment_track.lua"))))()
  local cfg=data.config[name];local mesh=assert(D.Model3D(D.Path(path,"held.glb")));mesh.visible=false
  t.root=node(scene);t.yaw=node(t.root);t.pitch=node(t.yaw);t.roll=node(t.pitch)
  local ny=node(t.roll,0,cfg.angle[1],0);local nx=node(ny,cfg.angle[2],0,0);local nz=node(nx,0,0,cfg.angle[3])
  local sz=scale*cfg.scale;mesh.scale=V(sz,sz,sz);nz:addChild(mesh)
  t.mesh,t.points,t.rate,t.samples=mesh,cfg.points,data.rate,data.tracks[name].Idle
  if i==3 then
   t.byPose={}
   for _,k in ipairs({"BASE","POSE","CLOTH","BOTH","PANTS","PANTSPOSE","LEGACY"}) do
    local dat=assert(load(D.Content:load(D.Path(path,k:lower().."-track.lua"))))()
    t.byPose[k]=dat.tracks[name].Idle;assert(dat.rate==t.rate)
   end
  end
 end
end
__PLACE__
local views={
 {name="FRONT",near=true,yaw=0,eye=.595,at=.51,dist=1.87,fov=40},
 {name="THREEQ",near=true,yaw=-31,eye=.85,at=.50,dist=1.90,fov=40},
 {name="SIDE",near=true,yaw=90,eye=.595,at=.51,dist=1.87,fov=40},
 {name="REAR",near=true,yaw=180,eye=.595,at=.51,dist=1.87,fov=40},
 {name="HIGH",near=true,yaw=-34,eye=1.63,at=.48,dist=1.54,fov=40},
 {name="FAR15",yaw=-34,eye=15,at=.34,fov=52,step=1.80,order={3,1,4,2}},
 {name="FAR15_REAR",yaw=146,eye=15,at=.34,fov=52,step=1.80,order={2,4,1,3}}
}
local nearModes={"EMPTY","BASE","POSE","CLOTH","BOTH","PANTS","PANTSPOSE","LEGACY","BASE_AGAIN"}
local farModes={"EMPTY","BASE","POSE","CLOTH","BOTH","PANTS","PANTSPOSE","LEGACY","BASE_BARE","POSE_BARE","CLOTH_BARE","BOTH_BARE","PANTS_BARE","PANTSPOSE_BARE","EMPTY_AGAIN","BASE_AGAIN"}
local vi,si,settle,wait=1,1,nil,false
local frozen={}
assert(Director:beginGameCapture())
print("[STANCE] ENGINE "..D.App.version)
Director.entry:schedule(function()
 if wait then return false end
 local shot=views[vi]
 if not shot then Director:endGameCapture();print("[STANCE] DONE 77");D.App:shutdown();return true end
 if #frozen==0 then
  if trials[1].actor.elapsed<.27 then return false end
  for i,t in ipairs(trials) do
   t.actor:pause();frozen[i]=t.actor.elapsed
   if t.variants then for k,m in pairs(t.variants) do m:pause();assert(math.abs(m.elapsed-frozen[i])<.0001,k);print(string.format("[STANCE] FROZEN %s %.9f",k,m.elapsed)) end end
  end
 end
 local modes=shot.near and nearModes or farModes
 local mode=modes[si];local fname=shot.name.."_"..mode
 if settle==nil then
  local yaw=math.rad(shot.yaw);local dist=shot.dist or (shot.eye-shot.at)/math.tan(math.rad(56))
  camera:lookAt(V(dist*math.sin(yaw),shot.eye,dist*math.cos(yaw)),V(0,shot.at,0));D.View.fieldOfView=shot.fov
  local isempty=mode=="EMPTY" or mode=="EMPTY_AGAIN";local bare=shot.near or mode:find("_BARE")
  local label=mode=="BASE_AGAIN" and "BASE" or mode:gsub("_BARE","")
  if isempty then label="BASE" end
  local maxe=0
  for slot,i in ipairs(shot.order or {1,2,3,4}) do
   local t=trials[i];local xx=shot.near and 0 or (slot-2.5)*shot.step
   local pos=V(xx*math.cos(yaw),0,-xx*math.sin(yaw))
   local show=not isempty and (not shot.near or i==3)
   t.actor.position=pos;t.actor.visible=show
   if t.variants then
    for k,m in pairs(t.variants) do m.position=pos;m.visible=show and k==label end
    t.samples=t.byPose[label]
   end
   if t.mesh then t.mesh.visible=not not (show and not bare) end
   maxe=math.max(maxe,place(t,frozen[i]))
  end
  print(string.format("[STANCE] VIEW %s %.4f %.4f %.4f %.4f %.7f",fname,shot.yaw,shot.eye,shot.at,shot.fov,maxe))
  settle=2;return false
 elseif settle>0 then settle=settle-1;return false end
 wait=true
 assert(Director:captureGameAsync(D.Path(folder,fname..".png"),function(ok,when,size)
  assert(ok,fname);print(string.format("[STANCE] SHOT %s %.8f %dx%d",fname,when,size.width,size.height))
  si=si+1;if si>#modes then si=1;vi=vi+1 end;settle=nil;wait=false
 end))
 return false
end)
