local D=require("Dora")
local Startup=require("CampaignStartup")
local V=D.Vec3
local dock=require("DockBerth")
local boatStation=dock.station
local A=require("APackActors")
local Rigid=require("RigidLocomotion")
local Props=require("RoadProps")
local Dialogue=require("DialogueActors")
local book=require("CampaignBook")
local battleScene=require("V6BattleScene")
local Catalog=require("CatalogSceneModels")
local battleEffect={drill=true,night=true,final=true,fight2=true,fight3=true}
local Q={};Q.__index=Q
local scene=require("V6Scene")
local function mesh(parent,name)
 local n=assert(D.Model3D("quality_models/"..name..".glb"),name);parent:addChild(n);return n
end
local function citizen(parent,id)
 if A.paths[id] then return A.new(parent,id) end
 assert(id=="instructor",id)
 local holder,body=require("BattleCatalogModels").actor(parent,"spear")
 if holder and body then
  body:play("Idle",true)
  return {root=holder,model=body,catalogSoldier=true}
 end
 local root=D.Node3D();parent:addChild(root)
 local body=Rigid.model(root,"instructor-body");local head=mesh(root,id.."-head");head.y=.91
 local left=mesh(root,id.."-arm");local right=mesh(root,id.."-arm")
 left.position=V(-.16,.65,0);right.position=V(.16,.65,0)
 return {root=root,head=head,left=left,right=right,body=body}
end
Q.citizen=citizen
function Q.new(c)
 local self=setmetatable({c=c,trim={},actors={},extras={},nodes={},clock=0,acc=0,motion=true},Q)
 for _,spec in ipairs(require("QualityObjects")) do
  -- River sheen now comes from the water material and the dock's low ribbons.
  if scene.skipDecor[spec.id] then
   local node=D.Node3D();c.g.root:addChild(node);node.visible=false;self.nodes[spec.id]=node
  elseif spec.id~="water-ripples" then
   local n=mesh(c.g.root,spec.id);n.position=V(table.unpack(spec.pos));n.angleY=spec.yaw;self.nodes[spec.id]=n
   if spec.owner then self.trim[#self.trim+1]={n=n,item=assert(c.g.registry.items[spec.owner.."_"..spec.role]),mat=n:getMaterial(0)} end
   if spec.role=="ember" then self.ember=n end
  end
  Startup.checkpoint()
 end
 self.nodes["moored-skiff"].position=V(table.unpack(dock.skiff))
 for name,a in pairs(c.h.s.actors) do
  if name~="hero" then
   a.root.visible=false
   self.actors[name]=citizen(c.actorRoot,name)
  end
 end
 for j,pos in ipairs({{61.9,74.7,"vendor"},{62.0,77.85,"resident"},{64.55,78.7,"farmer"},{146.1,37.2,"instructor"},{146.9,37.6,"instructor"},{147.7,38,"instructor"}}) do
  local a
  if j>=4 then
   local cat=require("BattleCatalogModels")
   local key=({"archer","spear","shield"})[j-3]
   local holder,body=cat.actor(c.g.root,key)
   if holder and body then
    body:play("Idle",true)
    a={root=holder,model=body,catalogSoldier=true,base=pos}
   end
  end
  if not a then
   a=citizen(c.g.root,pos[3]);a.base=pos
   local prop=({"practice-bow","practice-pole","practice-shield"})[j-3]
   if prop then a.roadProp=Props.practice(a,prop) end
  end
  a.root.position=V(pos[1],.03,pos[2]);self.extras[j]=a
 end
 for _,id in ipairs(battleScene.registry) do
  if Catalog.isCatalog(c.g.registry.items[id].path) then self.catalogWorld=true;break end
 end
 self.staticWorld=require("StaticWorld").new(self)
 self.distant=require("DistantVillage").new(self)
 c.log("quality village: A pack named actors; instructor and trainees use their existing render meshes")
 return self
end
function Q:prepareBattle()
 if self.catalogWorld or self.tacticalLoading then return end
 local state=D.Cache:getLoadState(battleScene.path)
 if self.tacticalModel or state=="ready" then
  self.staticWorld:prepareOverview()
 elseif state=="none" then
  self.tacticalLoading=true
  D.thread(function()
   -- Attach the battle's main batch before starting the optional far variants.
   D.Cache:loadAsync(battleScene.path)
   D.sleep()
   self.tacticalLoading=false
   self.staticWorld:prepareOverview()
  end)
  self.staticWorld:prepareOverview("floor")
 elseif state=="failed" or state=="cancelled" then
  self.staticWorld:prepareOverview()
 end
end
local function hideForBattle(self,node)
 self.saved[#self.saved+1]={node,node.visible}
 node.visible=false
end
function Q:attachTacticalMap()
 if self.catalogWorld then return end
 local c=self.c
 self.distant:update(nil,c.g.map)
 if not self.tacticalModel then self.tacticalModel=assert(D.Model3D(battleScene.path),battleScene.path) end
 for _,id in ipairs(battleScene.registry) do hideForBattle(self,c.g.registry.items[id].node) end
 for _,id in ipairs(battleScene.decor) do hideForBattle(self,self.nodes[id]) end
 self.batched=self.tacticalModel
 c.g.root:addChild(self.batched)
end
function Q:battleMode(enable,stream)
 local c=self.c
 if enable then
  if self.inBattle then return end
  self.inBattle=true
  self.streamingBattle=stream~=false
  self.saved={}
  for _,n in ipairs(self.extras) do hideForBattle(self,n.root) end
  hideForBattle(self,c.actorRoot)
  if self.streamingBattle then self:prepareBattle() end
  if not self.streamingBattle or self.tacticalModel or D.Cache:getLoadState(battleScene.path)=="ready" then
   self:attachTacticalMap()
  end
 elseif self.inBattle then
  self.distant:update(nil,c.g.map)
  if self.batched then self.batched:removeFromParent(false);self.batched=nil end
  for _,p in ipairs(self.saved) do p[1].visible=p[2] end
  self.saved=nil
  self.inBattle=false
  self.streamingBattle=false
 end
end
function Q:prepareUpcomingBattle()
 if self.tacticalModel or self.tacticalPreload then return end
 local s=self.c.g.story
 if s.page~="探索" and s.page~="交谈" then return end
 for step=s.step,s.step+2 do
  local node=s.nodes[step]
  if node and battleEffect[node[5]] then
   self.tacticalPreload=true
   require("BattleField").prepareAssets()
   self:prepareBattle()
   return
  end
 end
end
function Q:tick(dt)
 if self.inBattle then
  -- Deployment already has the resident exploration geometry. Replace it
  -- only after the engine finishes streaming the tactical render batch.
  if not self.batched then
   if not self.catalogWorld and D.Cache:getLoadState(battleScene.path)=="ready" then self:attachTacticalMap()
   else
    local lod=self.c.tactics.lod
    self.distant:update(self.c.h.r.pose,self.c.g.map,lod and lod.active)
   end
  end
  if self.staticWorld.overviewPending then self.staticWorld:setOverview(true,true) end
  return
 end
 local c=self.c;local d=c.h.dir;self.clock=self.clock+dt
 self:prepareUpcomingBattle()
 self.acc=self.acc+dt
 if self.acc<1/24 and not d.active and not c.dockMove and not c.dockPlaced then return end
 local elapsed=self.acc;self.acc=0;c.dockPlaced=nil
 local t=self.motion and self.clock or 0
 local q=d.active and d.shot[1] or "";local u=d.active and math.min(1,d.elapsed/d.shot[5]) or 0
 local speaker=Dialogue.resolve(c.g)
 local speaking=Dialogue.actor(c,speaker)
 local scout=c.g.registry.items.scout.actor
 A.play(scout,speaking==scout and "Talk" or "Idle")
 if speaking==scout then scout.root.angleY=math.deg(math.atan(c.g.map.x-scout.root.x,c.g.map.y-scout.root.z)) end
 for _,p in ipairs(self.trim) do
  local alpha=p.item.alpha or 1
  if alpha~=p.alpha then
   p.mat.alphaMode=alpha<.999 and 2 or 0;p.mat.baseColor=D.Color((math.floor(alpha*255)<<24)|0xffffff);p.alpha=alpha
  end
  p.n.visible=p.item.node.visible
 end
 for name,n in pairs(self.actors) do
  local a=c.h.s.actors[name];local x,z=a.x,a.z;local y=math.max(a.floorY or 0,c.g.map:elevation(x,z))
  local target=c.h.s.hero;local yaw=a.heading
  local arm,lean,nod=2,0,0
  local look=(target.x-x)^2+(target.z-z)^2<6.25
  if name=="boatman" then
   y=math.max(c.g.map:elevation(x,z),dock.deckFloor)
   if q=="09" or c.dockMove then
    yaw=a.heading
   elseif q=="07" or q=="08" then
    local turn=q=="07" and 0 or u*u*(3-2*u)
    yaw=math.atan(target.x-x,target.z-z)+(1-turn)*1.35
   elseif look then yaw=math.atan(target.x-x,target.z-z) end
  elseif (q=="16" or q=="17") and (name=="pei" or name=="de") then
   local partner=name=="pei" and c.h.s.hero or c.h.s.actors.pei;yaw=math.atan(partner.x-x,partner.z-z);arm=name=="pei" and -23 or -6;nod=4*math.sin(t*1.4)
  elseif look then yaw=math.atan(target.x-x,target.z-z);arm=-10+6*math.sin(t*1.7);nod=3*math.sin(t*1.4)
  elseif name=="smith" then arm=-40-24*math.sin(t*2.4)
  elseif name=="vendor" or name=="farmer" then arm=-16-9*math.sin(t*1.5) end
  if not d.active then
   if not look and name=="boatman" then yaw=.48+.33*math.sin(t*.52) end
   if name=="farmer" then
    x=A.pace(n,c.g.map,x,z,.44,.7,elapsed,self.motion and not look,yaw)
    y=math.max(a.floorY or 0,c.g.map:elevation(x,z))
    yaw=n.facing or yaw
   elseif name~="boatman" or not c.dockMove then
    local from=n.socialYaw or yaw
    yaw=from+A.offsetYaw(from,yaw)*(1-math.exp(-elapsed*4))
    n.socialYaw=yaw
   end
  else n.socialYaw=nil end
  local boatMove=name=="boatman" and c.dockMove
  local edit=q=="09" and boatMove and boatMove.edit
  n.root.visible=not (d.active and d.shot[2]<=2)
   and not ((name=="pei" or name=="de") and book.wangFallen(c.g.story))
  n.root.position=V(x,y,z);n.root.angleY=math.deg(yaw)
  if n.catalogSoldier then
   n.shot=q
  elseif n.model then
   local action
   if name=="boatman" and (q=="07" or q=="08" or q=="11") then action="Gesture"
   elseif edit and edit.phase=="wake" then action="Idle"
   elseif boatMove then action=boatMove.clip
   elseif speaking==n then action="Talk" end
   if not n.root.visible or (name=="pei" or name=="de") and n.shot~=q and
     (q=="16" or q=="17" or n.shot=="16" or n.shot=="17") then
    A.reset(n,x,z)
   end
   local restart=(action=="Gesture" and n.shot~=q) or (edit and edit.restart)
   A.locomotion(n,elapsed,action,restart,boatMove and boatMove.rate)
   if edit then edit.restart=nil end
   n.shot=q
  else
   n.right.angleZ=0;n.head.angleY=0
   n.head.angleX=lean+nod;n.right.angleX=arm;n.left.angleX=lean>5 and arm*.75 or -4;n.body.angleX=lean*.25
  end
 end
 for j,a in ipairs(self.extras) do
  local pos=a.base;local phase=t*(j>=4 and 1.7 or .73)+j
  local x,z=pos[1],pos[2]
  local player=c.g.map
  local yaw=math.rad(j>=4 and 176 or j==1 and 2 or 182)
  local oldX=j==3 and x+.94*math.sin(a.pacePhase or j) or x
  local distance=(player.x-oldX)^2+(player.y-z)^2
  if j==3 then
   local resting=distance<1.55^2
   x=A.pace(a,player,x,z,.94,.73,elapsed,self.motion and not resting,
            resting and math.atan(player.x-oldX,player.y-z) or nil,j)
  else
   if distance<2.25^2 then yaw=math.atan(player.x-x,player.y-z) end
   A.face(a,yaw,elapsed)
  end
  a.root.position=V(x,.03,z)
  if a.catalogSoldier then
   a.root.y=c.g.map:elevation(a.root.x,a.root.z)
  elseif a.model then
   a.root.y=c.g.map:elevation(a.root.x,a.root.z)
   A.locomotion(a,elapsed)
  else
   Rigid.update(a,a.body,elapsed,x,z)
   a.right.angleX=-49+math.sin(phase)*30;a.head.angleY=7*math.sin(phase*.6)
  end
 end
 if self.ember then self.ember.scale=V(1,.92+.12*math.sin(t*7),1) end
 local page=c.g.story.page
 local roam=(page=="探索" or page=="声明") and not d.active and c.g.root.visible
 local inBattle=c.tactics.b~=nil and c.g.root.visible
 self.distant:update((roam or inBattle) and c.h.r.pose or nil,c.g.map,inBattle and not c.tactics.b.heroMode)
end
return Q
