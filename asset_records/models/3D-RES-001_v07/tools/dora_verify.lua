-- Isolated native load/bounds/pose QA. Does not mount the game or edit bindings.
local D=require('Dora')
return function(dir)
 local log={};local function note(s) log[#log+1]=s;D.Content:save(dir..'/DORA_QA.log',table.concat(log,'\n')) end
 note('Actual Dora version: '..D.App.version)
 D.View.fieldOfView=48;D.View.nearPlaneDistance=.025;D.View.farPlaneDistance=100
 D.Director.clearColor=D.Color(0xffe9e5df)
 local root=D.Node3D();D.Director.entry:addChild(root)
 local cam=D.Camera3D('C-RES001-QA');D.Director:pushCamera(cam)
 local light=D.DirectionalLight3D();light.angles=D.Vec3(-55,-32,0);light.intensity=.78;root:addChild(light)
 local specs=require('tools.dora_specs');local loaded={}
 for _,s in ipairs(specs) do
  local n=assert(D.Model3D(s.file),'Decode failed: '..s.file)
  assert(n:hasNode(s.slot),'Node missing '..s.slot);assert(n.materialCount==1,'Material count')
  local lo,hi=n:getLocalBoundsMin(),n:getLocalBoundsMax()
  for k,axis in ipairs({'x','y','z'}) do
   assert(math.abs(lo[axis]-s.bounds[1][k])<.012 and math.abs(hi[axis]-s.bounds[2][k])<.012,'Frozen bounds '..s.slot..' '..axis)
  end
  n:cleanup();loaded[#loaded+1]=s.slot
 end
 note('PASS individual GLB decode/material/node/frozen bounds: '..#loaded..'/40')
 local nodes={};local byname={}
 for _,s in ipairs(specs) do if s.slot:sub(1,15)=='south-house-01_' then
  local n=assert(D.Model3D(s.file));n.position=D.Vec3(table.unpack(s.pivot));root:addChild(n);nodes[#nodes+1]=n;byname[s.slot]=n
 end end
 assert(#nodes==8,'Canonical parts')
 local function capture(name,eye,target)
  cam:lookAt(D.Vec3(table.unpack(eye)),D.Vec3(table.unpack(target)),D.Vec3(0,1,0));D.sleep(.35)
  assert(D.App:saveScreenshot(dir..'/'..name..'.tga')~='','Screenshot failed');D.sleep(.15)
 end
 capture('DORA_CLOSED',{10,8,12},{0,1.6,0})
 capture('DORA_BACK',{-10,6,-12},{0,1.6,0})
 for _,suffix in ipairs({'_door','_window'}) do
  local n=byname['south-house-01'..suffix];n.angleY=90;assert(math.abs(n.angleY-90)<.001)
 end
 byname['south-house-01_roof'].visible=false
 capture('DORA_OPEN',{9,8,11},{0,1.3,0})
 byname['south-house-01_roof'].visible=true
 capture('DORA_INTERIOR',{0,1.1,1.3},{0,2.8,-1.4})
 for _,s in ipairs(specs) do if s.slot=='south-house-01_door' or s.slot=='south-house-01_window' then
  local n=byname[s.slot];local lo,hi=n:getWorldBoundsMin(),n:getWorldBoundsMax()
  local wantLo={s.pivot[1]+s.bounds[1][3],s.pivot[2]+s.bounds[1][2],s.pivot[3]-s.bounds[2][1]}
  local wantHi={s.pivot[1]+s.bounds[2][3],s.pivot[2]+s.bounds[2][2],s.pivot[3]-s.bounds[1][1]}
  for k,axis in ipairs({'x','y','z'}) do assert(math.abs(lo[axis]-wantLo[k])<.012 and math.abs(hi[axis]-wantHi[k])<.012,'Open world bounds '..s.slot..' '..axis) end
 end end
 note('PASS +90 degree door/window world-space bounds and roof visibility')
 for _,n in ipairs(nodes) do n:removeFromParent() end
 for _,id in ipairs({'north-house-01','north-house-02','north-house-03','south-house-01','south-house-02','south-house-03'}) do
  local n=assert(D.Model3D('instances/'..id..'.glb'));root:addChild(n);capture('DORA_INSTANCE_'..id,{11,7,12},{0,1.5,0});n:removeFromParent()
 end
 note('PASS assembled instance decode/render: 6/6')
 note('Scope: isolated asset QA only; gameplay movement/collision/full chapter/frame rate not tested')
 D.Director:removeCamera(cam);root:removeFromParent()
 note('PASS')
end
