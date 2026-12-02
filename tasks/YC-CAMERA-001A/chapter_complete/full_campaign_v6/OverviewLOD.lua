-- Far tactical rendering. Combat, health and target selection keep their individual actors.
local D=require("Dora")
local L={};L.__index=L
function L.new(c,field)
 -- The detailed world stays resident at every camera distance.
 local figures=D.Node3D();field.root:addChild(figures);figures.visible=false
 return setmetatable({c=c,field=field,figures=figures,pools={},elapsed=1},L)
end
function L:set(active)
 if active==self.active then return end
 self.active=active;self.field.remote=active;self.figures.visible=true;self.elapsed=1
end
function L:update(b,dt)
 local pose=self.field.drawPose
 if not pose then return end
 self.elapsed=self.elapsed+dt
 if self.elapsed<.10 then return end
 self.elapsed=0
 local bins={}
 local function add(a,skin)
  if not a then return end
  a.farProxy=false
  if a.hp<=0 or a.escaped or a.boss or a.transit then return end
  if not self.active then
   if b.phase~="交战" or (a.x-pose[1])^2+(a.z-pose[3])^2<30^2
    or (a.x-pose[4])^2+(a.z-pose[6])^2<4^2
    or (a.x-b.hero.x)^2+(a.z-b.hero.z)^2<3^2 then return end
   a.farProxy=true
  end
  local y=a.floorY or 0
  local key=skin..":"..math.floor(a.x/4.8)..":"..math.floor(a.z/4.8)..":"..math.floor(y/.75)
  -- A grouped silhouette can cross a parapet even if each source foot is clear.
  local bin=bins[key];if not bin then bin={skin=skin,members={}};bins[key]=bin end
  bin.checkSurface=bin.checkSurface or a.wallAdjacent
  bin.members[#bin.members+1]=a
 end
 for _,u in ipairs(b.units) do
  for i=u.first,u.first+u.roster-1 do add(b.allies[i],b.allies[i].skin or u.skin or u.kind) end
 end
 for _,a in ipairs(b.enemies) do add(a,a.kind==1 and 5 or 6) end
 for _,pool in pairs(self.pools) do pool.used=0 end
 local function renderGroup(bin,first,count)
  local x,y,z,dx,dz=0,0,0,0,0
  for i=first,first+count-1 do
   local a=bin.members[i];x=x+a.x;y=y+(a.floorY or 0);z=z+a.z
   dx=dx+math.sin(a.yaw);dz=dz+math.cos(a.yaw)
  end
  x,y,z=x/count,y/count,z/count
  local yaw=math.atan(dx,dz)
  if bin.checkSurface and count>1 then
   -- Use the actual bounds of overview/u*-N.glb, including the silhouette width.
   local w=.18+.24*(math.min(count,4)-1)
   local d=count>4 and .38 or .115
   local co,si=math.cos(yaw),math.sin(yaw)
   local function mismatch(sx,sz)
    local px,pz=x+co*sx+si*sz,z-si*sx+co*sz
    local height=b.surfaceMap:fortDeck(px,pz) or 0
    return math.abs(height-y)>.025 or height==0 and b.surfaceMap:waterAt(px,pz)
   end
   if mismatch(0,0) or mismatch(w,d) or mismatch(-w,d) or mismatch(w,-d) or mismatch(-w,-d) then
    local left=math.floor(count/2)
    renderGroup(bin,first,left);renderGroup(bin,first+left,count-left)
    return
   end
  end
  local key=bin.skin.."-"..count
  local pool=self.pools[key]
  if not pool then pool={used=0};self.pools[key]=pool end
  pool.used=pool.used+1
  local node=pool[pool.used]
  if not node then node=assert(D.Model3D("overview/u"..key..".glb"));self.figures:addChild(node);pool[pool.used]=node end
  node.position=D.Vec3(x,y,z);node.angleY=math.deg(yaw);node.visible=true
 end
 for _,bin in pairs(bins) do
  for first=1,#bin.members,8 do renderGroup(bin,first,math.min(8,#bin.members-first+1)) end
 end
 for _,pool in pairs(self.pools) do for i=pool.used+1,#pool do pool[i].visible=false end end
end
function L:close()
 self:set(false)
end
return L