local D=require("Dora")
local Story=require("story")
local C=require("registry_data")
local Campaign={};Campaign.__index=Campaign
local function pt(x,z,y)return {x,y or 0,z} end
function Campaign.new(log,savePath)
 local h=require("CamHost").new(log)
 h.chapter=true
 local self=setmetatable({h=h,log=log,played={},menu=false},Campaign)
 local g=require("game").new(log,savePath);self.g=g;g.chapterHost=self
 -- Remove the legacy camera once. The existing village update reads this adapter.
 D.Director:removeCamera(g.cam.node)
 local rig=h.r;rig.followX=nil;rig.followZ=nil;rig.safeDist=nil
 D.View.fieldOfView=52;D.View.nearPlaneDistance=.045;D.View.farPlaneDistance=180
 g.cam={node=rig.node,mode="Explore",t=1,
  switch=function()rig.mode="explore";rig.followX=nil end,
  update=function(_,dt,p)
   if not h.dir.active and not (self.tactics and self.tactics.b) then
    local a=h.s.hero;a.x,a.z,a.heading=p.x,p.z,g.angle;a.floorY=p.y
    h.s:tickActor(a,math.abs(g.vx)+math.abs(g.vz)>.1 and "walk" or "idle",h.t)
    rig:tick(dt,math.abs(g.vx)+math.abs(g.vz)>.03,0,0,not h.ui:ownsWorld())
   end
  end}
 self.actorRoot=D.Node3D();D.Director.entry:addChild(self.actorRoot)
 for _,a in pairs(h.s.actors) do a.root:removeFromParent(false);self.actorRoot:addChild(a.root) end
 h.s.root.visible=false
 self.labWorld=h.s.world;h.r.stage={hero=h.s.hero,blocks={},world=g.native.world}
 local names={boatman="boat",pei="pei",de="de",uncle="uncle",vendor="merchant",smith="smith",farmer="farmer",resident="keeper",instructor="de"}
 for key,id in pairs(names) do
  local a=h.s.actors[key];local pos=C.targets[id].point
  a.x=pos[1]+(key=="instructor" and 1.4 or 0);a.z=pos[2];h.s:tickActor(a,"idle",0)
  g.registry.items[id].node.visible=false
 end
 local hall=C.buildings["ancestral-main"];local boat=C.targets.boat.point;local yard=C.targets.de.point
 local uncle=C.targets.uncle.point;local pei=C.targets.pei.point
 local base=require("CamShots").marks;local marks={};for id,p in pairs(base) do marks[id]=p end
 marks.dock=pt(C.spawn[1],C.spawn[2]);marks.boatman=pt(boat[1],boat[2]);marks.boat=pt(boat[1]-.8,boat[2]+1.1)
 marks.pair=pt((boat[1]+C.spawn[1])/2,(boat[2]+C.spawn[2])/2)
 -- The source berth is a flat pad; add a removable filming boat on its approved axis.
 local berth=C.variants.berth.bounds;marks.boat=pt((berth[1][1]+berth[2][1])/2,(berth[1][3]+berth[2][3])/2)
 marks.boat=pt(49.8,53.8)
 marks.hall=pt(hall.threshold[1],hall.threshold[2]-1.75)
 marks.inside=pt(hall.center[1],hall.center[2]+1.0)
 marks.pei=pt(pei[1],pei[2]);marks.de=pt(yard[1],yard[2]);marks.yard=pt(yard[1]+1.4,yard[2])
 marks.bridge=pt(77.24727,70.05123);marks.closing=pt(uncle[1],uncle[2])
 marks.inside=pt(hall.center[1],hall.center[2],.28)
 marks.pei=pt(marks.inside[1],marks.inside[3]-.65,.28)
 h.dir.marks=marks;h.dir.variants={}
 local function angles(index,eye,finish,at)
  local q={table.unpack(require("CamShots").shots[index])};q[6],q[7],q[8]=eye,finish,at;h.dir.variants[index]=q
 end
 angles(3,{1.15,.81,1.85},{1.10,.77,1.80},{0,.47,.06})
 angles(4,{.49,.35,.55},{.46,.33,.53},{0,.045,0})
 angles(6,{.25,.20,.34},{.23,.18,.31},{0,.008,0})
 angles(8,{-1.2,1.03,1.70},{.75,1.04,1.72},{0,.58,0})
 angles(7,{-2.9,1.26,3.65},{-2.35,1.22,3.62},{0,.21,0})
 angles(8,{-1.31,.95,2.12},{-1.29,.95,2.12},{-.12,.64,-.05})
 angles(9,{-1.46,.75,1.85},{-1.55,1.00,2.24},{.12,.43,.18})
 angles(19,{2.5,1.40,2.7},{2.1,1.45,2.64},{0,.6,0})
 for i,seconds in pairs({[3]=3.54,[7]=2.4,[8]=2.45,[9]=7.55,[15]=1.35,[19]=2.8}) do
  if not h.dir.variants[i] then h.dir.variants[i]={table.unpack(require("CamShots").shots[i])} end
  h.dir.variants[i][5]=seconds
 end
 angles(14,{4.8,2.7,7.4},{3.7,2.1,6.6},{0,1.8,-.4})
 angles(15,{2.9,.95,5.6},{2.55,.90,4.8},{0,2.96,1.15})
 angles(16,{-.35,1.05,1.6},{-.1,.96,1.46},{0,.67,-.59})
 angles(17,{1.05,.96,1.30},{.88,.92,1.26},{0,.74,0})
 angles(18,{1.10,1.05,1.65},{1,.97,1.52},{0,.7,0})
 h.dir.placement=function(_,q)
  local future=q[2]<=2;D.Director.clearColor=D.Color(future and 0xff716460 or 0xffd9d5bf);h.s.root.visible=future;g.root.visible=not future
  if not future then
   local a=h.s.hero;a.x,a.z,a.heading=g.map.x,g.map.y,g.angle;a.floorY=g.map.z
   if q[1]=="10" or q[1]=="11" or q[1]=="12" then
    local b=h.s.actors.boatman
    marks.boatman=pt(b.x,b.z,b.floorY or 0)
    marks.pair=pt((a.x+b.x)/2,(a.z+b.z)/2);a.heading=math.atan(b.x-a.x,b.z-a.z)
    b.heading=math.atan(a.x-b.x,a.z-b.z);h.s:tickActor(b,"listen",0)
    local dx,dz=b.x-a.x,b.z-a.z;local sep=math.max(.1,math.sqrt(dx*dx+dz*dz));dx,dz=dx/sep,dz/sep
    local nx,nz=-dz,dx;if nz<0 then nx,nz=-nx,-nz end
    local function eye(radius,height,bias)return {nx*radius+dx*bias,height,nz*radius+dz*bias} end
    local shot={table.unpack(q)}
    if q[3]=="pair" then
     local radius=math.max(2.25,sep*1.12)
     shot[6]=eye(radius,1.07,.16);shot[7]=q[1]=="12" and shot[6] or eye(radius-.12,1.01,.05)
    else
     shot[6]={-dx*(sep+.46)+nx*.36,1.02,-dz*(sep+.46)+nz*.36}
     shot[7]={shot[6][1]+nx*.09,.97,shot[6][3]+nz*.09}
    end
    h.dir.shot=shot
   end
   if q[1]=="16" or q[1]=="17" then
    -- A rehearsal double inside the hall; NPC interaction coordinates stay fixed.
    local host=h.s.actors.pei;host.x,host.z=marks.inside[1],marks.inside[3]-.65;host.floorY=.28;h.s:tickActor(host,"listen",0)
    local de=h.s.actors.de;de.x,de.z,de.floorY=marks.inside[1]+.61,marks.inside[3]-.82,.28;h.s:tickActor(de,"listen",0)

   end
  else h.s.hero.floorY=0 end
 end
 self.actorSchedule=names
 self.panel=require("CamChapterPanel")(g)
 self.tactics=require("BattleTactics").new(self);h.battleTactics=self.tactics
 h.r.goal.yaw=2.8;h.r.yaw=2.8;h.r.delay=2.05;h.r.pitch=.275;h.r.goal.pitch=.275;h.r.offset=.72;h.r.dist=3.9;h.r.goal.dist=3.9
 g:tick(0,0,0);g.registry.items.player.node.visible=false
 require("ChapterIntegration").install(self)
 return self
end
function Campaign:scene(first,last,after)
 self.h.caption.node.visible=true
 if self.h.dir:start(first,last) then self.after=after;self.log("cutscene "..first.."-"..last.." story="..self.g.story.step) end
end
function Campaign:finishScene()
 local h,g=self.h,self.g
 D.Director.clearColor=D.Color(0xffd9d5bf)
 h.s.root.visible=false;g.root.visible=true
 local bp=C.targets.boat.point;local boat=h.s.actors.boatman;if h.dir.i==9 then
  local dx,dz=bp[1]-g.map.x,bp[2]-g.map.y;local d=math.max(.01,math.sqrt(dx*dx+dz*dz))
  boat.x,boat.z=g.map.x+dx/d*1.03,g.map.y+dz/d*1.03
 end
 h.dir.marks.boatman=pt(boat.x,boat.z);h.s:tickActor(boat,"idle",0)
 local pei=C.targets.pei.point;local a=h.s.actors.pei;a.x,a.z,a.floorY=pei[1],pei[2],0;h.s:tickActor(a,"idle",0)
 local de=C.targets.de.point;local d=h.s.actors.de;d.x,d.z,d.floorY=de[1],de[2],0;h.s:tickActor(d,"idle",0)
 local callback=self.after;self.after=nil;if callback then callback() end
 h.ui:flush()
end
function Campaign:tick(dt,i,draw)
 local g,h=self.g,self.h;local s=g.story;h.t=h.t+dt
 if not h.dir.active and not self.tactics.b then
  local boat=h.s.actors.boatman;local bp=C.targets.boat.point
  if s.step>1 then local k=1-math.exp(-dt*.58);boat.x,boat.z=boat.x+(bp[1]-boat.x)*k,boat.z+(bp[2]-boat.z)*k end
  for actor,id in pairs(self.actorSchedule) do
   if actor~="instructor" and actor~="boatman" then local p=g:target(id).point;local a=h.s.actors[actor];a.x,a.z=p[1],p[2] end
  end
  local p=g:target("scout").point;local scout=g.registry.items.scout.node;scout.position=D.Vec3(p[1],g.map:elevation(p[1],p[2]),p[2])
  local u=g:target("uncle").point;h.dir.marks.closing=pt(u[1],u[2])
 end
 if self.lastStory~=s then self.played={};self.lastStory=s end
 if self.tactics:frame(dt,i,draw) then return end
 if h.dir.active then
  h.caption.node.visible=true
  if draw and h.dir.waiting and h.dir.shot[1]=="12" then
   local UI=require("ImGui")
   UI.Begin("回应船家",{"AlwaysAutoResize","NoSavedSettings"},function()
    if UI.Button("问去街市的路") then self.boatReply="沿岸走，到石桥就是街市。";i.interact=true end
    UI.SameLine();if UI.Button("谢过船家") then self.boatReply="船家点了点头，把船缆系紧。";i.interact=true end
   end)
  end
  if i.skip then h.dir:finish("chapter skip")
  elseif h.ui:ownsWorld() or h.ui.page=="dialogue" then
   if h.dir.waiting and i.interact then h.dir:advance() else h.dir:update(dt) end
  end
  h.caption:update()
  if not h.dir.active then self:finishScene();h.caption.node.visible=false;if self.boatReply then s.last=self.boatReply;self.boatReply=nil end end
  return
 end
 if draw and h.ui.page~="hud" then require("ChapterPages")(self) end
 if draw and not self.menu and h.ui:ownsWorld() and s.page~="序章" then self.panel() end
 -- UI ownership is sampled after drawing so the opening click never initiates a drag.
 local world=h.ui:ownsWorld() and not (draw and g.panelHover)
 if i.back and h.ui.page~="hud" then h.ui:setPage("hud");world=false
 elseif i.back and s.page~="声明" then
  if self.menu then self.menu=false else self.menu=true end
  h.ui:flush();world=false
 end
 if self.menu then
  if draw then
   local UI=require("ImGui");UI.Begin("章节进度",{"AlwaysAutoResize","NoSavedSettings"},function()
    if UI.Button("设置") then self.menu=false;h.ui:setPage("settings") end
    if UI.Button("回到游戏") then self.menu=false;h.ui:flush() end
    UI.SameLine();if UI.Button("返回标题") then self:title() end
   end)
  end
  return
 end
 if s.page=="序章" then
  self:scene(1,9,function()if s.page=="序章" then s:advanceIntro() end end);return
 end
 local key=s.page..s.step
 if s.page=="交谈" and not self.played[key] then
  local range=({[1]={10,12},[5]={14,17},[6]={18,19},[14]={20,21}})[s.step]
  self.played[key]=true
  if range then self:scene(range[1],range[2]);return end
  local target=g:target(Story.nodes[s.step][2])
  if target then
   h.dir.marks.contact=pt(target.point[1],target.point[2])
   if s.step~=7 and s.step~=8 then self:scene(22,22);return end
  end
 end
 local dx,dy,w,r,f=h.ui:consume(i)
 if not world or (s.page~="探索" and s.page~="演练") then dx,dy,w,r,f=0,0,0,0,0 end
 if world and (s.page=="探索" or s.page=="演练") then
  if i.guide then if g.route then g.route=nil else g:guide() end end
  if i.reset then h.r.goal.yaw=g.angle+math.pi;h.r.inactive=0 end
  if i.window then g:operate("window") end
  if i.aid and s.battle then s.battle:intent(g.sector or 1) end
 end
 if world and i.interact then if not g:interact() and s.page=="探索" then g:operate("door") end end
 h.r:input(dx,dy,w);local x,z=h.r:axis(r,f)
 if not h.ui:ownsWorld() and g.route then self.heldRoute=g.route;g.route=nil
 elseif h.ui:ownsWorld() and self.heldRoute then g.route=self.heldRoute;self.heldRoute=nil end
 g:tick(dt,x,z);g.registry.items.player.node.visible=false
 if s.page=="探索" and not self.played.bridge and (g.map.x-77.24727)^2+(g.map.y-70.05123)^2<6 then
  self.played.bridge=true -- Bankside activity is visible without taking control.
 end
 h.caption.node.text="";h.caption.node.visible=h.dir.active or h.ui.page~="hud"
 if h.ui.page~="hud" then h.caption:update() end
end
function Campaign:title()
 if self.tactics.b then self.tactics:finish() end
 self.menu=false;self.heldRoute=nil;local g=self.g
 g:setOpenParts({},{});g.angle=0;g.route=nil;g.vx,g.vz=0,0;g.story=Story.new();g.map.x,g.map.y=table.unpack(C.spawn);g.map.z=g.map:elevation(g.map.x,g.map.y)
 self.h.ui:setPage("hud");self.h.ui:flush()
end
function Campaign:close()
 if self.tactics.b then self.tactics:finish() end
 local g,h=self.g,self.h
 -- Game.close owns the active camera removal; the lab shell owns its own static world.
 g:close();h.caption.node:removeFromParent();h.listener:removeFromParent();h.s:close();self.actorRoot:removeFromParent()
 D.View.fieldOfView,D.View.nearPlaneDistance,D.View.farPlaneDistance,D.Director.clearColor=table.unpack(h.old)
end
return Campaign