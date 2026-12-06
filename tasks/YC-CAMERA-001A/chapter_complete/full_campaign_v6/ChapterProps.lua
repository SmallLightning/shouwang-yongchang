local D=require("Dora")
local Catalog=require("CatalogSceneModels")
local function place(root,path,x,y,z,id,scale)
 local node=assert(D.Model3D(path),path)
 local spec
 node,spec=Catalog.fit(node,{id=id,path=path,pos={x,y,z},yaw=0,scale=scale or 1})
 root:addChild(node)
 node.position=D.Vec3(table.unpack(spec.pos))
 node.scale=D.Vec3(spec.scale,spec.scale,spec.scale)
 node.angleY=spec.yaw
 return node,spec.path
end

-- The targets flank the practice shed approach and stand on the actual ground.
return function(c)
 local root=c.g.root
 local range=require("YardTargets")
 c.catalogTargets={}
 for _,point in ipairs(range.positions) do
  local x,z=table.unpack(point)
  local node,path=place(root,"scene_new/55-yard-target.glb",x,c.g.map:elevation(x,z),z,"yard-target",range.scale)
  c.catalogTargets[#c.catalogTargets+1]={node=node,path=path}
 end
 place(root,"scene_new/props_r04/worksite-marker-stakes.glb",35.44,.145,86.99)
 place(root,"scene_new/props_r04/landing-reed-clump.glb",44.68,-0.01,57.22)
end
