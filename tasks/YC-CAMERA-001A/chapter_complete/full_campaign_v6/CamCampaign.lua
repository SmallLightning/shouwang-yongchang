local D=require("Dora")
local Startup=require("CampaignStartup")
local Story=require("story")
local Dialogue=require("DialogueActors")
local C=require("registry_data")
local dock=require("DockBerth")
local dockApproach=require("DockApproach")
local canopy=require("CanopyCamera")
local Guide=require("ExplorationGuide")
local Campaign={};Campaign.__index=Campaign
local function pt(x,z,y)return {x,y or 0,z} end
local function boatDialogueEye(dx,dz,close)
 local sep=math.sqrt(dx*dx+dz*dz)
 if sep<.10 then return {-2.16,1.29,-1.20} end
 local fx,fz=dx/sep,dz/sep
 local sx,sz=-fz,fx
 -- Film from the side clear of the dock marker and drying rack.
 if sx*.874+sz*.486>0 then sx,sz=-sx,-sz end
 local lateral=math.max(close and 2.20 or 2.45,sep*.98)
 local shoulder=close and 1.05 or .40
 return {sx*lateral-fx*shoulder,1.29,sz*lateral-fz*shoulder}
end
function Campaign.new(log,savePath)
 local h=require("CamHost").new(log)
 require("FutureGate").install(h.s)
 Startup.checkpoint()
 require("FutureCourtyard").install(h.s)
 Startup.checkpoint()
 require("SiegeDressing").install(h.s)
 Startup.checkpoint()
 h.chapter=true
 local self=setmetatable({h=h,log=log,played={},menu=false},Campaign)
 local scenery=require("V6Scene")
 local g=require("game").new(log,savePath);self.g=g;g.chapterHost=self
 h.dir.siegeSound=function(id) require("ChapterAudioRouter").dispatch(self,id) end
 -- Remove the legacy camera once. The existing village update reads this adapter.
 D.Director:removeCamera(g.cam.node)
 local rig=h.r;rig.followX=nil;rig.followZ=nil;rig.safeDist=nil
 D.View.fieldOfView=52;D.View.nearPlaneDistance=.045;D.View.farPlaneDistance=420
 g.cam={node=rig.node,mode="Explore",t=1,
  switch=function()rig.mode="explore";rig.followX=nil end,
  update=function(_,dt,p)
   if not h.dir.active and not (self.tactics and self.tactics.b) then
    local a=h.s.hero;a.x,a.z,a.heading=p.x,p.z,g.angle;a.floorY=p.y
    h.s:tickActor(a,g.motion.speed>.1 and "walk" or "idle",h.t)
    rig:tick(dt,g.motion.speed>.03,0,0,not h.ui:ownsWorld())
   end
  end}
 self.actorRoot=D.Node3D();D.Director.entry:addChild(self.actorRoot)
 for _,a in pairs(h.s.actors) do a.root:removeFromParent(false);self.actorRoot:addChild(a.root) end
 h.s.root.visible=false
 h.r.stage={hero=h.s.hero,blocks={},world=g.native.world,doors=g.doorwork,
  cameraFloor=function(x,z) return g.map:elevation(x,z) end}
 local names={boatman="boat",pei="pei",de="de",uncle="uncle",vendor="merchant",smith="smith",farmer="farmer",resident="keeper",instructor="de"}
 for key,id in pairs(names) do
  local a=h.s.actors[key];local pos=key=="boatman" and dock.station or C.targets[id].point
  a.x=pos[1]+(key=="instructor" and 1.4 or 0);a.z=pos[2];h.s:tickActor(a,"idle",0)
  g.registry.items[id].node.visible=false
 end
 local hall=C.buildings["ancestral-main"];local boat=dock.station;local yard=C.targets.de.point
 local uncle=C.targets.uncle.point;local pei=C.targets.pei.point
 local base=require("CamShots").marks;local marks={};for id,p in pairs(base) do marks[id]=p end
 marks.dock=pt(C.spawn[1],C.spawn[2]);marks.boatman=pt(boat[1],boat[2]);marks.boat=pt(boat[1]-.8,boat[2]+1.1)
 marks.pair=pt((boat[1]+C.spawn[1])/2,(boat[2]+C.spawn[2])/2)
 -- The source berth is a flat pad; add a removable filming boat on its approved axis.
 local berth=C.variants.berth.bounds;marks.boat=pt((berth[1][1]+berth[2][1])/2,(berth[1][3]+berth[2][3])/2)
 marks.boat=pt(dock.skiff[1],dock.skiff[3])
 marks.hall=pt(hall.threshold[1],hall.threshold[2]-1.75)
 marks.inside=pt(hall.center[1],hall.center[2]+1.0)
 marks.pei=pt(pei[1],pei[2]);marks.de=pt(yard[1],yard[2]);marks.yard=pt(yard[1]+1.4,yard[2])
 marks.bridge=pt(84.14959,61.0929,1.5);marks.closing=pt(uncle[1],uncle[2])
 marks.inside=pt(hall.center[1],hall.center[2],.28)
 marks.pei=pt(marks.inside[1],marks.inside[3]-.65,.28)
 h.dir.marks=marks;h.dir.variants={}
 local function angles(index,eye,finish,at)
  local q={table.unpack(require("CamShots").shots[index])};q[6],q[7],q[8]=eye,finish,at;h.dir.variants[index]=q
 end
 angles(3,{1.46,.88,-1.36},{1.34,.80,-1.22},{.06,.48,.14})
 angles(4,{-.49,.35,-.55},{-.46,.33,-.53},{0,.045,0})
 angles(6,{-.36,.23,-.43},{-.33,.21,-.39},{0,.015,0})
 angles(7,{-2.9,1.26,3.65},{-2.35,1.22,3.62},{0,.21,0})
 angles(8,{-1.31,.95,2.12},{-1.29,.95,2.12},{-.12,.64,-.05})
 angles(9,{-1.46,.75,1.85},{-1.55,1.00,2.24},{.12,.43,.18})
 angles(19,{2.5,1.40,2.7},{2.1,1.45,2.64},{0,.6,0})
 for i,seconds in pairs({[3]=3.84,[7]=2.4,[8]=2.45,[9]=7.55,[15]=1.85,[19]=2.8}) do
  if not h.dir.variants[i] then h.dir.variants[i]={table.unpack(require("CamShots").shots[i])} end
  h.dir.variants[i][5]=seconds
 end
 angles(14,{3.8,2.25,7.1},{3.35,2.08,6.6},{0,1.32,-.4})
 angles(15,{2.1,1.48,4.85},{1.50,1.34,3.8},{0,1.20,-.4})
 angles(16,{.72,1.15,2.28},{.64,1.08,2.13},{-.25,.63,-.30})
 angles(17,{-.43,1.01,1.78},{-.40,.97,1.68},{.03,.72,0})
 angles(18,{1.10,1.05,1.65},{1,.97,1.52},{0,.7,0})
 h.dir.campaign=self
 local advanceShot=h.dir.advance
 function h.dir:advance()
  local strike=self.memory and self.memory.strike
  if self.i==3 and strike and not strike.hit then self.log("prologue spear missed its coat anchor") end
  -- The breathing seam and native playback can outlast the nominal cut.
  if self.shot[1]=="09" and ((self.visualHero and not self.visualHero:wakeSettled()) or not dockApproach.ready(self.campaign)) then return end
  advanceShot(self)
 end
 h.dir.placement=function(dir,q)
  local future=q[2]<=2;D.Director.clearColor=D.Color(future and 0xff8e9ca9 or 0xffd9d5bf);h.s.root.visible=future;g.root.visible=not future
  if not future then
   local a=h.s.hero;a.x,a.z,a.heading=g.map.x,g.map.y,g.angle;a.floorY=g.map.z
   if q[1]=="07" or q[1]=="08" then
    dockApproach.reset(self)
    local b=h.s.actors.boatman
    marks.boatman=pt(b.x,b.z,b.floorY or 0)
    if self.dressing and self.dressing.actors and self.dressing.actors.boatman then
     local ba=self.dressing.actors.boatman
     ba.root.visible=true;ba.root.position=D.Vec3(b.x,b.floorY or 0,b.z);ba.root.angleY=math.deg(b.heading or 0)
    end
   end
   if q[1]=="09" then
    local duration=dockApproach.beginIntro(self)
    if duration then
     local shot={table.unpack(q)};shot[5]=duration
     dir.shot=shot
    end
   end
   if q[1]=="10" or q[1]=="11" or q[1]=="12" then
    local b=h.s.actors.boatman
    marks.boatman=pt(b.x,b.z,b.floorY or 0)
    marks.pair=pt((a.x+b.x)/2,(a.z+b.z)/2);a.heading=math.atan(b.x-a.x,b.z-a.z)
    b.heading=math.atan(a.x-b.x,a.z-b.z);h.s:tickActor(b,"listen",0)
    local frame=self:contactPose(true)
    local e=frame and {frame[1]-marks.pair[1],frame[2],frame[3]-marks.pair[3]} or boatDialogueEye(b.x-a.x,b.z-a.z,q[1]=="11")
    local shot={table.unpack(q)}
    shot[6]=e;shot[7]={e[1]*.98,e[2]-.025,e[3]*.98};shot[8]={0,.77,0}
    h.dir.shot=shot
   end
   if q[1]=="22" then
    local frame=self:contactPose(false)
    if frame then
     marks.contact=pt(frame[4],frame[6],frame[5])
     local shot={table.unpack(q)}
     shot[6]={frame[1]-frame[4],frame[2]-frame[5],frame[3]-frame[6]}
     shot[7]=shot[6];shot[8]={0,0,0}
     dir.shot=shot
    end
    self:faceDialoguePartner()
   end
   if q[1]=="16" or q[1]=="17" then
    -- A rehearsal double inside the hall; NPC interaction coordinates stay fixed.
    a.x,a.z,a.floorY=marks.inside[1]-.72,marks.inside[3]+.18,.28
    a.heading=math.atan(marks.pei[1]-a.x,marks.pei[3]-a.z)
    local host=h.s.actors.pei;host.x,host.z=marks.inside[1],marks.inside[3]-.65;host.floorY=.28;h.s:tickActor(host,"listen",0)
    local de=h.s.actors.de;de.x,de.z,de.floorY=marks.inside[1]+1.12,marks.inside[3]-.91,.28;h.s:tickActor(de,"listen",0)

   end
  else
   h.s.hero.floorY=0
   h.s.hero.heading=math.pi
   if dir.memory then require("SiegeMemory").place(dir.memory,dir.i,q[5],dir.visualHero) end
  end
 end
 self.actorSchedule=names
 self.panel=require("CamChapterPanel")(g)
 self.tactics=require("BattleTactics").new(self);h.battleTactics=self.tactics
 h.r.goal.yaw=2.8;h.r.yaw=2.8;h.r.auto=false;h.r.pitch=.275;h.r.goal.pitch=.275;h.r.offset=.72;h.r.dist=3.9;h.r.goal.dist=3.9
 g:tick(0,0,0);g.registry.items.player.node.visible=false
 Startup.phase("布置场景")
 require("ChapterIntegration").install(self)
 Startup.checkpoint()
 require("CampaignWorld").install(self)
 Startup.checkpoint()
 require("Homestead").install(self)
 Startup.checkpoint()
 require("V3World").install(self)
 Startup.checkpoint()
 self.fx=require("EffekManager").new()
 require("V5Site").install(self)
 Startup.checkpoint()
 require("ChapterAtmosphere").install(self)
 Startup.checkpoint()
 scenery.install(self)
 -- These small models are shared by every battle. Leave the large tactical map on demand.
 require("BattleField").prepareAssets()
 Startup.phase("准备交互")
 require("VillageBodies").install(self)
 return self
end
function Campaign:contactPose(useBoatFrame)
 local g=self.g
 local role=Dialogue.resolve(g)
 if role and role.hero then
  local target=Story.nodes[g.story.step]
  if target and target[2]~="uncle" then role=Dialogue.named(g.story,g:target(target[2]).name) end
 end
 local actor=Dialogue.actor(self,role)
 local root=actor and actor.root
 if not root then return end
 local dx,dz=root.x-g.map.x,root.z-g.map.y
 local distance=math.sqrt(dx*dx+dz*dz)
 if distance<.12 or distance>4.4 then return end
 local x,z=(root.x+g.map.x)*.5,(root.z+g.map.y)*.5
 local floor=(root.y+g.map.z)*.5
 local fx,fz=dx/distance,dz/distance
 local sx,sz=-fz,fx
 local best,score
 local function crosses(n,clearance,ex,ez,px,pz)
  if n==root or not n.visible then return false end
  local dx,dz=px-ex,pz-ez
  local t=math.max(0,math.min(.95,((n.x-ex)*dx+(n.z-ez)*dz)/(dx*dx+dz*dz)))
  return (n.x-ex-dx*t)^2+(n.z-ez-dz*t)^2<clearance^2
 end
 local nearby={self.templeKin,self.dialogueGuest,self.worksiteGuard}
 for _,n in pairs(self.dressing.actors) do nearby[#nearby+1]=n end
 local trees={}
 for id,item in pairs(g.registry.items) do
  if item.node and item.node.visible and (id:find("tree",1,true) or id:find("willow",1,true) or id:find("canopy",1,true)) then
   trees[#trees+1]=item.node
  end
 end
 -- Fixed unobstructed two-shot candidates independent of the player's exploration camera angle.
 local candidates={
  { 1, 2.35, .42, 1.38,  0},
  {-1, 2.35, .42, 1.38,  2},
  { 1, 1.95, .36, 1.36,  6},
  {-1, 1.95, .36, 1.36,  8},
  { 1, 2.15, -.45, 1.44, 14},
  {-1, 2.15, -.45, 1.44, 16},
  { 1, 1.60, .28, 1.38, 24},
  {-1, 1.60, .28, 1.38, 26},
 }
 -- Decorative tree canopies have no gameplay colliders. Check the actual
 -- head/chest sightlines and the end of the short dolly on the dock.
 local function canopyClear(ax,ay,az,ex,ey,ez)
  local dx,dy,dz=ex-ax,ey-ay,ez-az
  local d=math.sqrt(dx*dx+dy*dy+dz*dz)
  return d<.001 or canopy.limit(ax,ay,az,dx/d,dy/d,dz/d,d)>=d-.001
 end
 local function boatSightlines(ex,ey,ez)
  return canopyClear(root.x,root.y+.87,root.z,ex,ey,ez)
   and canopyClear(g.map.x,g.map.z+.87,g.map.y,ex,ey,ez)
   and canopyClear(x,floor+.77,z,ex,ey,ez)
 end
 local function canFrame(ex,ey,ez)
  if g.native:hit(ex,ey,ez,root.x,root.y+.86,root.z)
   or g.native:hit(ex,ey,ez,g.map.x,g.map.z+.88,g.map.y)
   or g.native:hit(ex,ey,ez,x,floor+.95,z) then return false end
  return not useBoatFrame or (boatSightlines(ex,ey,ez)
   and boatSightlines(x+(ex-x)*.98,ey-.025,z+(ez-z)*.98))
 end
 local radiusScale=math.max(1,distance/2.4)
 for _,cand in ipairs(candidates) do
  local side,rad,shift,eyeH,basePenalty=table.unpack(cand)
  local r=rad*radiusScale
  local ex,ey,ez=x+sx*r*side-fx*shift,floor+eyeH,z+sz*r*side-fz*shift
  if canFrame(ex,ey,ez) then
   local pen=basePenalty
   for _,n in ipairs(nearby) do
    if crosses(n.root,.42,ex,ez,root.x,root.z) or crosses(n.root,.42,ex,ez,g.map.x,g.map.y) then pen=pen+120 end
   end
   for _,tr in ipairs(trees) do
    if (tr.x-ex)^2+(tr.z-ez)^2<2.25^2 or crosses(tr,1.35,ex,ez,x,z) then pen=pen+600 end
   end
   local board=self.dialogueBoard
   if board and (crosses(board.node,board.radius+.12,ex,ez,root.x,root.z)
    or crosses(board.node,board.radius+.12,ex,ez,g.map.x,g.map.y)) then pen=pen+500 end
   if not score or pen<score then best,score={ex,ey,ez,x,floor+.82,z},pen end
  end
 end
 if not best and useBoatFrame then
  -- Prefer a slightly higher or tighter double shot over a foliage-heavy side.
  for _,height in ipairs({1.63,1.88}) do
   for _,range in ipairs({2.25,-2.25,1.65,-1.65}) do
    local ex,ey,ez=x+sx*range-fx*.25,floor+height,z+sz*range-fz*.25
    if canFrame(ex,ey,ez) then return {ex,ey,ez,x,floor+.82,z} end
   end
  end
 end
 if not best then
  -- Safe close elevated fallback so dialogue never stays stuck behind a wall at the player's exploration view.
  best={x+sx*1.45-fx*.25,floor+1.62,z+sz*1.45-fz*.25,x,floor+.82,z}
 end
 return best
end
function Campaign:faceDialoguePartner()
 local role=Dialogue.resolve(self.g)
 local partner=Dialogue.actor(self,role)
 if not partner and role and role.hero and self.g.story.step==1 then partner=self.dressing.actors.boatman end
 if not partner or not partner.root.visible then return end
 local hero=self.h.s.hero
 local dx,dz=partner.root.x-hero.x,partner.root.z-hero.z
 if dx^2+dz^2>=.12^2 and dx^2+dz^2<4.4^2 then hero.heading=math.atan(dx,dz) end
end

function Campaign:holdDialogueCamera()
 if not self.dialogueOrbit then
  self.dialogueOrbit=self.h.r:snapshot()
  self.dialoguePose=self:contactPose(self.g.story.step==1 and not self.g.uiState.roadText)
 end
 if self.dialoguePose then self.h.r:look(self.dialoguePose) end
 self:faceDialoguePartner()
end

function Campaign:completeDirectedScene(reply)
 self:finishScene()
 if reply and self.g.story.page=="交谈" and self.g.story.step==1 then self.g.story.last=reply end
end

function Campaign:advanceDialogueChoice(reply)
 self.h.dir:advance()
 if not self.h.dir.active then self:completeDirectedScene(reply) end
end

function Campaign:scene(first,last,after)
 self.h.caption.node.visible=true
 if self.g.story.page=="交谈" then self.g.marker.visible=false end
 if self.h.dir:start(first,last) then self.after=after;self.log("cutscene "..first.."-"..last.." story="..self.g.story.step) end
end
function Campaign:finishScene()
 local h,g=self.h,self.g
 self.lastJadeShot=nil;if self.fx then self.fx:clear() end
 D.Director.clearColor=D.Color(0xffd9d5bf)
 h.s.root.visible=false;g.root.visible=true
 if g.story.page=="序章" then dockApproach.finishIntro(self) end
 local boat=h.s.actors.boatman
 h.dir.marks.boatman=pt(boat.x,boat.z,boat.floorY);h.s:tickActor(boat,"idle",0)
 local pei=C.targets.pei.point;local a=h.s.actors.pei;a.x,a.z,a.floorY=pei[1],pei[2],0;h.s:tickActor(a,"idle",0)
 local de=C.targets.de.point;local d=h.s.actors.de;d.x,d.z,d.floorY=de[1],de[2],0;h.s:tickActor(d,"idle",0)
 local callback=self.after;self.after=nil;if callback then callback() end
 h.ui:flush()
end
function Campaign:tick(dt,i,draw)
 local g,h=self.g,self.h;local s=g.story;h.t=h.t+dt
 local shotId=h.dir.active and h.dir.shot and h.dir.shot[1] or nil
 if (shotId=="04" or shotId=="05" or shotId=="06") and self.fx then
  local a=h.s.hero
  local jp=h.dir.visualHero and h.dir.visualHero:worldAnchor("Jade") or {a.x+.34,(a.floorY or 0)+.21,a.z+.1}
  if shotId~=self.lastJadeShot then
   self.fx:play("jade_converge",jp[1],jp[2],jp[3],shotId=="05" and "prologue_rewind" or "prologue_jade")
  else
   self.fx:move3D("jade_converge",jp[1],jp[2],jp[3])
  end
 end
 self.lastJadeShot=shotId
 if not h.dir.active and not self.tactics.b then
  if s.page=="探索" and s.step>=2 then dockApproach.returnHome(self,dt) end
  for actor,id in pairs(self.actorSchedule) do
   if actor~="instructor" and actor~="boatman" then local p=g:target(id).point;local a=h.s.actors[actor];a.x,a.z=p[1],p[2] end
  end
  local p=g:target("scout").point;local scout=g.registry.items.scout.node;scout.position=D.Vec3(p[1],g.map:elevation(p[1],p[2]),p[2])
  local u=g:target("uncle").point;h.dir.marks.closing=pt(u[1],u[2])
 end
 local inDialogue=s.page=="交谈" or g.uiState.roadText
 if self.dialogueOrbit and (not inDialogue or self.lastStory~=s) then
  h.r:restore(self.dialogueOrbit);self.dialogueOrbit,self.dialoguePose=nil,nil
 end
 if self.lastStory~=s then self.played={};self.lastStory=s end
 if self.tactics:frame(dt,i,draw) then return end
 if h.dir.active then
  h.caption.node.visible=true
  if i.skip then h.dir:finish("chapter skip")
  elseif h.ui:ownsWorld() or h.ui.page=="dialogue" then
   if h.dir.waiting and i.interact then
    h.dir:advance()
    if not h.dir.active then
     self:completeDirectedScene("沿岸走，到石桥就是街市。");h.caption.node.visible=false;return
    end
   else
    if shotId=="09" then dockApproach.stepIntro(self,dt) end
    h.dir:update(dt)
    if h.dir.active and h.dir.shot[1]=="09" then dockApproach.camera(self) end
   end
  end
  h.caption:update()
  if not h.dir.active then self:completeDirectedScene();h.caption.node.visible=false end
  return
 end
 local ownsWorld=h.ui:ownsWorld()
 local world=ownsWorld and not (draw and g.panelHover)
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
 if not world or g.uiState.roadText or (s.page~="探索" and s.page~="演练") then dx,dy,w,r,f=0,0,0,0,0 end
 if world and not g.uiState.roadText and (s.page=="探索" or s.page=="演练") then
  if i.guide then Guide.toggle(self) end
  if i.reset then h.r.goal.yaw=g.angle+math.pi;h.r.inactive=0 end
  if i.window then g:operate("window") end
  if i.aid and s.battle then s.battle:intent(g.sector or 1) end
 end
 if ownsWorld and i.interact and not g.uiState.roadText then
  local displayedDoor=draw and self.hudDoorId or nil
  if s.page=="探索" and (world or displayedDoor) then
   require("FieldActions").useSelected(self,displayedDoor)
  elseif world and s.page~="探索" then g:interact() end
 end
 h.r:input(dx,dy,w);local x,z=h.r:axis(r,f)
 if not h.ui:ownsWorld() and g.route then self.heldRoute=g.route;g.route=nil
 elseif h.ui:ownsWorld() and self.heldRoute then g.route=self.heldRoute;self.heldRoute=nil end
 Guide.update(self,x,z,world and not g.uiState.roadText)
 g:tick(dt,x,z);g.registry.items.player.node.visible=false
 if s.page=="探索" and not self.played.bridge and (g.map.x-77.24727)^2+(g.map.y-70.05123)^2<6 then
  self.played.bridge=true -- Bankside activity is visible without taking control.
 end
 if s.page=="声明" then
  h.r:look({56.5,3.1,65.2,48.4,.65,53.8})
 elseif s.page=="交谈" or g.uiState.roadText then
  self:holdDialogueCamera()
 end
 h.caption.node.text="";h.caption.node.visible=h.dir.active or h.ui.page~="hud"
 if h.ui.page~="hud" then h.caption:update() end
end
function Campaign:practice()
 local g=self.g
 self.chapterSlot=g.savePath
 g.savePath=D.Path(g.savePath:gsub("[^/\\]+$",""),"battle-practice.sav")
 local s=Story.new();g.story=s;s:advanceIntro();s:advanceIntro();s:advanceIntro("")
 s.step,s.day=13,3;local p=g:target("pei").point
 g.map.x,g.map.y=p[1]+.6,p[2];g.map.z=g.map:elevation(g.map.x,g.map.y)
 assert(g:interact() and g:interact())
 self.tactics:begin(s.battle)
end
function Campaign:title()
 self.h.s.root.visible=false;self.g.root.visible=true
 if self.chapterSlot then self.g.savePath=self.chapterSlot;self.chapterSlot=nil end
 if self.tactics.b then self.tactics:finish() end
 if self.homeOriginal and not self.memoryReturn then self.g.savePath=self.homeOriginal;self.homeOriginal=nil end
 if self.memoryReturn then self.g.savePath=self.memoryReturn;self.memoryReturn=nil end
 self.homeMenu=nil;self.replayEnds=nil;self.returnAfterFilm=nil;self.returnAfterBattle=nil
 self.menu=false;self.heldRoute=nil;Guide.cancel(self);local g=self.g
 g:setOpenParts({},{});g.angle=0;g.route=nil;g.vx,g.vz=0,0;g.story=Story.new();g.map.x,g.map.y=table.unpack(C.spawn);g.map.z=g.map:elevation(g.map.x,g.map.y)
 dockApproach.reset(self)
 self.h.ui:setPage("hud");self.h.ui:flush()
end
function Campaign:close()
 self.fx:close()
 if self.tactics.b then self.tactics:finish() end
 local g,h=self.g,self.h
 -- Game.close releases the shared campaign camera.
 g:close();h.caption.node:removeFromParent();h.listener:removeFromParent();h.s:close();self.actorRoot:removeFromParent()
 D.View.fieldOfView,D.View.nearPlaneDistance,D.View.farPlaneDistance,D.Director.clearColor=table.unpack(h.old)
end
return Campaign
