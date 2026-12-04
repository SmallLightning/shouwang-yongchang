local D=require("Dora")

local zones={
 {name="market",x=63,z=70,near=16,far=19},
 {name="bridge",x=81,z=65,near=17,far=20},
 {name="shops",x=62,z=73,near=12,far=15,detail=true},
 {name="housing",x=48,z=31,near=13,far=16,detail=true},
 {name="smith",x=123,z=51,near=13,far=16,detail=true},
 {name="farm",x=147,z=103,near=14,far=17,detail=true},
}
local function distance2(x,z,zone)
 return (x-zone.x)^2+(z-zone.z)^2
end

local Riverside={}
function Riverside.install(root)
 local batches={}
 for i,zone in ipairs(zones) do
  local group=zone.detail and "site-detail-" or "riverside-detail-"
  local node=assert(D.Model3D("quality_models/"..group..zone.name..".glb"))
  root:addChild(node)
  node.visible=false
  batches[i]=node
 end
 return function(pose,enabled)
  local shaded=false
  for i,zone in ipairs(zones) do
   local node=batches[i]
   local range=node.visible and zone.far or zone.near
   local show=enabled and distance2(pose[1],pose[3],zone)+pose[2]^2<range^2
   if show~=node.visible then node.visible=show end
   if enabled and not zone.detail and distance2(pose[4],pose[6],zone) < zone.near^2 then shaded=true end
  end
  return shaded
 end
end
return Riverside