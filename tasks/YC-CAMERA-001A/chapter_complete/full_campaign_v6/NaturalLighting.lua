local D=require("Dora")
local V=D.Vec3
local Lighting={}
local dockWater=require("DockBerth").station
local DETAIL_NEAR,DETAIL_FAR=25,30

local function ease(value,target,dt)
 return target+(value-target)*math.exp(-dt*9)
end

local function waterLayer(layer,distance2,full,cutoff)
 local visible=distance2<cutoff^2
 if visible~=layer.visible then
  layer.visible=visible
  layer.node.visible=visible
 end
 if not visible then return end
 local t=distance2<=full^2 and 0 or (math.sqrt(distance2)-full)/(cutoff-full)
 layer.opacity=1-t*t*(3-2*t)
end

local function tintWater(layer,color,alpha)
 if not layer.visible or not color then return end
 local argb=(math.floor(alpha*layer.opacity+.5)<<24)|color
 if layer.tint~=argb then
  layer.material.baseColor=D.Color(argb)
  layer.tint=argb
 end
end

function Lighting.install(c,root)
 local g=c.g
 local daylight=g.daylight
 local view=D.Director.entry
 local originalSize=view.shadowMapSize
 daylight.shadowBias=.0012
 daylight.shadowNormalBias=.012
 daylight.shadowSoftness=1.65
 local fill=D.DirectionalLight3D()
 fill.angles=V(-38,138,0);fill.castShadow=false;fill.visible=false
 root:addChild(fill)

 local function loadWater(name)
  local node=assert(D.Model3D("v6models/"..name..".glb"))
  root:addChild(node);node.visible=false
  return {node=node,material=node:getMaterial(0),visible=false,opacity=1}
 end
 local glints=loadWater("dock-water-glints")
 local reflections=loadWater("dock-water-reflections")
 local riverside=require("RiversideDetail").install(root)
 local contacts={}
 local function contactPatch()
  local node=assert(D.Model3D("motion/siege-contact.glb"))
  node.visible=false;root:addChild(node)
  return node,node:getMaterial(0)
 end
 for i=1,2 do
  local node,material=contactPatch()
  contacts[i]={node=node,material=material}
 end
 -- Feathered contact under the dock canopy and the two trees framing it.
 local anchors={
  {52.45,62.33,5.50,4.10,195},
  {44.67,60.12,4.75,3.0,190},
  {52.63,58.79,4.10,2.85,193},
 }
 for i,anchor in ipairs(anchors) do
  local x,z,w,l,alpha=table.unpack(anchor)
  local node,material=contactPatch()
  node.position=V(x,g.map:elevation(x,z)+.007,z)
  node.scale=V(w,1,l);node.angleY=132
  material.baseColor=D.Color((alpha<<24)|0xffffff)
  anchors[i]=node
 end
 local function roughness(node,value)
  if node then node:getMaterial(0).roughness=value end
 end
 local nodes=c.dressing.nodes
 local waterMaterial=g.registry.items.river.node:getMaterial(0)
 if waterMaterial then
  waterMaterial.metallic=0
  waterMaterial.roughness=.34
 end
 roughness(g.registry.items.bank.node,.90)
 roughness(nodes["dock-landing-front-joinery"],.82)
 roughness(nodes["dock-landing-rear-joinery"],.82)

 local slots={}
 for i=1,2 do
  local point=D.PointLight3D()
  point.visible=false;point.intensity=0
  root:addChild(point)
  slots[i]={point=point,power=0}
 end
 local dock=require("registry_data").spawn
 local homeGlow,nightWeight,elapsed=0,0,0
 local active
 local waterColor,glintAlpha,reflectionAlpha
 local lighting={}
 local function contact(shade,actor,visible)
  shade.node.visible=actor and actor.visible and visible or false
  if not shade.node.visible then return end
  local x,z=actor.x,actor.z
  local floor=g.map:elevation(x,z)
  if g.map:waterAt(x,z) and floor<.012 then shade.node.visible=false;return end
  local alpha=math.max(0,1-(actor.y-floor-.06)*3.4)
  local power=math.floor(math.min(1,alpha)*(nightWeight>.80 and 109 or 171))
  shade.node.position=V(x-.10,floor+.009,z+.12)
  shade.node.scale=V(.88,1,.43);shade.node.angleY=128
  shade.material.baseColor=D.Color((power<<24)|0xffffff)
 end
 function lighting:frame(dt,future)
  elapsed=elapsed+dt
  local pose=c.reviewPose or c.h.r.pose
  local home=g.story.optional.atHome
  local close=pose and (pose[1]-pose[4])^2+(pose[2]-pose[5])^2+(pose[3]-pose[6])^2<22^2
  local atDock=pose and not home and (pose[4]-dock[1])^2+(pose[6]-dock[2])^2<25^2
  local near=g.root.visible and not future and not c.tactics.b and close and (atDock or home) or false
  local shoreShade=riverside(pose,pose and close and g.root.visible and not future and not home and not c.tactics.b)
  -- Free exploration uses the existing world and actor contact shadows.
  -- Keep the full shadow pass on authored shots and avoid reallocating a
  -- shadow map as the exploration camera crosses a detail-zone boundary.
  local shadow=(near or shoreShade) and nightWeight<.85 and c.h.dir.active or false
  local size=future and 2048 or shadow and 1024
  if size and active~=size then view.shadowMapSize=size;active=size end
  if daylight.castShadow~=shadow then daylight.castShadow=shadow end
  fill.visible=near
  contact(contacts[1],c.avatar and c.avatar.anchor,near)
  contact(contacts[2],c.dressing.actors.boatman.root,near and atDock)
  local dockVisible=near and atDock
  local waterDistance2=math.huge
  if dockVisible then
   local dx,dz=pose[1]-dockWater[1],pose[3]-dockWater[2]
   waterDistance2=dx*dx+pose[2]*pose[2]+dz*dz
  end
  waterLayer(reflections,waterDistance2,11,16)
  waterLayer(glints,waterDistance2,12,18)
  tintWater(glints,waterColor,glintAlpha)
  tintWater(reflections,waterColor,reflectionAlpha)
  -- Shore and canopy contact patches still use the original dock visibility.
  for _,node in ipairs(anchors) do node.visible=dockVisible end
  if glints.visible then
   glints.node.x=.048*math.sin(elapsed*.80)
   glints.node.z=.034*math.sin(elapsed*.59)
  end
  for _,slot in ipairs(slots) do
   local valid=home and not future and g.root.visible and not c.tactics.b
   local desired=valid and slot.target or nil
   local power=desired==slot.source and desired and homeGlow or 0
   slot.power=ease(slot.power,power,dt)
   if desired~=slot.source and slot.power<.018 then
    slot.source=desired
    if desired then
     local p=desired.n.position
     slot.point.position=V(p.x,p.y-.12,p.z+.43)
     slot.point.color=D.Color3(desired.kind=="casement" and 0xffcb8b or 0xffae62)
     slot.point.range=desired.kind=="casement" and 2.35 or 3.0
    end
   end
   slot.point.visible=slot.source~=nil and slot.power>.018
   slot.point.intensity=slot.power*(slot.source and slot.source.kind=="casement" and 4.15 or 6.35)
  end
 end
 function lighting:grade(color,fillColor,night,glow)
  fill.color=D.Color3(fillColor)
  fill.intensity=.125+night*.10
  homeGlow,nightWeight=glow,night
  waterColor=color
  glintAlpha,reflectionAlpha=math.floor(200-75*night),math.floor(177-53*night)
  tintWater(glints,waterColor,glintAlpha)
  tintWater(reflections,waterColor,reflectionAlpha)
 end
 function lighting:choose(lamps)
  local p=c.h.r.pose
  if not p then return end
  local used={}
  for _,slot in ipairs(slots) do
   local best,score
   for _,lamp in ipairs(lamps) do
    if lamp.tags=="home" and not used[lamp] then
     local d=(lamp.x-p[4])^2+(lamp.z-p[6])^2
     if lamp==slot.source then d=d*.76 end
     if d<8^2 and (not score or d<score) then best,score=lamp,d end
    end
   end
   slot.target=best
   if best then used[best]=true end
  end
 end
 function lighting:close()
  view.shadowMapSize=originalSize
 end
 return lighting
end
return Lighting
