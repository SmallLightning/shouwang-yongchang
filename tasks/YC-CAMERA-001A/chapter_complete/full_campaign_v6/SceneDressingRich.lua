local D=require("Dora")
local Startup=require("CampaignStartup")
local L={}
L.__index=L

function L.new(parent)
 local self=setmetatable({enabled=true,batches={},colliders={}},L)
 if D.Content:exist("scene_dressing/colliders.lua") then
  self.colliders=require("scene_dressing.colliders")
 end
 if not D.Content:exist("scene_dressing/batches.lua") then return self end
 for _,region in ipairs(require("scene_dressing.batches")) do
  if D.Content:exist(region.path) then
   local node=D.Model3D(region.path)
   if node then
    node.visible=false
    parent:addChild(node)
    self.batches[#self.batches+1]={node=node,bounds=region}
   end
  end
  Startup.checkpoint()
 end
 return self
end

local function distanceSquared(b,eye)
 local dx=math.max(b.x0-eye.x,0,eye.x-b.x1)
 local dz=math.max(b.z0-eye.z,0,eye.z-b.z1)
 return dx*dx+dz*dz+eye.y*eye.y
end

function L:update(eye,battle)
 local nearest,distance
 if self.enabled and battle and eye.y<15 then
  for _,batch in ipairs(self.batches) do
   local d=distanceSquared(batch.bounds,eye)
   if d<15^2 and (not distance or d<distance) then nearest,distance=batch,d end
  end
 end
 for _,batch in ipairs(self.batches) do
  local radius=batch.node.visible and 30 or 27
  local visible=self.enabled and (battle and batch==nearest or not battle
   and distanceSquared(batch.bounds,eye)<radius^2) or false
  if visible~=batch.node.visible then batch.node.visible=visible end
 end
end

function L:set(enabled)
 self.enabled=enabled
 if not enabled then
  for _,batch in ipairs(self.batches) do batch.node.visible=false end
 end
end

function L:blocks(x,z,radius)
 if not self.enabled then return false end
 local r=radius or .24
 for _,c in ipairs(self.colliders) do
  local limit=c[3]+r
  local dx,dz=x-c[1],z-c[2]
  if math.abs(dx)<limit and math.abs(dz)<limit and dx*dx+dz*dz<limit*limit then
   return true
  end
 end
 return false
end

return L
