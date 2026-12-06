-- Immutable visual batches share the collision/interaction registry with their source nodes.
local D = require("Dora")
local Startup = require("CampaignStartup")
local StaticWorld = {}
StaticWorld.__index = StaticWorld
local overviewPaths = {
 ["scene_new/static-decor.glb"] = "scene_new/overview-static-decor.glb",
 ["scene_new/static-floor.glb"] = "scene_new/overview-static-floor.glb",
}

function StaticWorld:originals(enabled)
 for _,group in ipairs(self.groups) do
  if group.intact then
   group.mesh.visible = not enabled
   for _,node in ipairs(group.nodes) do node.visible = enabled end
  end
 end
end

function StaticWorld:compound(root,name,parts)
 local path = "quality_models/rigid-"..name..".glb"
 if not D.Content:exist(path) then return end
 local mesh = D.Model3D(path)
 if not mesh then return end
 root:addChild(mesh)
 self.groups[#self.groups+1] = {mesh=mesh,nodes=parts,intact=true}
 for _,n in ipairs(parts) do n.visible=false end
end

function StaticWorld:prepareOverview(only)
 for _,group in ipairs(self.groups) do
  local path = group.overviewPath
  if path and (not only or path==overviewPaths["scene_new/static-"..only..".glb"])
   and D.Cache:getLoadState(path) == "none" then
   D.thread(function() D.Cache:loadAsync(path) end)
  end
 end
end

function StaticWorld:setOverview(enabled,deferred)
 local pending=false
 for _,group in ipairs(self.groups) do
  if group.intact and group.overviewPath then
   if enabled and not group.overview then
    local state=D.Cache:getLoadState(group.overviewPath)
    if not deferred or state=="ready" then
     local model = D.Model3D(group.overviewPath)
     if model then
      model.visible = false
      group.source.parent:addChild(model)
      group.overview = model
     else
      group.overviewPath = nil
     end
    else
     pending=pending or state=="none" or state=="loading"
    end
   end
   local mesh = (enabled and group.overview) or group.source
   if mesh ~= group.mesh then
    mesh.visible = group.mesh.visible
    group.mesh.visible = false
    group.mesh = mesh
   end
  end
 end
 self.overviewPending=pending
end

function StaticWorld.new(dressing)
 local reg = dressing.c.g.registry
 local self = setmetatable({groups={},byId={}},StaticWorld)
 for _,spec in ipairs(require("StaticWorldData")) do
  local nodes = {}
  for _,src in ipairs(spec.sources) do
   local item = reg.items[src[1]]
   local n = spec.decor and dressing.nodes[src[1]] or item and item.node
   if not n or not n.visible or (not spec.decor and item.path ~= src[2])
    or math.abs(n.x-src[3])+math.abs(n.y-src[4])+math.abs(n.z-src[5]) > .00005
    or math.abs(n.angleY-src[6]) > .001 then break end
   local s = n.scale
   if math.abs(s.x-1)+math.abs(s.y-1)+math.abs(s.z-1) > .00001 then break end
   nodes[#nodes+1] = n
  end
  if #nodes == #spec.sources then
   local mesh = D.Model3D(spec.path)
   if mesh then
    reg.root:addChild(mesh)
    local path = overviewPaths[spec.path]
    local group = {mesh=mesh,nodes=nodes,intact=true,source=mesh,
                   overviewPath=path and D.Content:exist(path) and path or nil}
    self.groups[#self.groups+1] = group
    for i,n in ipairs(nodes) do
     n.visible = false
     if not spec.decor then self.byId[spec.sources[i][1]] = group end
    end
   end
  end
  Startup.checkpoint()
 end
 reg.beforeReplace = function(id)
  local group = self.byId[id]
  if group and group.intact then
   group.intact = false
   group.mesh.visible = false
   for _,n in ipairs(group.nodes) do n.visible = true end
  end
 end
 return self
end

return StaticWorld
