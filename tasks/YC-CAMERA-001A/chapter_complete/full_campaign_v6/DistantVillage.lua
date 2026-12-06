local D=require("Dora")
local Startup=require("CampaignStartup")
local Catalog=require("CatalogSceneModels")
local standing=require("V6BattleScene")
local Groups={}
Groups.__index=Groups
local regions=require("ExploreBatchData")

local function matches(id,region)
 for _,prefix in ipairs(region.prefixes) do
  if id:sub(1,#prefix)==prefix then return true end
 end
 return false
end

local function distance2(x,z,b)
 local dx=math.max(b[1]-x,0,x-b[2])
 local dz=math.max(b[3]-z,0,z-b[4])
 return dx*dx+dz*dz
end

local function show(group,enabled)
 if group.shown==enabled then return end
 group.shown=enabled
 group.mesh.visible=enabled
 if enabled then
  for i,node in ipairs(group.nodes) do
   group.saved[i]=node.visible
   node.visible=false
  end
 else
  for i,node in ipairs(group.nodes) do node.visible=group.saved[i] end
 end
end

function Groups.new(dressing)
 local g=dressing.c.g
 local self=setmetatable({groups={}},Groups)
 for _,region in ipairs(regions) do
  local mesh=D.Model3D("scene_new/explore-"..region.id..".glb")
  if mesh then
   g.root:addChild(mesh);mesh.visible=false
   local low,high=mesh:getLocalBoundsMin(),mesh:getLocalBoundsMax()
   local group={mesh=mesh,region=region,nodes={},ids={},saved={},shown=false,intact=true,
                bottom=low.y,top=high.y}
   for _,id in ipairs(standing.registry) do
    if matches(id,region) then
     local item=g.registry.items[id]
     group.nodes[#group.nodes+1]=assert(item and item.node,id)
     group.ids[id]=true
    end
   end
   for _,id in ipairs(standing.decor) do
    if matches(id,region) then group.nodes[#group.nodes+1]=assert(dressing.nodes[id],id) end
   end
   self.groups[#self.groups+1]=group
  end
  Startup.checkpoint()
 end
 local replace=g.registry.beforeReplace
 g.registry.beforeReplace=function(id)
  for _,group in ipairs(self.groups) do
   if group.ids[id] then show(group,false);group.intact=false end
  end
  if replace then replace(id) end
 end
 return self
end

function Groups:update(pose,map,elevated)
 for _,group in ipairs(self.groups) do
  -- Both the player and the lens stay clear of close-up facade/door transitions.
  local safe=group.shown and 9 or 12
  local enabled=pose and group.intact or false
  if enabled then
   -- In tactical overview, compare against the actual height of the building group.
   local vertical=elevated and math.max(group.bottom-pose[2],0,pose[2]-group.top) or 0
   for _,b in ipairs(group.region.areas) do
    if distance2(pose[1],pose[3],b)+vertical^2<=safe^2 or distance2(map.x,map.y,b)<=safe^2 then enabled=false;break end
   end
  end
  show(group,enabled)
 end
end
function Groups:shows(id)
 for _,group in ipairs(self.groups) do
  if group.shown and group.ids[id] then return true end
 end
 return false
end
return Groups
