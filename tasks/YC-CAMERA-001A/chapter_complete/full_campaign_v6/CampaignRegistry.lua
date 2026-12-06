local D=require("Dora")
local Startup=require("CampaignStartup")
local R=require("registry")
local data=require("registry_data")
local A=require("APackActors")
local catalog=require("CatalogSceneModels")

-- The campaign draws these actors on its own root. Keep only the map anchors here.
local staged={boat=true,merchant=true,farmer=true,keeper=true,pei=true,de=true,smith=true,uncle=true}
-- The mesh joins the perimeter slopes to the original playable ground.
-- Navigation and the cutoff still come from the survey, not the render bounds.
local landVisual={path="quality_models/land.glb",
 visualBounds={{0,-.20,0},{170.35519,2.76725,111.61202}}}
-- The visible river extends past the playable map. Its inherited navigation
-- and story bounds are still read from registry_data.
local riverVisual={path="quality_models/river.glb",
 visualBounds={{-159.00000,-0.09500,-3.96149},{329.35519,-0.09500,135.35468}}}
local dockApron={path="scene_new/props_r04/dock-load-apron.glb"}
-- The market alley apron follows the surveyed ground beyond the former paving patch.
local marketAlleyVisual={path="quality_models/market-bridge-plaza.glb",
 visualBounds={{65.20,-.0135,71.72},{68.62,-.0078,77.44}}}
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
  elseif id=="main_bridge" or id=="second_bridge" or id=="farm-fields-01" or id=="farm-fields-02" then
   -- V6Scene owns the fitted bridge and farm models. Keep their map identities.
   local node=D.Node3D();root:addChild(node);node.visible=false
   item.node,item.lift,item.yaw=node,0,0
   registry.count=registry.count+1
  else
   local replacement=bindings[spec.asset_id] and bindings[spec.asset_id][spec.variant]
   if id=="land" then replacement=landVisual end
   if id=="river" then replacement=riverVisual end
   if id=="market-bridge-plaza" then replacement=marketAlleyVisual end
   if id=="dock-load" then replacement=dockApron end
   if id=="north-court-home-boundary" then
    replacement={path="scene_new/props_r04/north-court-home-boundary.glb"}
   end
   local fallback=replacement or {path=data.variants[spec.variant].candidate}
   local candidate=catalog.binding(spec.variant)
   if candidate then registry:replace(id,candidate,nil,fallback)
   else registry:replace(id,fallback.path,replacement) end
  end
  Startup.checkpoint()
 end
 log(("registry: %d campaign visuals and anchors"):format(registry.count))
 return registry
end
return M
