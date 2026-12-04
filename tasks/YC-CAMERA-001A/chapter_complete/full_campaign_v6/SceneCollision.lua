-- Local boxes use the same transform as the visible V6 placement. Dimensions
-- describe solid parts, so openings, bridge channels and walkable decks stay clear.
local D=require("Dora")
local Arch=require("StoneArch")
local Collision={}
Collision.__index=Collision
local cellSize=4
local empty={}
local parts={
 ["mooring-set"]={{0,.24,0,.17,.48,.18}},
 ["net-rack"]={{-.37,.485,0,.074,.97,.086},{.37,.485,0,.074,.97,.086},
  {0,.53,.028,.64,.60,.04}},
 basket={{0,.20,0,.49,.34,.48}},
 ["water-jar"]={{0,.31,0,.67,.62,.67}},
 sack={{0,.19,0,.43,.38,.43}},
 well={{-.50,.21,0,.22,.42,.87},{.50,.21,0,.22,.42,.87},{0,.21,-.50,.87,.42,.22},
  {0,.21,.50,.87,.42,.22},{-.48,.77,0,.10,.72,.09},{.48,.77,0,.10,.72,.09},
  {0,1.167,0,1.10,.135,.12}},
 anvil={{.04,.30,0,.59,.15,.24},{0,.12,0,.28,.24,.24}},
 grindstone={{0,.23,0,.52,.46,.42}},
 ["cart-frame"]={{0,.535,0,1.01,.38,.65},{.11,.305,-.42,.49,.59,.077},
  {.11,.305,.42,.49,.59,.077}},
 ["folding-screen"]={{0,.65,.01,1.21,1.13,.09}},
 barricade={{0,.51,0,1.64,.13,.11}},
 ["survey-pole"]={{0,.98,0,.068,1.96,.074}},
 ["stone-pile"]={{0,.17,0,.92,.34,.40}},
 ["worksite-scaffold"]={{0,1.407,0,3.50,.074,1.36}},
 ["modern-sign"]={{-.27,.625,0,.077,1.25,.08},{.27,.625,0,.077,1.25,.08},
  {0,.985,0,.73,.51,.072}},
 ["canopy-tree"]={{0,.77,0,.24,1.54,.24}},
 ["willow-tree"]={{0,.72,0,.24,1.44,.24}},
}
for _,x in ipairs({-1.65,0,1.65}) do
 for _,z in ipairs({-.70,.70}) do
  table.insert(parts["worksite-scaffold"],{x,1.04,z,.116,2.08,.116})
 end
end
for _,x in ipairs({-.69,-.46,-.23,0,.23,.46,.69}) do
 table.insert(parts.barricade,{x,.46,-.045,.104,.94,.18})
end

local function cell(n) return math.floor(n/cellSize) end

local function add(self,id,zone,x,y,z,w,h,d,yaw)
 local angle=math.rad(yaw)
 local c,s=math.cos(angle),math.sin(angle)
 local a,b=w*.5,d*.5
 local item={id=id,zone=zone,x=x,y=y,z=z,w=w,h=h,d=d,yaw=yaw,c=c,s=s,a=a,b=b,
  low=y-h*.5,high=y+h*.5}
 local xExtent,zExtent=a*math.abs(c)+b*math.abs(s),a*math.abs(s)+b*math.abs(c)
 item.minX,item.maxX=x-xExtent,x+xExtent
 item.minZ,item.maxZ=z-zExtent,z+zExtent
 local cells=self.cells
 for ix=cell(x-xExtent),cell(x+xExtent) do
  local row=cells[ix] or {};cells[ix]=row
  for iz=cell(z-zExtent),cell(z+zExtent) do
   local bucket=row[iz] or {};row[iz]=bucket;bucket[#bucket+1]=item
  end
 end
 self.boxes[#self.boxes+1]=item
end

local function inZone(zone,phase,folk)
 return zone=="village" or zone==phase or zone=="folk" and folk
end

function Collision.new(game,placements)
 local self=setmetatable({game=game,boxes={},cells={},byBody={}},Collision)
 for _,p in ipairs(placements) do
  local spec=p.spec
  local x,y,z=table.unpack(spec.pos)
  local s=spec.scale
  local angle=math.rad(spec.yaw)
  local cs,sn=math.cos(angle),math.sin(angle)
  for _,b in ipairs(spec.boxes or parts[spec.reuse or spec.id] or empty) do
   add(self,spec.id,spec.zone,x+s*(b[1]*cs+b[3]*sn),y+s*b[2],z+s*(-b[1]*sn+b[3]*cs),
    b[4]*s,b[5]*s,b[6]*s,spec.yaw)
  end
 end

 -- Parapets are 2.25 H from the centerline of the fitted arch. Follow the
 -- rising deck in short runs so the boxes do not fill the navigation arch.
 local alongYaw=math.deg(math.atan(-Arch.uz,Arch.ux))
 local run=2*Arch.half/24
 for _,side in ipairs({-2.25,2.25}) do
  for i=0,23 do
   local a=-Arch.half+i*run
   local b=a+run
   local x,z=Arch.world((a+b)*.5,side)
   local low=math.min(Arch.deck(a),Arch.deck(b))+.01
   local high=math.max(Arch.deck(a),Arch.deck(b))+.38
   add(self,"main-bridge-rail","village",x,(low+high)*.5,z,run+.012,high-low,.19,alongYaw)
  end
 end

 -- Measured top rails of the two sides of the western bridge, in map space.
 for _,edge in ipairs({{18.898,59.971,31.715,74.507},{21.471,57.701,34.289,72.237}}) do
  local ax,az,bx,bz=table.unpack(edge)
  local dx,dz=bx-ax,bz-az
  local run=math.sqrt(dx*dx+dz*dz)/8
  local yaw=math.deg(math.atan(-dz,dx))
  for i=0,7 do
   local t=(i+.5)/8
   local low=(i==0 or i==7) and .01 or .12
   add(self,"west-bridge-rail","village",ax+t*dx,(low+.60)*.5,az+t*dz,run+.015,.60-low,.19,yaw)
  end
 end
 return self
end

function Collision:sync(phase,folk)
 if self.phase==phase and self.folk==folk then return end
 self.phase,self.folk=phase,folk
 local native=self.game.native
 for _,b in ipairs(self.boxes) do
  if inZone(b.zone,phase,folk) then
   if not b.body then
    b.body=native:box(b.x,b.y,b.z,b.w,b.h,b.d,b.yaw)
    self.byBody[b.body]=true
   end
  elseif b.body then
   self.byBody[b.body]=nil
   b.body:removeFromParent();native.count=native.count-1;b.body=nil
  end
 end
end

-- Map headroom already checks the indexed scene boxes. Keep the original
-- wall/roof ray independent so a newly blocked old save can recover.
function Collision:baseHeadroom(x,y,z,height)
 local top,bottom=y+height+.005,y+.02
 local clear=true
 self.game.native.world:raycast(D.Vec3(x,top,z),D.Vec3(x,bottom,z),function(body)
  if not self.byBody[body] then clear=false end
  return true
 end)
 return clear and not self.game.doorwork:hit(x,top,z,x,bottom,z)
end

local function distance(b,x,z)
 local dx,dz=x-b.x,z-b.z
 local u,v=dx*b.c-dz*b.s,dx*b.s+dz*b.c
 local du,dv=math.abs(u)-b.a,math.abs(v)-b.b
 if du<=0 and dv<=0 then return math.max(du,dv) end
 return math.sqrt(math.max(0,du)^2+math.max(0,dv)^2)
end

function Collision:blocker(x,z,foot,radius,height,phase,fromX,fromZ)
 local activePhase=phase or self.phase
 local folk=not phase and self.folk
 for ix=cell(x-radius),cell(x+radius) do
  local row=self.cells[ix]
  if row then for iz=cell(z-radius),cell(z+radius) do
   for _,b in ipairs(row[iz] or empty) do
    if inZone(b.zone,activePhase,folk) and foot<b.high-.005 and foot+height>b.low+.005 then
     local dx,dz=x-b.x,z-b.z
     local du=math.max(0,math.abs(dx*b.c-dz*b.s)-b.a)
     local dv=math.max(0,math.abs(dx*b.s+dz*b.c)-b.b)
     if du*du+dv*dv<radius*radius
      and (not fromX or distance(b,x,z)<=distance(b,fromX,fromZ)+.00001) then return b end
    end
   end
  end end
 end
end

function Collision:constrain(ax,az,bx,bz,foot,radius,height,phase)
 local dx,dz=bx-ax,bz-az
 if dx==0 and dz==0 then return bx,bz end
 local n=math.max(1,math.ceil(math.sqrt(dx*dx+dz*dz)/.055))
 if n>1 then
  -- The existing steps are needed only when their swept footprint meets a
  -- box at this height. Keep the exact contact and escape tests below.
  local x0,x1=math.min(ax,bx)-radius,math.max(ax,bx)+radius
  local z0,z1=math.min(az,bz)-radius,math.max(az,bz)+radius
  local possible=false
  local activePhase=phase or self.phase
  local folk=not phase and self.folk
  for ix=cell(x0),cell(x1) do
   local row=self.cells[ix]
   if row then for iz=cell(z0),cell(z1) do
    for _,b in ipairs(row[iz] or empty) do
     if b.minX<=x1 and b.maxX>=x0 and b.minZ<=z1 and b.maxZ>=z0
      and foot<b.high-.005 and foot+height>b.low+.005 and inZone(b.zone,activePhase,folk) then
      possible=true;break
     end
    end
    if possible then break end
   end end
   if possible then break end
  end
  if not possible then return bx,bz end
 end
 local x,z=ax,az
 for i=1,n do
  local px,pz=ax+i*dx/n,az+i*dz/n
  if self:blocker(px,pz,foot,radius,height,phase,x,z) then return x,z end
  x,z=px,pz
 end
 return x,z
end

function Collision:restorePoint(map,x,z,phase)
 local foot=map:elevation(x,z)
 local r,h=map.data.actor.radius,map.data.actor.height
 if not map:clear(x,z,foot,true) or not self:blocker(x,z,foot,r,h,phase) then return end
 for i=1,14 do
  for j=0,23 do
   local a=j*math.pi/12
   local dx,dz=i*.05*math.cos(a),i*.05*math.sin(a)
   local px,pz=x+dx,z+dz
   if math.abs(map:elevation(px,pz)-foot)<.10 and not self:blocker(px,pz,foot,r,h,phase) then
    local clear=true
    for k=1,i do
     local qx,qz=x+dx*(k/i),z+dz*(k/i)
     local prevX,prevZ=x+dx*((k-1)/i),z+dz*((k-1)/i)
     if not map:clear(qx,qz,foot,true) or math.abs(map:elevation(qx,qz)-foot)>=.10
      or self:blocker(qx,qz,foot,r,h,phase,prevX,prevZ) then clear=false;break end
    end
    if clear then return px,pz end
   end
  end
 end
end

return Collision
