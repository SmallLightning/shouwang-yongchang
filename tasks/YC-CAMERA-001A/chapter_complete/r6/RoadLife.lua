local D=require("Dora")
local specs=require("RoadData")
local Road={}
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
  if e[11]=="lift" then
   stage:part(a.body,.08,.71,0,1.03,.035,.035,0x926b40)
   for _,side in ipairs({-.35,.50}) do stage:part(a.body,side,.48,0,.20,.21,.19,0xb69666) end
  elseif e[11]=="evacuate" then
   stage:part(a.body,0,.55,-.15,.28,.24,.15,0x756047)
   stage:part(a.body,0,.54,-.24,.055,.23,.026,0xbcaa89)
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
  if active then
   local t=self.clock*(s.day==3 and 1.55 or .90)+j
   local x,z=e[3]+.56,e[4]+.64
   local carrying=e[11]=="lift" or e[11]=="evacuate"
   if a.track then x,z=a.track.x,a.track.z end
   local near=(g.map.x-x)^2+(g.map.y-z)^2<2.3^2
   a.walkClock=(a.walkClock or j)+((not near and dt) or 0)*.77
   local stride=carrying and .90 or .10
   local nextX=x+stride*math.sin(a.walkClock)
   if a.track then
    local u=.82*math.sin(a.walkClock);x=x+a.track.dx*u;z=z+a.track.dz*u
   elseif g.map:clear(nextX,z) then x=nextX end
   a.root.position=D.Vec3(x,g.map:elevation(x,z),z)
   if e[11]=="evacuate" then a.body.angleX=8 end
   local yaw=e[11]=="drill" and math.rad(170) or carrying and (math.cos(a.walkClock)>0 and math.pi/2 or -math.pi/2) or math.rad(-65+8*math.sin(t*.45))
   if a.track then yaw=math.atan(a.track.dx,a.track.dz)+(math.cos(a.walkClock)<0 and math.pi or 0) end
   if near then yaw=math.atan(g.map.x-x,g.map.y-z) end
   local prev=a.socialYaw or yaw;a.socialYaw=prev+math.atan(math.sin(yaw-prev),math.cos(yaw-prev))*(1-math.exp(-dt*4))
   a.root.angleY=math.deg(a.socialYaw)
   a.right.angleX=e[11]=="drill" and -37-28*math.sin(t*2) or e[11]=="lift" and -39 or -12-8*math.sin(t)
   a.left.angleX=e[11]=="lift" and -35 or -7;a.head.angleY=10*math.sin(t*.6)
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
 g:save();self.c:emit(e[10],"road help "..e[1],{e[3],e[4]})
 return true
end
return Road