-- Far tactical rendering. Combat, health and target selection keep their individual actors.
local D=require("Dora")
local L={};L.__index=L
local warmTargets={
 {"5-1",4},{"6-1",4},{"5-2",2},{"6-2",2},
 {"5-3",1},{"6-3",1},{"5-4",1},{"6-4",1},
}

local function poolFor(self,key)
 local pool=self.pools[key]
 if not pool then pool={used=0};self.pools[key]=pool end
 return pool
end

local cachedPaths={}
local function groupPath(key)
 if not cachedPaths[key] then
  local coloredKey=key:gsub("^4%-","2-")
  local path="catalog_battle/lod/group-"..coloredKey..".glb"
  cachedPaths[key]=D.Content:exist(path) and path or "overview/u"..key..".glb"
 end
 return cachedPaths[key]
end
local preparing=false
function L.prepareAssets(entryPaths)
 if preparing then return end
 local paths,queued={},{}
 for _,path in ipairs(entryPaths or {}) do
  if D.Cache:getLoadState(path)=="none" then paths[#paths+1]=path end
 end
 for count=1,8 do
  for skin=1,6 do
   local path=groupPath(skin.."-"..count)
   if not queued[path] and D.Cache:getLoadState(path)=="none" then paths[#paths+1]=path;queued[path]=true end
  end
 end
 if #paths==0 then return end
 preparing=true
 D.thread(function()
  D.Cache:loadAsync(paths)
  preparing=false
 end)
end

local function addProxy(self,key,pool)
 local node=assert(D.Model3D(groupPath(key)))
 node.visible=false;self.figures:addChild(node);pool[#pool+1]=node
 return node
end

local function warmOne(self)
 while warmTargets[self.warmIndex] do
  local target=warmTargets[self.warmIndex]
  local pool=poolFor(self,target[1])
  if #pool<target[2] then addProxy(self,target[1],pool);return end
  self.warmIndex=self.warmIndex+1
 end
end

function L.new(c,field)
 -- The detailed world stays resident at every camera distance.
 local figures=D.Node3D();field.root:addChild(figures);figures.visible=false
 return setmetatable({c=c,field=field,figures=figures,pools={},elapsed=1,bins={},scratch={},warmIndex=1},L)
end
function L:set(active)
 if active==self.active then return end
 self.active=active;self.field.remote=active;self.figures.visible=true;self.elapsed=1
 self.c.dressing.staticWorld:setOverview(active,self.c.dressing.streamingBattle)
end
function L:update(b,dt)
 local pose=self.field.drawPose
 if not pose then return end
 -- Prepare a small reserve across deployment frames. Live combat still allocates on demand.
 if self.active and dt>0 and (b.phase=="部署" or b.phase=="间歇") then warmOne(self) end
 self.elapsed=self.elapsed+dt
 if self.elapsed<.10 then return end
 self.elapsed=0
 local bins,scratch=self.bins,self.scratch
 -- Tactical views can show several formations at once. Keep individual
 -- actors around the lens, the point of focus, and the player.
 local individualRange=b.heroMode and 30 or 18
 for key in pairs(bins) do bins[key]=nil end
 local used=0
 local function add(a,skin)
  if not a then return end
  a.farProxy=false
  if a.hp<=0 or a.escaped or a.boss or a.transit then return end
  if not self.active then
   if b.phase~="交战" or (a.x-pose[1])^2+(a.z-pose[3])^2<individualRange^2
    or (a.x-pose[4])^2+(a.z-pose[6])^2<4^2
    or (a.x-b.hero.x)^2+(a.z-b.hero.z)^2<3^2 then return end
   a.farProxy=true
  end
  local y=a.bridgeFootY or a.floorY or 0
  local key=skin..":"..math.floor(a.x/4.8)..":"..math.floor(a.z/4.8)..":"..math.floor(y/.75)
  -- A grouped silhouette can cross a parapet even if each source foot is clear.
  local bin=bins[key]
  if not bin then
   used=used+1
   bin=scratch[used]
   if not bin then bin={members={}};scratch[used]=bin end
   bin.skin,bin.count,bin.checkSurface,bin.checkBridge=skin,0,nil,nil
   bins[key]=bin
  end
  bin.checkSurface=bin.checkSurface or a.wallAdjacent
  bin.checkBridge=bin.checkBridge or a.onStoneArch or a.bridgeFootY~=nil
  bin.count=bin.count+1
  bin.members[bin.count]=a
 end
 for _,u in ipairs(b.units) do
  for i=u.first,u.first+u.roster-1 do add(b.allies[i],b.allies[i].skin or u.skin or u.kind) end
 end
 for _,a in ipairs(b.enemies) do add(a,a.kind==1 and 5 or 6) end
 for _,pool in pairs(self.pools) do pool.used=0 end
 local function renderGroup(bin,first,count)
  local x,y,z,dx,dz=0,0,0,0,0
  for i=first,first+count-1 do
   local a=bin.members[i];x=x+a.x;y=y+(a.bridgeFootY or a.floorY or 0);z=z+a.z
   dx=dx+math.sin(a.yaw);dz=dz+math.cos(a.yaw)
  end
  x,y,z=x/count,y/count,z/count
  local yaw=math.atan(dx,dz)
  if (bin.checkSurface or bin.checkBridge) and count>1 then
   -- Check the body footprint, including the second row in grouped meshes.
   local w=.31+.24*(math.min(count,4)-1)
   local d=count>4 and .48 or .22
   local co,si=math.cos(yaw),math.sin(yaw)
   local function mismatch(sx,sz)
    local px,pz=x+co*sx+si*sz,z-si*sx+co*sz
    local height=b.surfaceMap:fortDeck(px,pz)
    if not height and bin.checkBridge then height=b.surfaceMap:bridgeHeight(px,pz) end
    height=height or 0
    return math.abs(height-y)>.025 or height==0 and b.surfaceMap:waterAt(px,pz)
   end
   if mismatch(0,0) or mismatch(w,d) or mismatch(-w,d) or mismatch(w,-d) or mismatch(-w,-d) then
    local left=math.floor(count/2)
    renderGroup(bin,first,left);renderGroup(bin,first+left,count-left)
    return
   end
  end
  local key=bin.skin.."-"..count
  local pool=poolFor(self,key)
  pool.used=pool.used+1
  local node=pool[pool.used]
  if not node then node=addProxy(self,key,pool) end
  node.position=D.Vec3(x,y,z);node.angleY=math.deg(yaw);node.visible=true
 end
 for _,bin in pairs(bins) do
  for first=1,bin.count,8 do renderGroup(bin,first,math.min(8,bin.count-first+1)) end
 end
 for _,pool in pairs(self.pools) do for i=pool.used+1,#pool do pool[i].visible=false end end
end
function L:close()
 self:set(false)
end
return L
