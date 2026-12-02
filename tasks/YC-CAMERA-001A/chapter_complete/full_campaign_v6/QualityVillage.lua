local D=require("Dora")
local V=D.Vec3
local dock=require("DockBerth")
local boatStation=dock.station
local A=require("APackActors")
local Dialogue=require("DialogueActors")
local book=require("CampaignBook")
local Q={};Q.__index=Q
local function mesh(parent,name)
 local n=assert(D.Model3D("quality_models/"..name..".glb"),name);parent:addChild(n);return n
end
local function citizen(parent,id)
 if A.paths[id] then return A.new(parent,id) end
 assert(id=="instructor",id)
 local root=D.Node3D();parent:addChild(root)
 local body=mesh(root,id.."-body");local head=mesh(root,id.."-head");head.y=.91
 local left=mesh(root,id.."-arm");local right=mesh(root,id.."-arm")
 left.position=V(-.16,.65,0);right.position=V(.16,.65,0)
 return {root=root,head=head,left=left,right=right,body=body}
end
Q.citizen=citizen
function Q.new(c)
 local self=setmetatable({c=c,trim={},actors={},extras={},nodes={},clock=0,acc=0,motion=true},Q)
 for _,spec in ipairs(require("QualityObjects")) do
  local n=mesh(c.g.root,spec.id);n.position=V(table.unpack(spec.pos));n.angleY=spec.yaw;self.nodes[spec.id]=n
  if spec.owner then self.trim[#self.trim+1]={n=n,item=assert(c.g.registry.items[spec.owner.."_"..spec.role]),mat=n:getMaterial(0)} end
  if spec.role=="ember" then self.ember=n end
 end
 self.nodes["moored-skiff"].position=V(table.unpack(dock.skiff))
 for name,a in pairs(c.h.s.actors) do
  if name~="hero" then
   a.root.visible=false
   self.actors[name]=citizen(c.actorRoot,name)
  end
 end
 for j,pos in ipairs({{61.9,74.7,"vendor"},{62.0,77.85,"resident"},{64.55,78.7,"farmer"},{146.1,37.2,"instructor"},{146.9,37.6,"instructor"},{147.7,38,"instructor"}}) do
  local a=citizen(c.g.root,pos[3]);a.base=pos;a.root.position=V(pos[1],.03,pos[2]);self.extras[j]=a
  if j>=4 then
   local function prop(x,y,z,w,h,d,col)return c.h.s:part(a.right,x,y,z,w,h,d,col) end
   if j==4 then prop(0,-.28,.04,.024,.49,.04,0x8a623d).angleZ=-15
   elseif j==5 then prop(0,-.25,0,.035,1.1,.035,0x705942)
   else prop(0,-.21,.03,.22,.30,.045,0x74624a) end
  end
 end
 self.staticWorld=require("StaticWorld").new(self)
 c.log("quality village: A pack named actors; instructor and trainees use their existing render meshes")
 return self
end
function Q:battleMode(enable)
 local c=self.c;local b=require("BattleWorldBatches")
 if enable then
  self.saved={};self.batched=D.Node3D();c.g.root:addChild(self.batched)
  local function hide(n) self.saved[#self.saved+1]={n,n.visible};n.visible=false end
  for _,id in ipairs(b.registry) do hide(c.g.registry.items[id].node) end
  for _,id in ipairs(b.decor) do hide(self.nodes[id]) end
  for _,n in ipairs(self.extras) do hide(n.root) end
  hide(c.actorRoot)
  mesh(self.batched,"tactical-rigid")
 elseif self.batched then
  self.batched:removeFromParent();self.batched=nil
  for _,p in ipairs(self.saved) do p[1].visible=p[2] end
  self.saved=nil
 end
end
function Q:tick(dt)
 if self.batched then return end
 local c=self.c;local d=c.h.dir;self.clock=self.clock+dt
 self.acc=self.acc+dt
 if self.acc<1/24 and not d.active then return end
 local elapsed=self.acc;self.acc=0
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
   if q=="07" or q=="08" or q=="09" then
    local turn=q=="07" and 0 or q=="08" and u*u*(3-2*u) or 1
    yaw=math.atan(target.x-x,target.z-z)+(1-turn)*1.35
    if q=="09" then
     local dx,dz=target.x-boatStation[1],target.z-boatStation[2]
     local dist=math.sqrt(dx*dx+dz*dz);local progress=math.min(1,u/.20)
     local travel=math.max(0,dist-1.03)*progress*progress*(3-2*progress)
     x=boatStation[1]+travel*dx/math.max(.01,dist);z=boatStation[2]+travel*dz/math.max(.01,dist)
     a.x,a.z=x,z
     y=math.max(c.g.map:elevation(x,z),dock.deckFloor)
    end
   elseif look then yaw=math.atan(target.x-x,target.z-z) end
  elseif (q=="16" or q=="17") and (name=="pei" or name=="de") then
   local partner=name=="pei" and c.h.s.hero or c.h.s.actors.pei;yaw=math.atan(partner.x-x,partner.z-z);arm=name=="pei" and -23 or -6;nod=4*math.sin(t*1.4)
  elseif look then yaw=math.atan(target.x-x,target.z-z);arm=-10+6*math.sin(t*1.7);nod=3*math.sin(t*1.4)
  elseif name=="smith" then arm=-40-24*math.sin(t*2.4)
  elseif name=="vendor" or name=="farmer" then arm=-16-9*math.sin(t*1.5) end
  if not d.active then
   if not look and name=="boatman" then yaw=.48+.33*math.sin(t*.52) end
   if name=="farmer" then
    local phase=n.pacePhase or 0
    if self.motion and not look then
     local nextPhase=phase+elapsed*.7
     if c.g.map:clear(x+.44*math.sin(nextPhase),z) then phase=nextPhase end
    end
    n.pacePhase=phase
    x=x+.44*math.sin(phase)
    y=math.max(a.floorY or 0,c.g.map:elevation(x,z))
    if not look then yaw=math.cos(phase)>=0 and math.pi/2 or -math.pi/2 end
   end
   local from=n.socialYaw or yaw
   yaw=from+math.atan(math.sin(yaw-from),math.cos(yaw-from))*(1-math.exp(-elapsed*4))
   n.socialYaw=yaw
  else n.socialYaw=nil end
  n.root.visible=not (d.active and d.shot[2]<=2) and not ((name=="pei" or name=="de") and book.wangFallen(c.g.story));n.root.position=V(x,y,z);n.root.angleY=math.deg(yaw)
  if n.model then
   local action
   if name=="boatman" and (q=="07" or q=="08" or q=="11") then action="Gesture"
   elseif speaking==n then action="Talk"
   elseif not n.root.visible then action="Idle" end
   A.locomotion(n,elapsed,action,action=="Gesture" and n.shot~=q)
   n.shot=q
  else
   n.right.angleZ=0;n.head.angleY=0
   n.head.angleX=lean+nod;n.right.angleX=arm;n.left.angleX=lean>5 and arm*.75 or -4;n.body.angleX=lean*.25
  end
 end
 for j,a in ipairs(self.extras) do
  local pos=a.base;local phase=t*(j>=4 and 1.7 or .73)+j
  local step=0
  if j==3 then
   phase=a.pacePhase or j
   local nextPhase=phase+elapsed*.73
   local near=(c.g.map.x-pos[1]-.94*math.sin(phase))^2+(c.g.map.y-pos[2])^2<1.55^2
   if self.motion and not near and c.g.map:clear(pos[1]+.94*math.sin(nextPhase),pos[2]) then phase=nextPhase end
   a.pacePhase=phase
   step=.94*math.sin(phase)
  end
  a.root.position=V(pos[1]+step,.03,pos[2]);a.root.angleY=j>=4 and 176 or j==3 and (math.cos(phase)>0 and 90 or -90) or (j==1 and 2 or 182)
  local social=math.rad(a.root.angleY);local player=c.g.map
  if (player.x-pos[1]-step)^2+(player.y-pos[2])^2<2.25^2 then social=math.atan(player.x-pos[1]-step,player.y-pos[2]) end
  local prev=a.socialYaw or social;a.socialYaw=prev+math.atan(math.sin(social-prev),math.cos(social-prev))*(1-math.exp(-elapsed*4))
  a.root.angleY=math.deg(a.socialYaw)
  if a.model then
   a.root.y=c.g.map:elevation(a.root.x,a.root.z)
   A.locomotion(a,elapsed)
  else
   a.right.angleX=-49+math.sin(phase)*30;a.head.angleY=7*math.sin(phase*.6)
  end
 end
 local ripples=self.nodes["water-ripples"];if ripples then ripples.x=.09*math.sin(t*.55);ripples.z=.04*math.sin(t*.71) end
 if self.ember then self.ember.scale=V(1,.92+.12*math.sin(t*7),1) end
end
return Q
