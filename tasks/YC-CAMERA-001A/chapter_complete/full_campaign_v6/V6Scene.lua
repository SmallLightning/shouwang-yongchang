local D=require("Dora")
local Data=require("V6SceneData")
local Layout=require("LayoutR02Data")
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
 local placements,detail={},{}
 local function place(spec)
  local node=assert(D.Model3D(spec.path),spec.path)
  if spec.fit then
   local low,high=node:getLocalBoundsMin(),node:getLocalBoundsMax()
   local w,h,d=table.unpack(spec.fit)
   local x,y,z=table.unpack(spec.pos)
   local scale=math.min(w/math.max(.001,high.x-low.x),h/math.max(.001,high.y-low.y),d/math.max(.001,high.z-low.z))
   local yaw=math.rad(spec.yaw)
   local cx,cz=(low.x+high.x)*.5,(low.z+high.z)*.5
   local offsetX,offsetZ=cx*math.cos(yaw)+cz*math.sin(yaw),-cx*math.sin(yaw)+cz*math.cos(yaw)
   local fitted={};for key,value in pairs(spec) do fitted[key]=value end
   fitted.scale=scale;fitted.pos={x-scale*offsetX,y-scale*low.y,z-scale*offsetZ}
   spec=fitted
  end
  node.position=V(table.unpack(spec.pos));node.angleY=spec.yaw
  node.scale=V(spec.scale,spec.scale,spec.scale)
  graph[spec.zone]:addChild(node)
  placements[#placements+1]={spec=spec,node=node}
  if spec.id=="main-bridge" then c.stoneArch=node end
  if spec.fit then
   local range=math.max(spec.fit[1],spec.fit[2],spec.fit[3])<1 and 11 or 20
   detail[#detail+1]={node=node,x=spec.pos[1],z=spec.pos[3],range=range}
  end
  if spec.boxes then node.visible=false end
 end
 for _,spec in ipairs(Data.extras) do place(spec) end
 for _,spec in ipairs(Layout.extras) do place(spec) end
 local batch=assert(D.Model3D("scene_new/layout_r02/map-batch.glb"))
 graph.village:addChild(batch)
 local collision=require("SceneCollision").new(g,placements)
 g.map.sceneCollision=collision
 local lastStage,lastFolk
 graph.village.visible=true
 local function update()
  local stage=c.worldStage
  local folk=g.story.film=="folk"
  if stage==lastStage and folk==lastFolk then return end
  lastStage,lastFolk=stage,folk
  graph.works.visible=stage=="works"
  graph.raised.visible=stage=="raised"
  graph.fort.visible=stage=="fort" or stage=="modern"
  graph.modern.visible=stage=="modern"
  graph.folk.visible=folk
  collision:sync(stage,folk)
 end
 local tick=c.tick
 local left=0
 function c:tick(dt,input,draw)
  update()
  tick(self,dt,input,draw)
  update()
  left=left-dt
  if draw and left<=0 then
   left=.10
   local eye=g.cam.node.position
   for _,entry in ipairs(detail) do
    local far=entry.node.visible and entry.range+2 or entry.range
    local distance=(eye.x-entry.x)^2+eye.y^2+(eye.z-entry.z)^2
    local visible=distance<far^2
    if visible~=entry.node.visible then entry.node.visible=visible end
   end
  end
 end
 update()
 assert(c.stoneArch,"missing V6 main bridge")
 c.v6Scene={placements=placements,graph=graph,collision=collision}
end
return Scene
