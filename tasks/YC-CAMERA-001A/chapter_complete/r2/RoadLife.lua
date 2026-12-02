local D=require("Dora")
local specs=require("RoadData")
local Road={}
function Road.new(c)
 local root=D.Node3D();c.g.root:addChild(root)
 local actors={}
 for _,e in ipairs(specs) do
  local a=c.dressing.citizen(root,e[7]);actors[e[1]]=a
  local stage=c.h.s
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
   local stride=e[11]=="evacuate" and 1.1 or .14
   a.root.position=D.Vec3(x+stride*math.sin(t*.7),g.map:elevation(x,z),z)
   if e[11]=="evacuate" then a.body.angleX=8 end
   a.root.angleY=e[11]=="drill" and 170 or -65+8*math.sin(t*.45)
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