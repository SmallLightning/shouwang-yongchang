local D=require("Dora")
local Sky={}

-- Zenith, horizon, low/high cloud tint, low/high cloud alpha, upper bank height.
local palettes={
 morning={0x8fb7d0,0xe0e8d9,0xf5f2e7,0xfaf5ea,.88,.70},
 noon={0x6da9d2,0xdce9e7,0xfaf6ec,0xfffff5,.78,.66},
 sunset={0x646e96,0xf4b487,0xd39ca0,0xe8bac0,.94,.78},
 night={0x263851,0x4b627c,0x526581,0x4d607a,.61,.47},
 siege={0x465264,0x8d98a3,0x586575,0x5e687a,.99,.97,.62},
 future={0x495567,0x9da8ae,0x596677,0x646e80,.99,.95,.61},
 dawn={0x8ea5c5,0xf5d098,0xf3cca5,0xf0d7c5,.85,.76}
}

function Sky.install(rig,blend)
 local root=D.Node3D();D.Director.entry:addChild(root)
 local function layer(name,scale)
  local node=assert(D.Model3D("v6models/sky-"..name..".glb"))
  root:addChild(node);node.scale=D.Vec3(scale,scale,scale)
  return node,node:getMaterial(0)
 end
 local far=D.View.farPlaneDistance
 local _,horizon=layer("horizon",far*.95)
 local low,lowMaterial=layer("cloud-low",far)
 local high,highMaterial=layer("cloud-high",far)
 local look=rig.look
 function rig:look(p)
  look(self,p)
  root.position=self.node.position
 end
 root.position=rig.node.position

 local sky={name=nil}
 local elapsed=0
 function sky:frame(dt,visible)
  elapsed=elapsed+dt;root.visible=visible
  low.angleY=(elapsed*.13)%360
  high.angleY=(elapsed*.065+12)%360
 end
 function sky:apply(name,nextName,t)
  nextName=nextName or name;t=t or 0
  local clear=0xff000000|blend(palettes[name][1],palettes[nextName][1],t)
  D.Director.clearColor=D.Color(clear)
  if self.name==name and self.nextName==nextName and self.mix==t then return end
  self.name,self.nextName,self.mix=name,nextName,t
  local a,b=palettes[name],palettes[nextName]
  horizon.baseColor=D.Color(0xff000000|blend(a[2],b[2],t))
  local lowAlpha=math.floor(255*(a[5]+(b[5]-a[5])*t)+.5)
  local highAlpha=math.floor(255*(a[6]+(b[6]-a[6])*t)+.5)
  high.scaleY=far*((a[7] or 1)*(1-t)+(b[7] or 1)*t)
  lowMaterial.baseColor=D.Color((lowAlpha<<24)|blend(a[3],b[3],t))
  highMaterial.baseColor=D.Color((highAlpha<<24)|blend(a[4],b[4],t))
 end
 function sky:close()
  rig.look=look;root:removeFromParent()
 end
 return sky
end

return Sky
