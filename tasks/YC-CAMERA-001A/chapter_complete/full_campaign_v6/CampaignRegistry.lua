local D=require("Dora")
local R=require("registry")
local data=require("registry_data")
local A=require("APackActors")

-- The campaign draws these actors on its own root. Keep only the map anchors here.
local staged={boat=true,merchant=true,farmer=true,keeper=true,pei=true,de=true,smith=true,uncle=true}
local M={}
function M.new(root,log)
 local registry=setmetatable({data=data,root=root,items={},log=log,count=0},{__index=R})
 local bindings=require("visual_bindings")
 for _,spec in ipairs(data.instances) do
  local id=spec.id
  local item={spec=spec};registry.items[id]=item
  if staged[id] or id=="scout" then
   if id=="scout" then
    item.actor=A.new(root,"resident")
    item.node,item.path=item.actor.root,A.paths.resident
   else
    item.node=D.Node3D();root:addChild(item.node)
    item.node.visible=false
   end
   item.node.position=D.Vec3(table.unpack(spec.position));item.node.angleY=spec.yaw
   item.lift,item.yaw=0,0
   registry.count=registry.count+1
  elseif id=="main_bridge" then
   -- This registry slot still owns the frozen collision and story identity.
   -- The visible arch is mounted by V6Scene at its registered axis.
   local node=D.Node3D();root:addChild(node);node.visible=false
   item.node,item.lift,item.yaw=node,0,0
   registry.count=registry.count+1
  else
   local replacement=bindings[spec.asset_id] and bindings[spec.asset_id][spec.variant]
   registry:replace(id,replacement and replacement.path or data.variants[spec.variant].candidate,replacement)
  end
 end
 log(("registry: %d campaign visuals and anchors"):format(registry.count))
 return registry
end
return M
