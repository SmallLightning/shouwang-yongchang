local D=require("Dora")
local specs=require("RoadData")
local Road={}
local A=require("APackActors")
local Rigid=require("RigidLocomotion")
-- NPC-009 v08 GAIT and TRANSITIONS. Two full cycles join at authored phase zero.
local steady=.56/1.16
local startEnd,walkEnd,stopEnd=.78,.78+2*1.16,.78+2*1.16+.92
local rest=.44
local travel=1.4
local function integral(u) return u^3-.5*u^4 end
local function residentTrack(clock)
 local leg=stopEnd+rest
 local index=math.floor(clock/leg)
 local t=clock-index*leg
 local direction=index%2==0 and 1 or -1
 local distance,clip,turn=travel,"Idle",0
 if t<startEnd then
  local delay,ramp=.27751789976133645,.5024821002386636
  local u=math.max(0,(t-delay)/ramp)
  distance,clip=steady*ramp*integral(u),"WalkStart"
 elseif t<walkEnd then
  distance,clip=.12128878281622915+steady*(t-startEnd),"Walk"
 elseif t<stopEnd then
  local ramp=.6575178997613363
  local u=math.min(1,(t-walkEnd)/ramp)
  distance,clip=.12128878281622915+1.12+steady*ramp*(u-integral(u)),"WalkStop"
 else
  local u=(t-stopEnd)/rest
  turn=math.pi*u*u*(3-2*u)
 end
 return (distance-travel/2)*direction,(direction==1 and 0 or math.pi)+turn,clip
end

local function carryTrack(map,x,z)
 for i=0,7 do
  local dx,dz=math.cos(math.pi*i/4),math.sin(math.pi*i/4)
  local clear=true
  for j=-4,4 do if not map:clear(x+j*.21*dx,z+j*.21*dz) then clear=false;break end end
  if clear then return {x=x,z=z,dx=dx,dz=dz} end
 end
end
function Road.new(c)
 local root=D.Node3D();c.g.root:addChild(root)
 local actors={}
 for _,e in ipairs(specs) do
  local a=c.dressing.citizen(root,e[7]);actors[e[1]]=a
  local stage=c.h.s
  if e[11]=="lift" or e[11]=="evacuate" then a.track=carryTrack(c.g.map,e[3],e[4]) end
  local body=a.body or a.root
  if e[11]=="lift" then
   stage:part(body,.08,.71,0,1.03,.035,.035,0x926b40)
   for _,side in ipairs({-.35,.50}) do
    stage:part(body,side,.48,0,.20,.21,.19,0xb69666)
    stage:part(body,side,.644,0,.012,.13,.012,0x89673d)
   end
  elseif e[11]=="evacuate" then
   stage:part(body,0,.55,-.15,.28,.24,.15,0x756047)
   stage:part(body,0,.54,-.24,.055,.23,.026,0xbcaa89)
  elseif e[11]=="drill" then stage:part(a.right,0,-.20,0,.028,1.32,.028,0x76634a) end
 end
 return setmetatable({c=c,actors=actors,root=root,clock=0}, {__index=Road})
end
function Road:update(dt,inspect)
 local c=self.c;local g=c.g;local s=g.story
 self.clock=self.clock+dt
 self.root.visible=s.page=="探索" and not c.tactics.b and not c.h.dir.active
 g.roadOffer=nil
 if not self.root.visible then return end
 local closest=math.huge
 for j,e in ipairs(specs) do
  local a=self.actors[e[1]];local active=s.day>=e[5] and s.day<=e[6]
  a.root.visible=active
  if not active then
   A.reset(a);Rigid.reset(a)
  else
   local t=self.clock*(s.day==3 and 1.55 or .90)+j
   local x,z=e[3]+.56,e[4]+.64
   local carrying=e[11]=="lift" or e[11]=="evacuate"
   if a.track then x,z=a.track.x,a.track.z end
   local near=(g.map.x-x)^2+(g.map.y-z)^2<2.3^2
   local talking=g.uiState.roadDialogue and g.uiState.roadDialogue.id==e[1]
   local waiting=near or talking
   local yaw=e[11]=="drill" and math.rad(170) or math.rad(-65+8*math.sin(t*.45))
   local authored
   if a.track and a.id=="resident" then
    local clock=a.walkClock or 0
    local nextClock=clock+(waiting and 0 or dt)
    local offset,turn,clip=residentTrack(nextClock)
    local base=math.atan(a.track.dx,a.track.dz)
    local previous=residentTrack(clock)
    local aligned=true
    if not waiting then
     local moved=math.abs(offset-previous)>.000001
     if moved then aligned=A.face(a,base+(offset>previous and 0 or math.pi),dt)
     elseif clip=="WalkStart" then A.face(a,base+turn,dt) end
    end
    if not aligned or not g.map:clear(x+a.track.dx*offset,z+a.track.dz*offset) then
     nextClock=clock;offset,turn,clip=residentTrack(clock);waiting=true
    end
    a.walkClock=nextClock
    x=x+a.track.dx*offset;z=z+a.track.dz*offset
    yaw=base+turn
    if waiting then
     a.trackInterrupted=true
    elseif clip=="Idle" then
     a.trackInterrupted=nil
     authored="Idle"
    elseif not a.trackInterrupted then authored=clip end
   elseif carrying then
    local phase=a.walkClock or j
    local nextPhase=phase+(waiting and 0 or dt*.77)
    local dx,dz=a.track and a.track.dx or 1,a.track and a.track.dz or 0
    local radius=a.track and .82 or .90
    local previous=radius*math.sin(phase)
    local offset=radius*math.sin(nextPhase)
    yaw=math.atan(dx,dz)+(offset<previous and math.pi or 0)
    if not waiting and (not g.map:clear(x+offset*dx,z+offset*dz) or not A.face(a,yaw,dt)) then
     nextPhase=phase;offset=previous;waiting=true
    end
    a.walkClock=nextPhase
    x=x+offset*dx;z=z+offset*dz
   end
   a.root.position=D.Vec3(x,g.map:elevation(x,z),z)
   if e[11]=="evacuate" and a.body then a.body.angleX=8 end
   if near then yaw=math.atan(g.map.x-x,g.map.y-z) end
   if near or not carrying or not waiting and (authored=="Idle" or not a.facing) then A.face(a,yaw,dt) end
   if a.model then
    A.locomotion(a,dt,talking and "Talk" or waiting and "Idle" or authored)
   else
    Rigid.update(a,a.body,dt,x,z)
    a.right.angleX=e[11]=="drill" and -37-28*math.sin(t*2) or -12-8*math.sin(t)
    a.left.angleX=-7;a.head.angleY=10*math.sin(t*.6)
   end
   local d=(g.map.x-x)^2+(g.map.y-z)^2
   local seen="sight_"..s.day.."_"..e[1]
   if d<4.3^2 and not s.optional[seen] then
    s.optional[seen]=true;g.roadSignal=seen;c:emit(e[10],"road "..e[1],{x,z})
   end
   if d<2.65^2 and d<closest then closest=d;g.roadOffer=e end
  end
 end
 if inspect and g.roadOffer and not c.menu and c.h.ui:ownsWorld() and not g.panelHover then self:use(g.roadOffer) end
end
function Road:use(e)
 local g=self.c.g;local s=g.story;local key="help_"..e[1]
 if s.page~="探索" or g.roadOffer~=e or s.day<e[5] or s.day>e[6] then return false end
 if s.optional[key] then return false end
 s.optional[key]=true;s.last=e[8]
 if e[1]=="ferry" and s.day==2 then s.last="船夫收起篙：今天船都挨着内弯走，空出河心给瞭望的人。" end
 if e[1]=="sack" then s.grain=s.grain+1 end
 local actor=self.actors[e[1]]
 if actor.model then A.play(actor,"Talk") end
 g:save();self.c:emit(e[10],"road help "..e[1],{e[3],e[4]})
 return true
end
return Road