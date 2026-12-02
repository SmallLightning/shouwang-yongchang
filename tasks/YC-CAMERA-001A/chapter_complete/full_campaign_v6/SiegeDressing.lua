local D=require("Dora")
local V=D.Vec3
local Dressing={}
local actorGround=.008
local shadeY=.013
local stoneWidths={.30,.33,.29}
local stoneDepths={.37,.36,.39}

local function model(parent,path)
 local node=assert(D.Model3D("motion/"..path..".glb"))
 parent:addChild(node)
 return node
end

function Dressing.contact(root,width,depth)
 local n=model(root,"siege-contact")
 n.visible=false
 n.scale=V(width,1,depth)
 n.angleY=-34
 return {node=n,mat=n:getMaterial(0)}
end

function Dressing.placeContact(shade,point,height)
 local t=math.max(0,math.min(1,1-height/.16))
 shade.node.visible=t>.01
 if t<=.01 then return end
 shade.node.position=V(point.x-.014,shadeY,point.z-.01)
 shade.mat.baseColor=D.Color((math.floor(t*t*217)<<24)|0xffffff)
end

function Dressing.install(stage)
 local root=D.Node3D()
 stage.root:addChild(root)
 local dressing={root=root,rests={},stones={},stoneShadows={},heroShadows={}}
 stage.siegeDressing=dressing
 local corner=model(root,"siege-lane-turn")
 corner.x=90
 dressing.corner=corner
 for i,old in ipairs(stage.fragments) do
  local variant=(i-1)%3+1
  local stone=model(root,"siege-rubble-"..variant)
  local rest=V(old.x,.013,old.z)
  stone.position=rest
  stone.angleY=old.angleY+((i%3)-1)*11
  old.visible=false
  stage.fragments[i]=stone
  dressing.rests[i]=rest
  dressing.stones[i]=stone
  dressing.stoneShadows[i]=Dressing.contact(root,stoneWidths[variant],stoneDepths[variant])
 end
 stage.fragmentRest=dressing.rests
 for i=1,2 do dressing.heroShadows[i]=Dressing.contact(root,.29,.35) end
 dressing.bodyShadow=Dressing.contact(root,.45,.58)
 local rim=D.PointLight3D()
 root:addChild(rim)
 rim.position=V(90.22,1.22,.94)
 rim.color=D.Color3(0xb9cee8)
 rim.range=1.24
 rim.intensity=.47
end

function Dressing.sample(stage,hero)
 local dressing=stage.siegeDressing
 for i,stone in ipairs(dressing.stones) do
  Dressing.placeContact(dressing.stoneShadows[i],stone.position,stone.y-dressing.rests[i].y)
 end
 if not hero then return end
 local fixed=hero.siegeGuardPose and hero.siegeGuardPose.visible
 local footTime=fixed and 2 or nil
 local bodyBlend=hero.clip=="Death" and math.max(0,math.min(1,(hero.node.elapsed*30-43)/5)) or 0
 for i,name in ipairs({"FootL","FootR"}) do
  local point=V(table.unpack(hero:worldAnchor(name,footTime,fixed and "Block" or nil)))
  Dressing.placeContact(dressing.heroShadows[i],point,math.max(0,point.y-.063))
 end
 local body=dressing.bodyShadow
 body.node.visible=false
 if bodyBlend>0 then
  local head=V(table.unpack(hero:worldAnchor("Head")))
  local jade=V(table.unpack(hero:worldAnchor("Jade")))
  local point=V((3*jade.x+head.x)/4,actorGround,(3*jade.z+head.z)/4)
  Dressing.placeContact(body,point,.16-.136*bodyBlend)
 end
end

return Dressing
