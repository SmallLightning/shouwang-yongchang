local D=require("Dora")
local V=D.Vec3
local S={}
local function block(root,x,y,z,w,h,d,color)
 local node=assert(D.Model3D("PLACEHOLDER_unit.glb"));root:addChild(node)
 node.position=V(x,y,z);node.scale=V(w,h,d);node:getMaterial(0).baseColor=D.Color(0xff000000|color);return node
end
function S.install(c)
 local g=c.g
 local root=D.Node3D();g.root:addChild(root)
 local gates={};c.gatesV5=gates
 for _,spec in ipairs({{148.3265,25.12364,2.87334,76.53885},{34.65847,101.78217,2.95547,-103.37134},{17.32923,55.07172,3.4,176}}) do
  local gate=D.Node3D();gate.position=V(spec[1],0,spec[2]);gate.angleY=spec[4];root:addChild(gate)
  local item={x=spec[1],z=spec[2],width=spec[3],angle=math.rad(spec[4]),leaves={},open=true,fraction=1};gates[#gates+1]=item
  for i,side in ipairs({-1,1}) do
   local hinge=D.Node3D();gate:addChild(hinge);hinge.z=side*spec[3]*.5
   local mid=-side*spec[3]*.25
   local leaf=assert(D.Model3D("overview/gate-leaf.glb"));hinge:addChild(leaf)
   leaf.position=V(0,0,mid);leaf.scale=V(1,1,spec[3]*.5)
   item.leaves[i]=hinge
  end
 end
 for _,spec in ipairs({{13.68992,77.78034,14.88215,177.37359},{162.05495,53.27433,14.64855,19.48614}}) do
  for _,side in ipairs({-1,1}) do
   local r=math.rad(spec[4]);local offset=side*(spec[3]/2+.95)
   local n=block(root,spec[1]+offset*math.sin(r),1.12,spec[2]+offset*math.cos(r),2.8,2.24,2.18,0x958c79);n.angleY=spec[4]
  end
 end
 local veil=D.DrawNode();D.Director.ui:addChild(veil,900);veil.visible=false
 local close=c.close
 function c:close() veil:removeFromParent();close(self) end
 local previousClear=g.map.clear
 function g.map:clear(x,z,...)
  if root.visible then for j,gate in ipairs(gates) do
   local dx,dz=x-gate.x,z-gate.z
   local state=c.tactics.b and c.tactics.b.gates and c.tactics.b.gates[j]
   if (state and state.hp>0 or not state and gate.fraction<.75) and math.abs(dx*math.cos(gate.angle)-dz*math.sin(gate.angle))<.39 and math.abs(dx*math.sin(gate.angle)+dz*math.cos(gate.angle))<gate.width*.5+.16 then return false end
  end end
  return previousClear(self,x,z,...)
 end
 local wakes,births={},{};c.waterWakeNodes=wakes;c.waterTapCount=0
 for j=1,4 do local n=assert(D.Model3D("v6models/ripple.glb"));g.root:addChild(n);n.visible=false;wakes[j]=n end
 local stride,foot,px,pz=0,1,nil,nil
 local last,age,at=0,0,1
 local hints={}
 local function marker(point,height,allowed)
  local p=type(point)=="table" and point or g:target(point).point
  local n=block(g.root,p[1],height or .8,p[2],.07,.13,.07,0xebd6a4);n.visible=false
  hints[#hints+1]={node=n,x=p[1],z=p[2],allowed=allowed}
 end
 for j,p in ipairs({{50.81284,66.96721},"smith","merchant"}) do
  marker(p,.72,function(s)local e=s.estate or {};return e["job"..j]==1 and not e["taskproof"..j] end)
 end
 marker({69.02322,70.05123},1.22)
 for _,gate in ipairs(gates) do marker({gate.x,gate.z},1.35,function()return root.visible end) end
 for _,building in ipairs(g.map.buildings) do
  if g.registry.items[building.id.."_door"] then
   local doorX,doorZ=g.map:entry(building)
   local x,z=g.map:entry(building,.58)
   marker({x,z},g.map:elevation(x,z)+.12,function()
    return (g.map.x-doorX)^2+(g.map.y-doorZ)^2>2.4^2
   end)
  end
 end
 for _,event in ipairs(require("RoadData")) do
  marker({event[3],event[4]},.72,function(s)
   return s.day>=event[5] and s.day<=event[6] and not s.optional["help_"..event[1]]
  end)
 end
 local estate=c.estateScene
 if estate then
  marker(estate.drill,1.03)
  for _,plot in ipairs(estate.plots) do marker(plot,.32,function()return estate.root.visible end) end
  for _,p in ipairs({estate.restaurant,estate.shop,{estate.x+3.7,estate.z+1.8}}) do marker(p,1.05,function()return estate.root.visible end) end
 end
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
   gate.fraction=gate.fraction+(wanted-gate.fraction)*(1-math.exp(-dt*9))
   for j,hinge in ipairs(gate.leaves) do hinge.angleY=(j==1 and -1 or 1)*gate.fraction*92 end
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
  local active=g.story.page=="探索" and not battle and not self.h.dir.active
  for j,m in ipairs(hints) do
   m.node.visible=active and (x-m.x)^2+(z-m.z)^2<14^2 and (not m.allowed or m.allowed(g.story))
   if m.node.visible then local f=.5+.5*math.sin(age*3+j);m.node.scale=V(.025+.045*f,.05+.085*f,.025+.045*f);m.node.angleY=age*58 end
  end

 end
end
function S.offer(c,options)
 if c.worldStage~="fort" and c.worldStage~="modern" then return end
 local m=c.g.map
 for j,gate in ipairs(c.gatesV5 or {}) do
  if (m.x-gate.x)^2+(m.y-gate.z)^2<8 then
   options[#options+1]={key="fortgate"..j,label=gate.open and "合上堡门" or "推开堡门",perform=function()
    gate.open=not gate.open;c:emit("SFX_DOOR_OPEN");return true end}
  end
 end
end
return S
