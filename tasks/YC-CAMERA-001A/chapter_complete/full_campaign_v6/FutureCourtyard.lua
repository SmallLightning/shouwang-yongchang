local D=require("Dora")
local V=D.Vec3
local Courtyard={}

function Courtyard.install(stage)
 local root=D.Node3D()
 root.x=90
 stage.root:addChild(root)
 stage.futureCourtyard=root
 local function prop(asset,x,y,z,scale,yaw)
  local node=assert(D.Model3D(asset))
  root:addChild(node)
  node.position=V(x,y,z)
  node.scale=V(scale,scale,scale)
  node.angleY=yaw or 0
 end

 prop("motion/future-courtyard.glb",0,0,0,1)
 prop("motion/future-backstreets.glb",0,0,0,1)
 prop("motion/future-horizon.glb",0,0,0,1)
 -- Supply crates on the left and repair materials on the right.
 prop("v2models/furn-crate.glb",-7.61,.005,6.40,.94,7)
 prop("v2models/furn-crate.glb",-8.21,.005,6.56,.66,-13)
 prop("v2models/furn-crate.glb",-7.61,.631,6.43,.59,-8)
 prop("stages/stonecart.glb",-1.87,.006,7.08,.85,-17)
 prop("v2models/furn-crate.glb",-2.83,.006,6.79,.67,12)
 prop("v6models/torch.glb",-6.90,1.18,6.66,.81)
 prop("v6models/torch.glb",-3.26,1.23,7.18,.81,180)

 local key=stage.keyLight
 key.angles=V(-34,-63,0)
 key.color=D.Color3(0xdde9fc)
 key.intensity=1.18
 key.castShadow=true
 key.shadowBias=.004
 key.shadowNormalBias=.02
 key.shadowSoftness=1.2

 local fill=D.DirectionalLight3D()
 root:addChild(fill)
 fill.angles=V(-63,128,0)
 fill.color=D.Color3(0xd8e2ef)
 fill.intensity=.14
 fill.castShadow=false

 for _,position in ipairs({{-6.85,1.64,6.50},{-3.32,1.68,7.00}}) do
  local light=D.PointLight3D()
  root:addChild(light)
  light.position=V(table.unpack(position))
  light.color=D.Color3(0xffa855)
  light.range=2.05
  light.intensity=1.85
 end
end

return Courtyard
