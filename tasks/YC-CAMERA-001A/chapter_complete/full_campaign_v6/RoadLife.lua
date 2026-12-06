local D=require("Dora")
local specs=require("RoadData")
local Road={}
local A=require("APackActors")
local Rigid=require("RigidLocomotion")
local Props=require("RoadProps")
local Cart=require("WorksiteCart")
local Path=require("VillagePath")
local Bodies=require("VillageBodies")
local V=D.Vec3
local frontCart=Cart.profile(false)
-- Envelope for deciding when to replan. Individual fixtures control movement.
local cartHalfWidth,cartHalfDepth,cartCenter=.403,.92,-.33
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

local function movesWithCargo(mode)
 return mode=="lift" or mode=="evacuate" or mode=="sack" or mode=="cart"
end

local function cartLocation(a,x,z)
 local track=a.track
 local lead=frontCart.lead
 return x+track.dx*lead,z+track.dz*lead
end

local function vehicleClear(map,a,x,z)
 local cx,cz=cartLocation(a,x,z)
 local t=a.track
 local scene=map.sceneCollision
 for _,lead in ipairs({-.34,.51}) do
  for _,flank in ipairs({-.41,.41}) do
   local u,v=cx+t.dx*lead+t.dz*flank,cz+t.dz*lead-t.dx*flank
   if map:reason(u,v,.04) or map:waterAt(u,v)
    or scene and scene:blocker(u,v,map:elevation(u,v),.045,.72) then return false end
  end
 end
 return true
end

local function cartPose(a,map,dt)
 local x,z=a.root.x,a.root.z
 local t=a.track
 local profile=frontCart
 local motion=(x-(a.walkX or x))*t.dx+(z-(a.walkZ or z))*t.dz
 local clip,speed=profile.clips[3],1
 if dt>0 and math.abs(motion)>.00015 then
  clip=profile.clips[motion>0 and 1 or 2]
  speed=A.strideRate(a,math.abs(motion),dt)
 end
 A.reset(a,x,z)
 A.play(a,clip,speed)
 local cx,cz=cartLocation(a,x,z)
 a.roadCart:move(cx,map:elevation(cx+t.dx*.208,cz+t.dz*.208),cz,dt>0 and a.roadCart.body.visible)
 a.roadCart.body.visible=true
end

function Road.new(c)
 local root=D.Node3D();c.g.root:addChild(root)
 local actors={}
 for _,e in ipairs(specs) do
  local mode=e[11]
  local a
  if mode=="drill" then
   local holder,body=require("BattleCatalogModels").actor(root,"spear")
   if holder and body then
    body:play("Idle",true)
    a={root=holder,model=body,catalogSoldier=true}
   end
  end
  if not a then
   a=mode=="cart" and A.new(root,e[7],"motion/worksite/farmer.glb") or c.dressing.citizen(root,e[7])
  end
  actors[e[1]]=a
  if movesWithCargo(mode) then a.track=carryTrack(c.g.map,e[3],e[4]) end
  if mode=="lift" then
   a.roadProp=Props.yoke(a,e[1]=="porter")
  elseif mode=="evacuate" then a.roadProp=Props.pack(a)
  elseif mode=="drill" and not a.catalogSoldier then a.roadProp=Props.practice(a,"practice-pole")
  elseif mode=="sack" then
   local n=Props.grain(root)
   n.position=V(e[3]-.63,0,e[4]+.63)
   n.visible=false
   a.roadProp=n
  elseif mode=="cart" then
   a.track=a.track or {x=e[3]+.56,z=e[4]+.64,dx=1,dz=0}
   a.facing=math.atan(a.track.dx,a.track.dz)
   a.root.angleY=math.deg(a.facing)
   local body=assert(D.Model3D("stages/stonecart.glb"))
   body.angleY=a.root.angleY
   body.visible=false
   root:addChild(body)
   a.roadCart=Cart.fit(body)
  end
 end
 local hint=assert(D.Model3D("fx/corners.glb"))
 root:addChild(hint)
 hint.scale=V(.115,.06,.115)
 hint:getMaterial(0).baseColor=D.Color(0xffc5af78)
 hint.visible=false
 return setmetatable({c=c,actors=actors,root=root,hint=hint,clock=0}, {__index=Road})
end

function Road:blocks(x,z,foot,radius,height,fromX,fromZ)
 if self.checkingCarterPath or not self.root.visible then return false end
 local cart=self.actors.carter.roadCart
 return cart.body.visible and cart:blocks(x,z,foot,radius,height,fromX,fromZ)
end

local function carryingStep(road,map,a,x,z)
 local cart=a.roadCart
 if not cart then return map:clear(x,z) end
 -- The worker's hands sit on the handles. Ignore their own cart while
 -- checking the worker, then check the advancing cart against the player.
 road.checkingCarterPath=true
 local clear=map:clear(x,z)
 road.checkingCarterPath=nil
 if not clear or not vehicleClear(map,a,x,z) then return false end
 local cx,cz=cartLocation(a,x,z)
 return not cart.body.visible or cart:clearsPlayer(cx,map,road.c.air or 0,cz)
end

local function clipped(from,to,half,lo,hi)
 local d=to-from
 if math.abs(d)<.000001 then
  if math.abs(from)>half then return 1,0 end
  return lo,hi
 end
 local a,b=(-half-from)/d,(half-from)/d
 return math.max(lo,math.min(a,b)),math.min(hi,math.max(a,b))
end

function Road:detour(route)
 if not self.root.visible or self.clock<(route.cartRetryAt or 0) then return end
 local a=self.actors.carter
 local cart=a.roadCart.body
 local m=self.c.g.map
 local x,z=m.x-cart.x,m.y-cart.z
 if not cart.visible or x*x+z*z>3.2^2 or m.z>=cart.y+.69 then return end
 local point=route.points[route.i]
 local tx,tz=point[1]-cart.x,point[2]-cart.z
 local t=a.track
 local actor=m.data.actor
 local r=actor.radius
 local lo,hi=clipped(x*t.dz-z*t.dx,tx*t.dz-tz*t.dx,cartHalfWidth+r,0,1)
 if lo>hi then return end
 lo,hi=clipped(x*t.dx+z*t.dz-cartCenter,tx*t.dx+tz*t.dz-cartCenter,cartHalfDepth+r,lo,hi)
 if lo>hi then return end

 route.cartRetryAt=self.clock+.40
 local rejoin=route.i
 while rejoin<#route.points and self:blocks(point[1],point[2],m:elevation(point[1],point[2]),r,actor.height) do
  rejoin=rejoin+1
  point=route.points[rejoin]
 end
 local dx,dz=point[1]-m.x,point[2]-m.y
 local distance=math.sqrt(dx*dx+dz*dz)
 local portion=math.min(1,5.5/math.max(.01,distance))
 local x0,z0=a.root.x,a.root.z
 local step=actor.stepHeight+.000001
 local clearance=(Bodies.radius+r+.07)^2
 local nav={
  clear=function(_,px,pz)
   return (px-x0)^2+(pz-z0)^2>clearance and m:clear(px,pz)
  end,
  elevation=function(_,px,pz)return m:elevation(px,pz) end,
 }
 local tail=Path.find(nav,m.x,m.y,m.x+dx*portion,m.y+dz*portion,nil,step,128)
 if not tail then return end
 for i=rejoin+(portion==1 and 1 or 0),#route.points do tail[#tail+1]=route.points[i] end
 route.points,route.i=tail,1
end

local function reachable(g,a)
 local x,z=a.root.x,a.root.z
 return a.root.visible and (g.map.x-x)^2+(g.map.y-z)^2<2.65^2
  and not g.native:hit(g.map.x,g.map.z+.84,g.map.y,x,a.root.y+.73,z)
end

function Road:update(dt,inspect)
 local c=self.c;local g=c.g;local s=g.story
 self.clock=self.clock+dt
 self.root.visible=s.page=="探索" and not c.tactics.b and not c.h.dir.active
 g.roadOffer=nil
 if not self.root.visible then
  self.actors.carter.roadCart:disableCollision(g.native,g.map.sceneCollision)
  return
 end
 local closest,hintDistance=math.huge,10^2
 local hintTarget
 for j,e in ipairs(specs) do
  local a=self.actors[e[1]];local active=s.day>=e[5] and s.day<=e[6]
  local mode=e[11]
  local handled=s.optional["help_"..e[1]]
  a.root.visible=active
  if not active then
   A.reset(a);Rigid.reset(a)
   if a.roadCart then
    a.roadCart.body.visible=false
    a.roadCart:disableCollision(g.native,g.map.sceneCollision)
   end
   if mode=="sack" then a.roadProp.visible=false end
  else
   local t=self.clock*(s.day==3 and 1.55 or .90)+j
   local x,z=e[3]+.56,e[4]+.64
   local carrying=movesWithCargo(mode)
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
    yaw=math.atan(dx,dz)+(not a.roadCart and offset<previous and math.pi or 0)
    local nextX,nextZ=x+offset*dx,z+offset*dz
    if not waiting and (not carryingStep(self,g.map,a,nextX,nextZ)
     or not A.face(a,yaw,dt)) then
     nextPhase=phase;offset=previous;waiting=true
    end
    a.walkClock=nextPhase
    x=x+offset*dx;z=z+offset*dz
   end
   a.root.position=V(x,g.map:elevation(x,z),z)
   if mode=="sack" then
    local n=a.roadProp
    if not n.visible and not handled then
     n.y=0
     n.y=g.map:elevation(n.x,n.z)-n:getWorldBoundsMin().y+.003
    end
    n.visible=not handled
   end
   if mode=="evacuate" and a.body then a.body.angleX=8 end
   if not a.roadCart then
    if near then yaw=math.atan(g.map.x-x,g.map.y-z) end
    if near or not carrying or not waiting and (authored=="Idle" or not a.facing) then A.face(a,yaw,dt) end
   end
   if a.roadCart then
    cartPose(a,g.map,dt)
    a.roadCart:enableCollision(g.native,g.map.sceneCollision)
   elseif a.catalogSoldier then
    -- Catalog spearman already loops native Idle with equipped spear.
   elseif a.model then
    A.locomotion(a,dt,talking and "Talk" or waiting and "Idle" or authored)
   else
    Rigid.update(a,a.body,dt,x,z)
    a.right.angleX=e[11]=="drill" and -37-28*math.sin(t*2) or -12-8*math.sin(t)
    a.left.angleX=-7;a.head.angleY=10*math.sin(t*.6)
   end
   if mode=="lift" or mode=="evacuate" then Props.pose(a,mode=="lift" and "yoke" or "pack") end
   local d=(g.map.x-x)^2+(g.map.y-z)^2
   local seen="sight_"..s.day.."_"..e[1]
   if d<4.3^2 and not s.optional[seen] then
    s.optional[seen]=true;g.roadSignal=seen;c:emit(e[10],"road "..e[1],{x,z})
   end
   if d<closest and not handled and reachable(g,a) then closest=d;g.roadOffer=e end
   if not handled and d<hintDistance and d>=2.65^2 then
    hintDistance,hintTarget=d,a
   end
  end
 end
 self.hint.visible=hintTarget~=nil and not g.roadOffer
 if self.hint.visible then
  local p=hintTarget.root.position
  self.hint.position=V(p.x,p.y+.021,p.z)
 end
 if inspect and g.roadOffer and not c.menu and c.h.ui:ownsWorld() and not g.panelHover then self:use(g.roadOffer) end
end
function Road:use(e)
 local g=self.c.g;local s=g.story;local key="help_"..e[1]
 if s.page~="探索" or g.roadOffer~=e or s.day<e[5] or s.day>e[6] then return false end
 local actor=self.actors[e[1]]
 if s.optional[key] or not self.root.visible or not reachable(g,actor) then return false end
 local title,grain=s.last,s.grain
 s.optional[key]=true;s.last=e[8]
 if e[1]=="ferry" and s.day==2 then s.last="船夫收起篙：今天船都挨着内弯走，空出河心给瞭望的人。" end
 if e[1]=="sack" then s.grain=s.grain+1 end
 if not g:save() then
  s.optional[key],s.last,s.grain=nil,title,grain
  return false
 end
 if actor.model and not actor.roadCart and not actor.catalogSoldier then A.play(actor,"Talk") end
 self.c:emit(e[10],"road help "..e[1],{e[3],e[4]})
 return true
end
return Road
