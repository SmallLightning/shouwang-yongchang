local D=require("Dora")
local GateApproach=require("FortGateApproach")
local V=D.Vec3
local S={}
-- Beyond this angle the leaves meet the stone returns on the three gates.
local sweepDegrees=61
local sweepAngle=math.rad(sweepDegrees)
local leafSides={-1,1}
-- The fitted stone lintels are at about 2.65 H across the three openings.
local leafTop=2.62

local function gatePoint(gate,x,z)
 local dx,dz=x-gate.x,z-gate.z
 local c,s=math.cos(gate.angle),math.sin(gate.angle)
 return dx*c-dz*s,dx*s+dz*c
end

local function gateLeafPose(fraction)
 return math.cos(fraction*sweepAngle),math.sin(fraction*sweepAngle)
end

local function hitsLeaf(gate,front,side,radius,cosine,sine)
 local length=gate.width*.5
 for _,sign in ipairs(leafSides) do
  local along=side-sign*length
  local x=front*cosine-sign*along*sine
  local z=sign*(front*sign*sine+along*cosine)+length*.5
  local dx=math.max(0,math.abs(x)-gate.leafThickness)
  local dz=math.max(0,-z-length*gate.latchExtent,z-length*gate.hingeExtent)
  if dx*dx+dz*dz<radius*radius then return true end
 end
 return false
end

local function gateReach(g,gate)
 local m=g.map
 local distance=(m.x-gate.x)^2+(m.y-gate.z)^2
 if m.z>.50 or distance>=8 then return false end
 if distance<.000001 then return true end
 local _,side=gatePoint(gate,m.x,m.y)
 if math.abs(side)>gate.width*.5-m.data.actor.radius then return false end
 local blocked=false
 g.native.world:raycast(V(m.x,m.z+.80,m.y),V(gate.x,.80,gate.z),function()
  blocked=true;return true
 end)
 return not blocked
end

local function occupied(gate,m)
 local front,side=gatePoint(gate,m.x,m.y)
 local radius=m.data.actor.radius
 return m.z<.50 and math.abs(front)<.39+radius and math.abs(side)<gate.width*.5+radius
end
function S.install(c)
 local g=c.g
 local root=D.Node3D();g.root:addChild(root)
 local gates={};c.gatesV5=gates
 for _,spec in ipairs(require("LandGateFrames")) do
  local gate=D.Node3D();gate.position=V(spec.x,0,spec.z);gate.angleY=spec.yaw;root:addChild(gate)
  local item={x=spec.x,z=spec.z,width=spec.width,angle=math.rad(spec.yaw),leaves={},open=true,fraction=1};gates[#gates+1]=item
  item.leafCos,item.leafSin=gateLeafPose(item.fraction)
  for i,side in ipairs(leafSides) do
   local hinge=D.Node3D();gate:addChild(hinge);hinge.z=side*spec.width*.5
   local mid=-side*spec.width*.25
   local leaf=assert(D.Model3D("overview/gate-leaf.glb"));hinge:addChild(leaf)
   local high=leaf:getLocalBoundsMax()
   if i==1 then
    local low=leaf:getLocalBoundsMin()
    item.leafThickness=math.max(-low.x,high.x)
    item.latchExtent,item.hingeExtent=high.z,-low.z
   end
   leaf.position=V(0,0,mid);leaf.scale=V(1,leafTop/high.y,spec.width*.5);leaf.angleY=side==1 and 180 or 0
   item.leaves[i]=hinge
  end
 end
 local veil=D.DrawNode();D.Director.ui:addChild(veil,900);veil.visible=false
 local close=c.close
 function c:close() veil:removeFromParent();close(self) end
 local previousClear=g.map.clear
 function g.map:clear(x,z,...)
  local phase=self:stageForWalls()
  if phase=="fort" or phase=="modern" then for j,gate in ipairs(gates) do
   local reach=gate.width*.5+self.data.actor.radius+gate.leafThickness
   if math.abs(x-gate.x)<reach*1.5 and math.abs(z-gate.z)<reach*1.5 then
    local front,side=gatePoint(gate,x,z)
    local state=c.tactics.b and c.tactics.b.gates and c.tactics.b.gates[j]
    if (state and state.hp>0 or not state and gate.fraction<.75)
     and math.abs(front)<.39 and math.abs(side)<gate.width*.5+.16 then return false end
    if not state and math.abs(front)<reach and math.abs(side)<reach
     and hitsLeaf(gate,front,side,self.data.actor.radius,gate.leafCos,gate.leafSin)
     and self:elevation(x,z)<leafTop then return false end
   end
  end end
  return previousClear(self,x,z,...)
 end
 local wakes,births={},{};c.waterWakeNodes=wakes;c.waterTapCount=0
 for j=1,4 do local n=assert(D.Model3D("v6models/ripple.glb"));g.root:addChild(n);n.visible=false;wakes[j]=n end
 local stride,foot,px,pz=0,1,nil,nil
 local last,age,at=0,0,1
 local stories=require("VillageStories")
 local hint=assert(D.Model3D("fx/corners.glb"))
 g.root:addChild(hint)
 hint.scale=V(.105,.06,.105)
 hint:getMaterial(0).baseColor=D.Color(0xffc6b17c)
 hint.visible=false
 c.errandHint=hint
 local lastHintX,lastHintZ
 local old=c.tick
 function c:tick(dt,i,draw)
  old(self,dt,i,draw)
  local fade=self.stageFade or 0;veil.visible=fade>0
  if veil.visible then local size=D.View.size;local x,y=size.width/2,size.height/2
   veil:clear();veil:drawPolygon({D.Vec2(-x,-y),D.Vec2(x,-y),D.Vec2(x,y),D.Vec2(-x,y)},D.Color(0xff171410))
   veil.opacity=1-math.abs(fade-.25)*4
  end
  root.visible=self.worldStage=="fort" or self.worldStage=="modern"
  local battle=self.tactics.b
  if root.visible then for index,gate in ipairs(gates) do
   local defended=battle and battle.gates and battle.gates[index]
   local broken=defended and defended.hp<=0
   local wanted=((not battle and gate.open) or broken) and 1 or 0
   for _,hinge in ipairs(gate.leaves) do hinge.visible=not broken end
   gate.swingBlocked=false
   if gate.fraction~=wanted then
    local doorwayOccupied=not battle and wanted==0 and occupied(gate,g.map)
    local nextFraction=gate.fraction+(wanted-gate.fraction)*(1-math.exp(-dt*9))
    if math.abs(nextFraction-wanted)<.001 then nextFraction=wanted end
    local cosine,sine=gateLeafPose(nextFraction)
    local maySwing=not doorwayOccupied
    local m=g.map
    if maySwing and not battle and m.z<leafTop and math.abs(m.x-gate.x)<4 and math.abs(m.y-gate.z)<4 then
     local front,side=gatePoint(gate,m.x,m.y)
     local middle=(gate.fraction+nextFraction)*.5
     local midCos,midSin=gateLeafPose(middle)
     local margin=math.abs(nextFraction-middle)*sweepAngle*(gate.width*.5+gate.leafThickness)
     maySwing=not hitsLeaf(gate,front,side,m.data.actor.radius+margin,midCos,midSin)
    end
    if maySwing then
     gate.fraction=nextFraction
     gate.leafCos,gate.leafSin=cosine,sine
    else
     gate.swingBlocked=true
    end
   end
   for j,hinge in ipairs(gate.leaves) do hinge.angleY=leafSides[j]*gate.fraction*sweepDegrees end
  end end
  age=age+dt
  local hero=battle and battle.hero
  local x,z=hero and hero.x or g.map.x,hero and hero.z or g.map.y
  local step=px and math.sqrt((x-px)^2+(z-pz)^2) or 0
  px,pz=x,z
  local wet=g.map:waterAt(x,z) and g.map:bridgeHeight(x,z)<=0
  if wet and step<2 then stride=stride+step else stride=0 end
  local event=self.waterContact;self.waterContact=nil
  local fallback=not (self.avatar and self.avatar.swordRig)
  if wet and stride>.04 and (event or fallback and stride>=.70) and (g.story.page=="探索" or battle) and (not battle or battle.heroMode) and age-last>.17 then
   stride=0;foot=event and (event=="WATER_TAP_L" and 1 or -1) or -foot
   self.waterTapCount=self.waterTapCount+1
   self.lastWaterTap=foot==1 and "WATER_TAP_L" or "WATER_TAP_R"
   local yaw=hero and hero.yaw or g.angle or 0;local n=wakes[at];n.position=V(x+.095*foot*math.cos(yaw),.11,z-.095*foot*math.sin(yaw));births[at]=age;n.visible=true;at=at%4+1;last=age
  end
  for j,n in ipairs(wakes) do if n.visible then local f=(age-births[j])/.62;n.visible=f<1;local scale=.15+.83*f;n.scale=V(scale,1,scale);n.opacity=math.min(1,(1-f)*2.3) end end
  local point=stories.sourceHint(self)
  hint.visible=point~=nil
  if point and (lastHintX~=point[1] or lastHintZ~=point[2]) then
   lastHintX,lastHintZ=point[1],point[2]
   hint.position=V(lastHintX,g.map:elevation(lastHintX,lastHintZ)+.021,lastHintZ)
  end

 end
end
function S.offer(c,options)
 local function active()
  return (c.worldStage=="fort" or c.worldStage=="modern") and c.g.story.page=="探索" and not c.tactics.b
 end
 if not active() then return end
 local m=c.g.map
 local main=c.gatesV5 and c.gatesV5[1]
 local apron=GateApproach.apron
 local function canGuide()
  return active() and main and main.open and main.fraction>=.75
   and m.x<144.05 and (m.x-apron[1])^2+(m.y-apron[2])^2<3.2^2
   and math.abs(m.z-m:elevation(apron[1],apron[2]))<.19
 end
 if canGuide() then
  options[#options+1]={key="main-gate-guide",label="绕阶梯前往主堡门",perform=function()
   if not canGuide() then return false end
   local path=require("VillagePath")
   local nx,nz=math.cos(main.angle),-math.sin(main.angle)
   local points={table.unpack(GateApproach.bends)}
   points[#points+1]={main.x+2.5*nx,main.z+2.5*nz}
   local route=path.walkingRoute(m,points)
   if not route then return false end
   route.fortGate=main
   c.g.route=route
   return true
  end}
 end
 for j,gate in ipairs(c.gatesV5 or {}) do
  if gateReach(c.g,gate) then
   local label=gate.open and "合上堡门" or "推开堡门"
   if gate.open and gate.fraction<1 then
    label=gate.swingBlocked and "开门受阻 · 后退让开" or "开门中 · 合上堡门"
   elseif not gate.open and gate.fraction>0 then
    label=gate.swingBlocked and "关门受阻 · 推开堡门" or "关门中 · 推开堡门"
   end
   options[#options+1]={key="fortgate"..j,label=label,perform=function()
    if not active() or not gateReach(c.g,gate) then return false end
    gate.open=not gate.open
    gate.swingBlocked=false
    if not gate.open and c.g.route and c.g.route.fortGate==gate then c.g.route=nil end
    c:emit("SFX_DOOR_OPEN");return true end}
  end
 end
end
return S
