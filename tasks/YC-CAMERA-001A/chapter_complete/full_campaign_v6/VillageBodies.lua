-- Exploration-only civilian bodies. Dialogue and pathfinding keep their own target radii.
local Bodies={radius=.42}
local function visible(n)
 while n do
  if not n.visible then return false end
  n=n.parent
 end
 return true
end
local function distance2(x,z,n)
 return (x-n.x)^2+(z-n.z)^2
end
function Bodies.install(c)
 local g,m=c.g,c.g.map
 local groups={c.dressing.actors,c.dressing.extras,c.road.actors,c.worldPeople,c.estateScene.guests}
 local baseMove,baseClear=m.move,m.clear
 local active
 local close={}
 local function gather(x,z,y)
  for i=#close,1,-1 do close[i]=nil end
  for _,group in ipairs(groups) do
   for _,actor in pairs(group) do
    local n=actor.root
    if distance2(x,z,n)<3.3^2 and y<n.y+1.04 and y+.92>n.y and visible(n) then
     close[#close+1]=n
    end
   end
  end
 end
 local function blocked(x,z,limit,fromX,fromZ)
  for _,n in ipairs(close) do
   local d=distance2(x,z,n)
   if d<limit and (not fromX or d<=distance2(fromX,fromZ,n)) then return true end
  end
 end
 function m:waypointOccupied(x,z)
  gather(x,z,self:elevation(x,z))
  return blocked(x,z,Bodies.radius^2)
 end
 function m:clear(x,z,...)
  if active and blocked(x,z,active,self.x,self.y) then return false end
  return baseClear(self,x,z,...)
 end
 local function recovery(x,z,limit)
  local nearest,best=nil,limit
  for _,n in ipairs(close) do
   local d=distance2(x,z,n)
   if d<best then nearest,best=n,d end
  end
  if not nearest then return x,z end
  local a=math.atan(z-nearest.z,x-nearest.x)
  for k=0,16 do
   local angle=a+math.ceil(k/2)*(k%2==0 and -1 or 1)*math.pi/8
   local radius=math.sqrt(limit)+.015
   local px,pz=nearest.x+radius*math.cos(angle),nearest.z+radius*math.sin(angle)
   if not blocked(px,pz,limit) and baseClear(m,px,pz) and math.abs(m:elevation(px,pz)-m.z)<.22 then return px,pz end
  end
  return x,z
 end
 function m:move(dx,dz,dt)
  if g.story.page~="探索" or c.h.dir.active or c.tactics.b or c.wallAscent then
   return baseMove(self,dx,dz,dt)
  end
  local radius=Bodies.radius+self.data.actor.radius
  local limit=radius^2
  gather(self.x,self.y,self.z+(c.air or 0))
  if #close==0 then return baseMove(self,dx,dz,dt) end
  local x,z=recovery(self.x,self.y,limit)
  self.x,self.y=x,z;self.z=self:elevation(x,z)
  local length=(dx^2+dz^2)^.5
  if length>.001 then
   local fx,fz=dx/length,dz/length
   local distance=math.min(.65,math.max(.025,self.data.actor.speed*dt))
   local best,pin=math.huge
   for _,n in ipairs(close) do
    local px,pz=x-n.x,z-n.z
    local ahead=-(px*fx+pz*fz)
    if ahead>0 then
     local f=math.min(distance,ahead)
     if (px+fx*f)^2+(pz+fz*f)^2<limit and ahead<best then best,pin=ahead,n end
    end
   end
   if pin then
    local sx,sz=x-pin.x,z-pin.z;local d=math.max(.001,math.sqrt(sx*sx+sz*sz))
    local nx,nz=sx/d,sz/d
    local tx,tz=-nz,nx
    local side=fx*tx+fz*tz
    if side<-.04 or math.abs(side)<=.04 and not baseClear(self,x+.36*tx,z+.36*tz) then tx,tz=-tx,-tz end
    dx,dz=(tx+.10*nx)*length,(tz+.10*nz)*length
   end
  end
  active=limit
  baseMove(self,dx,dz,dt)
  active=nil
 end
end
return Bodies
