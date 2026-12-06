local D=require("Dora")
local Startup=require("CampaignStartup")
local Data=require("V6SceneData")
local Layout=require("LayoutR02Data")
local Berth=require("DockBerth")
local Arch=require("StoneArch")
local WestBridge=require("WestBridge")
local FarmGround=require("FarmGround")
local Collision=require("SceneCollision")
local Catalog=require("CatalogSceneModels")
local Life=require("CatalogLifeStage")
local V=D.Vec3
local Scene={skipDecor={}}
for _,id in ipairs(Data.skipDecor) do Scene.skipDecor[id]=true end
Scene.skipDecor["smith-chimney-bellows"]=true
Scene.skipDecor["second_bridge-rail"]=true
Scene.skipDecor["farm-crops-irrigation"]=true
Scene.skipDecor["granary-stocks"]=true
local fixtures={
 {zone="alert",id="bridge-bales",model="bales",points={{77,73.50},{88.25,49.50},{94,53.75}}},
 {zone="alert",id="alert-standard",model="standard",points={{77,72.65},{89.75,49.50},{94,52.90}}}
}
local heritageSites={
 {site="dock",stele={46.75,63.25,15},board={45.00,63.75,12}},
 {site="bridge",stele={81.00,71.25,12},board={82.80,71.32,18}},
 {site="temple",stele={112.75,40.00,14},board={111.02,40.45,17}},
 {site="gate",stele={150.58,28.02,20},board={149.43,29.22,15}},
}

function Scene.install(c)
 local g=c.g
 -- The old berth is a flat reference pad for the shared map registry.
 -- V6 renders the fitted plank deck and its bearings in this scene.
 g.registry.items.berth.node.visible=false
 local graph={}
 for _,zone in ipairs({"village","alert","works","raised","fort","folk","modern","foundation"}) do
  graph[zone]=D.Node3D()
  g.root:addChild(graph[zone])
 end
 local placements,detail={},{}
 local function place(spec)
  local node
  if spec.optional then
   node=Catalog.read(spec.path)
   if not node then return end
  else node=assert(D.Model3D(spec.path),spec.path) end
  if spec.fit then
   local low,high=node:getLocalBoundsMin(),node:getLocalBoundsMax()
   local w,h,d=table.unpack(spec.fit)
   local x,y,z=table.unpack(spec.pos)
   local scale=math.min(w/math.max(.001,high.x-low.x),h/math.max(.001,high.y-low.y),d/math.max(.001,high.z-low.z))
   local yaw=math.rad(spec.yaw)
   local cx,cz=(low.x+high.x)*.5,(low.z+high.z)*.5
   local offsetX,offsetZ=cx*math.cos(yaw)+cz*math.sin(yaw),-cx*math.sin(yaw)+cz*math.cos(yaw)
   local fitted={};for key,value in pairs(spec) do fitted[key]=value end
   fitted.scale=scale;fitted.pos={x-scale*offsetX,y-scale*low.y,z-scale*offsetZ}
   spec=fitted
  end
  node,spec=Catalog.fit(node,spec)
  node.position=V(table.unpack(spec.pos));node.angleY=spec.yaw
  node.scale=V(spec.scale,spec.scale,spec.scale)
  graph[spec.zone]:addChild(node)
  placements[#placements+1]={spec=spec.collisionSpec or spec,visualSpec=spec,node=node}
  if spec.id=="main-bridge" then c.stoneArch=node end
  local range=spec.detailRange
  if spec.fit then range=math.max(spec.fit[1],spec.fit[2],spec.fit[3])<1 and 11 or 20 end
  if range then
   detail[#detail+1]={node=node,x=spec.pos[1],z=spec.pos[3],range=range}
  end
  if spec.boxes then node.visible=false end
  Startup.checkpoint()
  return node
 end
 local echoes={};c.echoProps=echoes
 for _,spec in ipairs(Data.extras) do
  if spec.id=="mooring-set" then
   local fitted={}
   for k,value in pairs(spec) do fitted[k]=value end
   fitted.path="scene_new/echoes/echo-mooring.glb"
   echoes[1]={root=place(fitted),reach=1.55,aimHeight=.33,edge=.17}
  else place(spec) end
 end
 -- Thin stone facing sits on the existing quay's outer curb, beyond the stair tread.
 for _,x in ipairs({46.055,47.945}) do
  place({id="quay-side-facing",path="catalog_arch/3D-WAT-003.glb",pos={x,-.036,56.11},
   yaw=x<47 and 180 or 0,scale=.80,zone="village",optional=true})
 end
 local wx,wz=WestBridge.point(WestBridge.length*.5,0)
 place({id="west-timber-bridge",path="scene_new/props_r04/west-timber-bridge.glb",
        pos={wx,0,wz},yaw=WestBridge.yaw,scale=1,zone="village"})
 local function echo(j,id,position,yaw,zone,reach,aimHeight,edge,boxes)
  local node=place({id=id,path="scene_new/echoes/"..id..".glb",pos=position,
                   yaw=yaw,zone=zone,scale=1,boxes=boxes})
  node.visible=true
  echoes[j]={root=node,reach=reach,aimHeight=aimHeight,edge=edge,
             minDay=zone=="foundation" and 6 or nil}
 end
 echo(2,"echo-threshold",{115.43033,.216,32.59687},0,"village",1.52,.060,0)
 echo(3,"echo-foundation",{147.21,0,33.56},22,"foundation",1.55,.29,0,
      {{0,.108,0,.888,.216,.426}})
 local bx,bz=Arch.world(-7.4,1.18)
 echo(4,"echo-bridge-joint",{bx,1.63444,bz},math.deg(math.atan(-Arch.ux,-Arch.uz)),
      "village",1.48,.065,0)
 for _,spec in ipairs(Layout.extras) do place(spec) end
 for _,group in ipairs(fixtures) do
  for _,p in ipairs(group.points) do
   place({id=group.id,path="stages/"..group.model..".glb",pos={p[1],0,p[2]},yaw=0,scale=1,zone=group.zone})
  end
 end
 for _,site in ipairs(heritageSites) do
  for _,kind in ipairs({{"heritage-stele","stele","stele"},{"heritage-exhibit","exhibit","board"}}) do
   local x,z,yaw=table.unpack(site[kind[3]])
   local path=site.site=="dock" and ("stages/"..kind[2]..".glb")
      or ("stages/heritage/"..kind[1].."-"..site.site..".glb")
   place({id=kind[1],path=path,pos={x,0,z},yaw=yaw,scale=1,zone="modern"})
  end
 end
 for _,zone in ipairs({"works","raised"}) do
  place({id="worksite-shelter",path="scene_new/worksite-shelter.glb",pos={25.5,0,88.5},yaw=0,scale=1,zone=zone})
 end
 place({id="main-gate-walk",path="scene_new/main-gate-walk.glb",pos={146,0,28},yaw=0,scale=1,zone="fort"})
 place({id="farm-terraces",path="scene_new/props_r04/farm-terraces.glb",pos=FarmGround.origin,yaw=0,scale=1,zone="village"})
 local openDitch=place({id="farm-culvert-open",path="scene_new/props_r04/farm-culvert-open.glb",
  pos=FarmGround.origin,yaw=0,scale=1,zone="village"})
 local buriedDitch=place({id="farm-culvert-covered",path="scene_new/props_r04/farm-culvert-covered.glb",
  pos=FarmGround.origin,yaw=0,scale=1,zone="foundation"})
 local function fixture(id,path,node,boxes)
  placements[#placements+1]={node=node,spec={id=id,path=path,pos={node.x,node.y,node.z},yaw=node.angleY,
   scale=node.scale.x,zone="village",boxes=boxes}}
 end
 fixture("moored-skiff","quality_models/moored-skiff.glb",c.dressing.nodes["moored-skiff"],Berth.skiffCollision())
 fixture("village-notice","v3models/board.glb",c.dialogueBoard.node)
 fixture("drill-post","v2models/MIL-DRILL-POST-01.glb",c.estateScene.drillPost)
 local canvas=assert(c.dressing.nodes["survey-canvas"])
 local canvasMin,canvasMax=canvas:getLocalBoundsMin(),canvas:getLocalBoundsMax()
 fixture("survey-canvas","quality_models/survey-canvas.glb",canvas,{{
  (canvasMin.x+canvasMax.x)*.5,.64,(canvasMin.z+canvasMax.z)*.5,
  canvasMax.x-canvasMin.x,1.28,canvasMax.z-canvasMin.z,
 }})
 -- Wares use each existing stall's local transform, including the two rotated stalls.
 for i=1,3 do
  local id=("market-stall-%02d-wares"):format(i)
  local wares=assert(c.dressing.nodes[id],id)
  fixture(id,"quality_models/"..id..".glb",wares,{
   {.986,.2925,.825,.725,.465,.44}, -- solid from the walking deck to the top board
   {-.928,1.40,.825,.36,.45,.06}, -- headroom stays open below the hanging plaque
  })
 end
 -- The interior worktables share the shop's installed mesh transform and plinth.
 for i=1,3 do
  local id=("market-row-%02d-wares"):format(i)
  fixture(id,"quality_models/"..id..".glb",assert(c.dressing.nodes[id],id),{
   {1.085,.4025,2.06,.770,.525,.380},
  })
 end
 local furnace=assert(g.registry.items["smith-main-forge"]).node
 local hearth=D.PointLight3D()
 hearth.color=D.Color3(0xffa15d);hearth.intensity=.52;hearth.range=1.56;hearth.visible=false
 hearth.position=furnace:convertToWorldSpace(V(-.182,.703,.141))
 graph.village:addChild(hearth)
 local batch=assert(D.Model3D("scene_new/layout_r02/map-batch.glb"))
 graph.village:addChild(batch)
 Startup.checkpoint()
 for _,spec in ipairs(require("WallWorkPlatformCollision").placements) do
  place(spec).visible=true
 end
 local collision=Collision.new(g,placements)
 g.map.sceneCollision=collision
 local elevation,waterAt=g.map.elevation,g.map.waterAt
 function g.map:elevation(x,z)
  local deck=Berth.surface(x,z)
  if deck then return deck end
  if x>129 and x<167 and z>92 and z<104 then
   local buried=Collision.activeInStage("foundation",self:stageForWalls())
   local field=FarmGround.height(x,z,buried)
   if field then return field end
  end
  return elevation(self,x,z)
 end
 function g.map:waterAt(x,z)
  return not Berth.surface(x,z) and waterAt(self,x,z)
 end
 c.catalogLife=Life.new(graph.village,g)
 local plants={}
 if D.Content:exist("verge_plantings/regions.lua") then
  for _,region in ipairs(require("verge_plantings.regions")) do
   local node=Catalog.read(region.file)
   if node then
    node.visible=false
    graph.village:addChild(node)
    plants[#plants+1]=node
    detail[#detail+1]={node=node,x=region.x,z=region.z,range=region.range,verge=true}
   end
   Startup.checkpoint()
  end
 end
 local rich=require("SceneDressingRich").new(graph.village)
 local prevClear=g.map.clear
 function g.map:clear(x,z,foot,ignoreScene,...)
  if not ignoreScene and not c.tactics.b and (foot or 0)<.85 and rich:blocks(x,z,self.data.actor.radius) then return false end
  return prevClear(self,x,z,foot,ignoreScene,...)
 end
 local lastStage,lastFolk
 graph.village.visible=true
 local function update()
  local stage=c.worldStage
  local folk=g.story.film=="folk"
  if stage==lastStage and folk==lastFolk then return end
  lastStage,lastFolk=stage,folk
  graph.alert.visible=stage=="alert"
  graph.works.visible=stage=="works"
  graph.raised.visible=stage=="raised"
  graph.fort.visible=stage=="fort" or stage=="modern"
  graph.modern.visible=stage=="modern"
  graph.folk.visible=folk
  graph.foundation.visible=Collision.activeInStage("foundation",stage,folk)
  openDitch.visible=not graph.foundation.visible
  buriedDitch.visible=graph.foundation.visible
  collision:sync(stage,folk)
 end
 local tick=c.tick
 local left=0
 function c:tick(dt,input,draw)
  update()
  tick(self,dt,input,draw)
  update()
  left=left-dt
  if draw and left<=0 then
   left=.10
   local eye=g.cam.node.position
   Life.update(c.catalogLife,eye,not self.tactics.b and not g.story.film)
   rich:update(eye,self.tactics.b~=nil)
   local fire=hearth.position
   hearth.visible=not self.tactics.b and furnace.visible and
      (eye.x-fire.x)^2+(eye.y-fire.y)^2+(eye.z-fire.z)^2<7^2
   for _,entry in ipairs(detail) do
    local far=entry.node.visible and entry.range+2 or entry.range
    local distance=(eye.x-entry.x)^2+eye.y^2+(eye.z-entry.z)^2
    local visible=distance<far^2 and (not entry.verge or not self.tactics.b)
    if visible~=entry.node.visible then entry.node.visible=visible end
   end
  end
 end
 update()
 assert(c.stoneArch,"missing V6 main bridge")
 c.v6Scene={placements=placements,graph=graph,collision=collision,syncStage=update,plants=plants,rich=rich}
end
return Scene
