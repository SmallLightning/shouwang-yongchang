local D=require("Dora")
local Cart=require("WorksiteCart")
local Startup=require("CampaignStartup")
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
  Startup.checkpoint()
  return node
 end

 prop("motion/future-courtyard.glb",0,0,0,1)
 prop("motion/future-backstreets.glb",0,0,0,1)
 prop("motion/future-horizon.glb",0,0,0,1)
 prop("motion/future-ground.glb",0,0,0,1)
 -- Supply crates on the left and repair materials on the right.
 prop("v2models/furn-crate.glb",-7.61,.005,6.40,.94,7)
 prop("v2models/furn-crate.glb",-8.21,.005,6.56,.66,-13)
 prop("v2models/furn-crate.glb",-7.61,.631,6.43,.59,-8)
 Cart.fit(prop("stages/stonecart.glb",-1.87,.006,7.08,.85,-17))
 prop("v2models/furn-crate.glb",-2.83,.006,6.79,.67,12)
 prop("v6models/torch.glb",-6.90,1.18,6.66,.81)
 prop("v6models/torch.glb",-3.26,1.23,7.18,.81,180)

 local key=stage.keyLight
 key.angles=V(-31,-56,0)
 key.color=D.Color3(0xc4d5ec)
 key.intensity=.99
 key.castShadow=true
 key.shadowBias=.0032
 key.shadowNormalBias=.017
 key.shadowSoftness=1.35

 local fill=D.DirectionalLight3D()
 root:addChild(fill)
 fill.angles=V(-63,128,0)
 fill.color=D.Color3(0xbdcee2)
 fill.intensity=.17
 fill.castShadow=false

 -- The inner facade is at z=-1.96. The light stays inside the courtyard.
 for index,x in ipairs({-2.28,2.28}) do
  prop("v6models/torch.glb",x,.79,-1.82,.91,index==2 and 180 or 0)
  local light=D.PointLight3D()
  root:addChild(light)
  light.position=V(x,1.52,-1.39)
  light.color=D.Color3(0xffac62)
  light.range=2.82
  light.intensity=index==1 and 5.1 or 4.7
 end
end

return Courtyard
