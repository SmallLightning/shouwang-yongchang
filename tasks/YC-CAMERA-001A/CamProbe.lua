-- One camera, one translucent GLB and one native static body.
local D=require("Dora")
return function(dir)
 local root=D.Node3D();D.Director.entry:addChild(root)
 local world=D.PhysicsWorld3D();D.Director.entry:addChild(world)
 local cam=D.Camera3D("YC-CAMERA-API");D.Director:pushCamera(cam)
 local ok,msg=xpcall(function()
  local cube=assert(D.Model3D("PLACEHOLDER_unit.glb"));root:addChild(cube)
  local def=D.BodyDef3D();def.type=D.PhysicsWorld3D.Static
  assert(def:attach(D.FixtureDef3D:box(D.Vec3(.5,.5,.5))))
  local body=D.Body3D(def,world,D.Vec3(0,0,0),D.Vec3(0,0,0));root:addChild(body)
  local m=cube:getMaterial(0);m.alphaMode=2;m.baseColor=D.Color(0x82789b89)
  cam:lookAt(D.Vec3(1,1,3),D.Vec3(0,0,0),D.Vec3(0,1,0))
  D.sleep(.15);local hit
  assert(world:raycast(D.Vec3(0,0,2),D.Vec3(0,0,-2),function(which,p)
   assert(which==body);hit=p.z;return true
  end))
  assert(hit and math.abs(hit-.5)<.02 and m.alphaMode==2)
  D.App:saveScreenshot(dir.."/api-probe.tga");D.sleep(.2)
  D.Content:save(dir.."/probe.log",("Dora %s native hit z=%.5f expected .5, blended material alphaMode=%d"):format(D.App.version,hit,m.alphaMode))
 end,debug.traceback)
 D.Director:removeCamera(cam);root:removeFromParent();world:removeFromParent()
 if not ok then error(msg) end
end