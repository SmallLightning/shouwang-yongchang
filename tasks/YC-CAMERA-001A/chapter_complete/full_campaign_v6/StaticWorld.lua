-- Immutable visual batches share the collision/interaction registry with their source nodes.
local D = require("Dora")
local StaticWorld = {}
StaticWorld.__index = StaticWorld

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
    local group = {mesh=mesh,nodes=nodes,intact=true}
    self.groups[#self.groups+1] = group
    for i,n in ipairs(nodes) do
     n.visible = false
     if not spec.decor then self.byId[spec.sources[i][1]] = group end
    end
   end
  end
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
