local D=require("Dora")
local function place(root,path,x,y,z)
 local node=assert(D.Model3D(path),path)
 root:addChild(node)
 node.position=D.Vec3(x,y,z)
 return node
end

-- The targets flank the practice shed approach and stand on the actual ground.
return function(c)
 local root=c.g.root
 local range=require("YardTargets")
 for _,point in ipairs(range.positions) do
  local x,z=table.unpack(point)
  local target=place(root,"scene_new/55-yard-target.glb",x,c.g.map:elevation(x,z),z)
  local s=range.scale
  target.scale=D.Vec3(s,s,s)
 end
 place(root,"scene_new/props_r04/worksite-marker-stakes.glb",35.44,.145,86.99)
 place(root,"scene_new/props_r04/landing-reed-clump.glb",44.68,-0.01,57.22)
end
