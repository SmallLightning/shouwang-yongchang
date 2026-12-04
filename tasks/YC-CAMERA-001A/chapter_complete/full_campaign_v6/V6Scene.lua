local D=require("Dora")
local Data=require("V6SceneData")
local V=D.Vec3
local Scene={skipDecor={}}
for _,id in ipairs(Data.skipDecor) do Scene.skipDecor[id]=true end

function Scene.install(c)
 local g=c.g
 local graph={}
 for _,zone in ipairs({"village","works","raised","fort","folk","modern"}) do
  graph[zone]=D.Node3D()
  g.root:addChild(graph[zone])
 end
 local placements={}
 for _,spec in ipairs(Data.extras) do
  local node=assert(D.Model3D(spec.path),spec.path)
  node.position=V(table.unpack(spec.pos));node.angleY=spec.yaw
  node.scale=V(spec.scale,spec.scale,spec.scale)
  graph[spec.zone]:addChild(node)
  placements[#placements+1]={spec=spec,node=node}
  if spec.id=="main-bridge" then c.stoneArch=node end
 end
 local collision=require("SceneCollision").new(g,placements)
 g.map.sceneCollision=collision
 local function update()
  local stage=c.worldStage
  graph.village.visible=true
  graph.works.visible=stage=="works"
  graph.raised.visible=stage=="raised"
  graph.fort.visible=stage=="fort" or stage=="modern"
  graph.modern.visible=stage=="modern"
  graph.folk.visible=g.story.film=="folk"
  collision:sync(stage,graph.folk.visible)
 end
 local tick=c.tick
 function c:tick(dt,input,draw)
  update()
  tick(self,dt,input,draw)
  update()
 end
 update()
 assert(c.stoneArch,"missing V6 main bridge")
 c.v6Scene={placements=placements,graph=graph,collision=collision}
end
return Scene
