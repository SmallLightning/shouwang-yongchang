local D=require("Dora")
local V=D.Vec3
local boatStation=require("registry_data").targets.boat.point
local Q={};Q.__index=Q
local function mesh(parent,name)
 local n=assert(D.Model3D("quality_models/"..name..".glb"),name);parent:addChild(n);return n
end
local function citizen(parent,id)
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
 self.lineRoot=D.Node3D();c.actorRoot:addChild(self.lineRoot)
 self.lineRoot.position=V(boatStation[1],0,boatStation[2])
 local stage=c.h.s
 stage:part(self.lineRoot,-.46,.18,.24,.09,.36,.09,0x785845)
 self.line={}
 for i=1,4 do self.line[i]=stage:part(self.lineRoot,0,.3,0,.021,.021,.1,0xb1986b) end
 for name,a in pairs(c.h.s.actors) do
  if name~="hero" then a.root.visible=false;self.actors[name]=citizen(c.actorRoot,name) end
 end
 for j,pos in ipairs({{61.9,74.7,"vendor"},{62.0,77.85,"resident"},{64.55,78.7,"farmer"},{146.1,37.2,"instructor"},{146.9,37.6,"de"},{147.7,38,"instructor"}}) do
  local a=citizen(c.g.root,pos[3]);a.base=pos;a.root.position=V(pos[1],.03,pos[2]);self.extras[j]=a
  if j>=4 then
   local function prop(x,y,z,w,h,d,col)return c.h.s:part(a.right,x,y,z,w,h,d,col) end
   if j==4 then prop(0,-.28,.04,.024,.49,.04,0x8a623d).angleZ=-15
   elseif j==5 then prop(0,-.25,0,.035,1.1,.035,0x705942)
   else prop(0,-.21,.03,.22,.30,.045,0x74624a) end
  end
 end
 c.log("quality village: registered region dressing; 9 named articulated proxies; 6 working residents/trainees")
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
  for _,name in ipairs(b.models) do mesh(self.batched,name) end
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
 for _,p in ipairs(self.trim) do
  local alpha=p.item.alpha or 1
  if alpha~=p.alpha then
   p.mat.alphaMode=alpha<.999 and 2 or 0;p.mat.baseColor=D.Color((math.floor(alpha*255)<<24)|0xffffff);p.alpha=alpha
  end
  p.n.visible=p.item.node.visible
 end
 for name,n in pairs(self.actors) do
  local a=c.h.s.actors[name];local x,z=a.x,a.z;local y=a.floorY or .035
  local target=c.h.s.hero;local yaw=a.heading
  local arm,lean,nod=2,0,0
  local look=(target.x-x)^2+(target.z-z)^2<6.25
  if name=="boatman" then
   arm=-30+10*math.sin(t*1.6);lean=7
   if q=="07" or q=="08" or q=="09" then
    local turn=q=="07" and 0 or q=="08" and u*u*(3-2*u) or 1
    yaw=math.atan(target.x-x,target.z-z)+(1-turn)*1.35
    if q=="09" then
     local dx,dz=target.x-boatStation[1],target.z-boatStation[2]
     local dist=math.sqrt(dx*dx+dz*dz);local progress=math.min(1,u/.20)
     local travel=math.max(0,dist-1.03)*progress*progress*(3-2*progress)
     x=boatStation[1]+travel*dx/math.max(.01,dist);z=boatStation[2]+travel*dz/math.max(.01,dist)
     a.x,a.z=x,z
     lean=7+18*math.sin(math.pi*math.min(1,math.max(0,u-.13)/.66))
    else lean=8 end
    arm=-35+14*math.sin(t*1.9)*(1-turn)
   elseif look then yaw=math.atan(target.x-x,target.z-z);arm=-13+5*math.sin(t*1.8);lean=3 end
  elseif (q=="16" or q=="17") and (name=="pei" or name=="de") then
   local partner=name=="pei" and c.h.s.hero or c.h.s.actors.pei;yaw=math.atan(partner.x-x,partner.z-z);arm=name=="pei" and -23 or -6;nod=4*math.sin(t*1.4)
  elseif look then yaw=math.atan(target.x-x,target.z-z);arm=-10+6*math.sin(t*1.7);nod=3*math.sin(t*1.4)
  elseif name=="smith" then arm=-40-24*math.sin(t*2.4)
  elseif name=="vendor" or name=="farmer" then arm=-16-9*math.sin(t*1.5) end
  if not d.active then
   if not look and name=="boatman" then yaw=a.heading+.55*math.sin(t*.52) end
   if not look and name=="farmer" then x=x+.44*math.sin(t*.7);arm=-24+10*math.sin(t*2.1) end
   local from=n.socialYaw or yaw
   yaw=from+math.atan(math.sin(yaw-from),math.cos(yaw-from))*(1-math.exp(-elapsed*4))
   n.socialYaw=yaw
  else n.socialYaw=nil end
  n.root.visible=not (d.active and d.shot[2]<=2);n.root.position=V(x,y,z);n.root.angleY=math.deg(yaw)
  if name=="boatman" then
   self.lineRoot.visible=n.root.visible
   local handling=(q=="07" or q=="08" and u<.55 or q=="" and not look)
   local handX=handling and .16*math.cos(yaw)+.15*math.sin(yaw) or -.16
   local handZ=handling and -.16*math.sin(yaw)+.15*math.cos(yaw) or .14
   local handY=handling and .46+.026*math.sin(t*1.9) or .045
   local ax,ay,az=-.46,.32,.24
   for j,seg in ipairs(self.line) do
    local v=j/#self.line;local bx=-.46+(handX+.46)*v;local bz=.24+(handZ-.24)*v
    local by=.32+(handY-.32)*v-.08*math.sin(v*math.pi)
    local dx,dy,dz=bx-ax,by-ay,bz-az;local flat=math.sqrt(dx*dx+dz*dz)
    seg.position=V((ax+bx)/2,(ay+by)/2,(az+bz)/2);seg.scale=V(.018,.018,math.sqrt(flat*flat+dy*dy))
    seg.angleY=math.deg(math.atan(dx,dz));seg.angleX=-math.deg(math.atan(dy,flat));ax,ay,az=bx,by,bz
   end
  end
  n.right.angleZ=0;n.head.angleY=0
  if name=="boatman" and q=="11" then
   local bridge=d.marks.bridge;local bearing=math.atan(bridge[1]-x,bridge[3]-z)
   local delta=math.atan(math.sin(bearing-yaw),math.cos(bearing-yaw))
   local reach=math.sin(math.pi*u)
   n.head.angleY=math.deg(math.max(-.55,math.min(.55,delta)))*reach
   n.right.angleZ=(delta<0 and 54 or -54)*reach;arm=-20-36*reach
  end
  n.head.angleX=lean+nod;n.right.angleX=arm;n.left.angleX=lean>5 and arm*.75 or -4;n.body.angleX=lean*.25
 end
 for j,a in ipairs(self.extras) do
  local pos=a.base;local phase=t*(j>=4 and 1.7 or .73)+j
  local proposed=j==3 and .94*math.sin(phase) or 0
  local step=proposed
  if j==3 then
   local near=(c.g.map.x-pos[1]-(a.step or 0))^2+(c.g.map.y-pos[2])^2<1.55^2
   if near or not c.g.map:clear(pos[1]+proposed,pos[2]) then step=a.step or 0 end
   a.step=step
  end
  a.root.position=V(pos[1]+step,.03,pos[2]);a.root.angleY=j>=4 and 176 or j==3 and (math.cos(phase)>0 and 90 or -90) or (j==1 and 2 or 182)
  local social=math.rad(a.root.angleY);local player=c.g.map
  if (player.x-pos[1]-step)^2+(player.y-pos[2])^2<2.25^2 then social=math.atan(player.x-pos[1]-step,player.y-pos[2]) end
  local prev=a.socialYaw or social;a.socialYaw=prev+math.atan(math.sin(social-prev),math.cos(social-prev))*(1-math.exp(-elapsed*4))
  a.root.angleY=math.deg(a.socialYaw)
  a.right.angleX=(j>=4 and -49 or -22)+math.sin(phase)*(j>=4 and 30 or 16);a.head.angleY=7*math.sin(phase*.6);a.head.angleX=j<=2 and 6*math.sin(t*1.8+j*2.7) or 0
 end
 local ripples=self.nodes["water-ripples"];if ripples then ripples.x=.09*math.sin(t*.55);ripples.z=.04*math.sin(t*.71) end
 if self.ember then self.ember.scale=V(1,.92+.12*math.sin(t*7),1) end
end
return Q
