local D=require("Dora")
local fort=require("FutureFortSolids")
local G={}

function G.install(stage)
 local structure=assert(D.Model3D("motion/future-gate-set.glb"))
 stage.root:addChild(structure)
 structure.x=90
 local leaves={}
 for i,hinge in ipairs(fort.hinges) do
  local pivot=D.Node3D()
  pivot.position=D.Vec3(table.unpack(hinge))
  stage.root:addChild(pivot)
  local leaf=assert(D.Model3D("motion/future-gate-leaf.glb"))
  leaf.angleY=i==2 and 180 or 0
  pivot:addChild(leaf)
  leaves[i]={pivot=pivot,model=leaf}
 end
 stage.futureGate={leaves=leaves}
end

return G
