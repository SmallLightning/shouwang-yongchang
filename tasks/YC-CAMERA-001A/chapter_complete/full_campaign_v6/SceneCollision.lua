-- Local boxes use the same transform as the visible V6 placement. Dimensions
-- describe solid parts, so openings, bridge channels and walkable decks stay clear.
local D=require("Dora")
local Arch=require("StoneArch")
local Berth=require("DockBerth")
local WestBridge=require("WestBridge")
local Stair=require("FortStair")
local Supplies=require("FieldSupplyCollision")
local YardFixtures=require("WorksiteYardCollision")
local Collision={}
Collision.__index=Collision
local cellSize=4
local empty={}
local waterGateCameraBoxes={}
local cornerCameraBoxes={}
for _,corner in ipairs(require("FortCornerPlatforms")) do
 local x,z=table.unpack(corner)
 cornerCameraBoxes[#cornerCameraBoxes+1]={x=x,y=1.548,z=z,w=2.88,h=3.096,d=2.88,yaw=0}
 cornerCameraBoxes[#cornerCameraBoxes+1]={x=x,y=.11,z=z,w=3.00,h=.22,d=3.00,yaw=0}
 cornerCameraBoxes[#cornerCameraBoxes+1]={x=x,y=3.22,z=z,w=3.13,h=.25,d=3.13,yaw=0}
 for _,dx in ipairs({-1.35,0,1.35}) do
  for _,dz in ipairs({-1.35,0,1.35}) do
   if dx~=0 or dz~=0 then
    cornerCameraBoxes[#cornerCameraBoxes+1]={x=x+dx,y=3.524,z=z+dz,w=.448,h=.36,d=.448,yaw=0}
   end
  end
 end
end
for _,gate in ipairs(require("WaterGateJunctions")) do
 local theta=math.rad(gate.yaw)
 local c,s=math.cos(theta),math.sin(theta)
 for _,box in ipairs(gate.cameraBoxes) do
  local x,y,z,w,h,d=table.unpack(box)
  waterGateCameraBoxes[#waterGateCameraBoxes+1]={
   x=gate.x+x*c+z*s,y=y,z=gate.z-x*s+z*c,w=w,h=h,d=d,yaw=gate.yaw,
  }
 end
end
local stageCameraFixtures={{"waterGateBody",waterGateCameraBoxes},{"cornerBody",cornerCameraBoxes}}
local compoundProps={["wall-work-platform"]=true,["worksite-shelter"]=true,barricade=true,["survey-pole"]=true,["drill-post"]=true,["net-rack"]=true,["B-AWNING"]=true,["C-SHED"]=true,["E-BENCH"]=true,["F-FRAME"]=true,["C-SCREEN"]=true,["D-RACK"]=true,["B-SHELF"]=true}
local parts={
 ["mooring-set"]={{0,.246,0,.217,.492,.224},{0,.394,0,.072,.063,.344}},
 ["net-rack"]={
  {-.363,.0225,0,.094,.045,.18},{.363,.0225,0,.094,.045,.18},
  {-.363,.5025,0,.062,.935,.072},{.363,.5025,0,.062,.935,.072},
  {0,.901,0,.82,.092,.074},
  -- The sagging web stops movement while the native camera ray sees the frame.
  {-.218,.638,.048,.216,.426,.044,seeThrough=true},
  {0,.600,.054,.220,.504,.050,seeThrough=true},
  {.218,.638,.048,.216,.426,.044,seeThrough=true},
 },
 well={{-.50,.21,0,.22,.42,.87},{.50,.21,0,.22,.42,.87},{0,.21,-.50,.87,.42,.22},
  {0,.21,.50,.87,.42,.22},{-.48,.77,0,.10,.72,.09},{.48,.77,0,.10,.72,.09},
  {0,1.167,0,1.10,.135,.12}},
 anvil={{.038,.30,0,.628,.13,.22},{0,.05,0,.292,.10,.246},{0,.174,0,.19,.16,.183}},
 grindstone={{0,.353,0,.62,.40,.39},{-.192,.16,0,.106,.32,.52},{.192,.16,0,.106,.32,.52}},
 ["cart-frame"]=require("GranaryCartCollision"),
 ["folding-screen"]={{0,.65,.01,1.21,1.13,.09}},
 barricade=YardFixtures.barricade,
 ["survey-pole"]=YardFixtures.survey,
 ["stone-pile"]=Supplies.stonePile,
 ["worksite-scaffold"]=require("WorksiteScaffoldCollision"),
 ["worksite-shelter"]={{0,2.25,0,.087,.091,3.51}},
 ["modern-sign"]={{-.286,.053,0,.162,.106,.172},{.286,.053,0,.162,.106,.172},
  {-.286,.615,0,.105,1.02,.114},{.286,.615,0,.105,1.02,.114},
  {0,.862,0,.666,.590,.116},{0,1.19,0,.76,.12,.25}},
 ["heritage-stele"]={{0,.054,0,1.598,.108,.70},{0,.151,0,1.436,.102,.570},
  {0,.228,0,1.290,.076,.450},{0,.955,0,1.162,1.422,.369},
  {0,1.715,0,1.338,.170,.462}},
 ["heritage-exhibit"]={{-.54,.44,.004,.13,.88,.086},{.54,.44,.004,.13,.88,.086},
  {0,.65,.01,1.15,.24,.096},{0,1.107,.01,1.27,.326,.108}},
 ["bridge-bales"]=Supplies.bales,
 ["alert-standard"]={{0,.910,0,.060,1.820,.060}},
 ["village-notice"]={{-.682,.071,0,.216,.142,.262},{.682,.071,0,.216,.142,.262},
  {-.682,.819,0,.144,1.428,.158},{.682,.819,0,.144,1.428,.158},
  {0,1.129,-.010,1.31,.694,.147},{0,1.63,0,1.74,.19,.451}},
 ["drill-post"]=YardFixtures.drill,
 ["canopy-tree"]={{0,.77,0,.24,1.54,.24}},
 ["willow-tree"]={{0,.72,0,.24,1.44,.24}},
}
-- Match the fitted cloth and supports in build_workshop_assets.py.
-- Slightly overlap the roof sections so the camera cannot enter at a fold.
local shelter=parts["worksite-shelter"]
local cloth={{0,2.323},{.78,2.217},{1.53,2.151},{1.77,2.115}}
for _,side in ipairs({-1,1}) do
 local post=side*1.50
 shelter[#shelter+1]={post,2.07,0,.091,.092,3.38}
 shelter[#shelter+1]={0,2.036,post,3.141,.105,.130}
 for _,z in ipairs({-1.50,1.50}) do
  shelter[#shelter+1]={post,.066,z,.206,.132,.204}
  shelter[#shelter+1]={post,1.093,z,.119,1.964,.119}
  shelter[#shelter+1]={side*1.225,1.9165,z,.55,.06645,.070,0,-side*.285/.55}
  shelter[#shelter+1]={side*.75,2.1595,z,1.50,.05940,.073,0,-side*.175/1.50}
 end
 for i=2,#cloth do
  local inner,outer=cloth[i-1],cloth[i]
  local run=outer[1]-inner[1]
  shelter[#shelter+1]={side*(inner[1]+outer[1])*.5,(inner[2]+outer[2]-.025)*.5,0,
   run+.008,.025,3.596,0,side*(outer[2]-inner[2])/run}
 end
end

-- Lower edge, upper edge and outer radius, measured on the source GLBs.
-- Reused props take the fitted instance scale through the same profile.
local roundProfiles={
 basket={{.028,.130,.236},{.130,.280,.275},{.280,.350,.303},{.350,.371,.305}},
 ["water-jar"]={{0,.125,.355},{.125,.240,.383},{.240,.460,.401},{.460,.545,.362},{.545,.65175,.288}},
 sack={{0,.080,.218},{.080,.173,.240},{.173,.280,.242},{.280,.348,.219},{.348,.394,.161}},
}
local stripCount=12
local stripLong,stripWide=math.cos(math.pi/(2*stripCount)),math.sin(math.pi/(2*stripCount))

local function cell(n) return math.floor(n/cellSize) end

local function add(self,id,zone,x,y,z,w,h,d,yaw,grade)
 local angle=math.rad(yaw)
 local c,s=math.cos(angle),math.sin(angle)
 local a,b=w*.5,d*.5
 local item={id=id,zone=zone,x=x,y=y,z=z,w=w,h=h,d=d,yaw=yaw,c=c,s=s,a=a,b=b,
  low=y-h*.5,high=y+h*.5}
 if grade then
  local theta=math.atan(grade)
  local cosine=math.cos(theta)
  local rise=math.abs(grade)*a
  item.grade,item.tilt=grade,math.deg(theta)
  item.nativeWidth,item.nativeHeight=w/cosine,h*cosine
  item.low,item.high=item.low-rise,item.high+rise
 end
 local xExtent,zExtent=a*math.abs(c)+b*math.abs(s),a*math.abs(s)+b*math.abs(c)
 item.minX,item.maxX=x-xExtent,x+xExtent
 item.minZ,item.maxZ=z-zExtent,z+zExtent
 local cells=self.cells
 for ix=cell(x-xExtent),cell(x+xExtent) do
  local row=cells[ix] or {};cells[ix]=row
  for iz=cell(z-zExtent),cell(z+zExtent) do
   local bucket=row[iz] or {};row[iz]=bucket;bucket[#bucket+1]=item
  end
 end
 self.boxes[#self.boxes+1]=item
end

local function roundCompound(self,spec,profile)
 local x,y,z=table.unpack(spec.pos)
 local scale=spec.scale
 local fixture={spec=spec,boxes={},parts={}}
 for _,band in ipairs(profile) do
  local bottom,top,radius=band[1]*scale,band[2]*scale,band[3]*scale
  local centre,height=y+(bottom+top)*.5,top-bottom
  add(self,spec.id,spec.zone,x,centre,z,2*radius,height,2*radius,0)
  local shape=self.boxes[#self.boxes]
  shape.radius,shape.shared=radius,true
  fixture.boxes[#fixture.boxes+1]=shape
  -- Twelve inscribed chords share one native body. Their maximum gap
  -- from the circular movement boundary is under 0.9 percent of the radius.
  for i=0,stripCount-1 do
   fixture.parts[#fixture.parts+1]={x=x,y=centre,z=z,w=2*radius*stripLong,h=height,
    d=2*radius*stripWide,yaw=i*180/stripCount}
  end
 end
 return fixture
end

local function installMainBridgeSight(self,placement,rails)
 local spec=placement.spec
 local g=self.game
 local native=g.native
 D.FixtureDef3D:loadMeshAsync(spec.path,function(shape)
  if not shape or not native.world.parent then return end
  local def=D.BodyDef3D()
  def.type=D.PhysicsWorld3D.Static
  if not def:attach(shape) then return end
  -- Rays exactly on the arch's centre seam can miss both adjacent faces.
  -- This thin cross section stays inside the surveyed stone band.
  local top=2.8215
  local seam=D.FixtureDef3D:box(D.Vec3(2.33975,(top-Arch.soffitRise)*.5,.012))
  assert(def:attach(seam,D.Vec3(0,(top+Arch.soffitRise)*.5,0)))
  local node=placement.node
  local body=D.Body3D(def,native.world,node.position,node.angles)
  g.root:addChild(body)
  native.count=native.count+1
  self.bridgeSight=body
  self.byBody[body]=true
  -- Keep the walking rails in the planar index. The exact bridge mesh
  -- replaces their approximate native ray bodies once cooking finishes.
  for _,rail in ipairs(rails) do
   if rail.body then
    self.byBody[rail.body]=nil
    rail.body:removeFromParent()
    native.count=native.count-1
   end
   rail.shared,rail.body=true,body
  end
 end)
end

local function installForgeSight(self)
 local g=self.game
 local native=g.native
 local forge=g.registry.items["smith-main-forge"].node
 local file="scene_new/collision/smith-forge-upper.glb"
 D.FixtureDef3D:loadMeshAsync(file,function(shape)
  -- The campaign can be closed while the engine cooks the static mesh.
  if not native.world.parent then return end
  local def=D.BodyDef3D()
  def.type=D.PhysicsWorld3D.Static
  assert(shape and def:attach(shape),file)
  local body=D.Body3D(def,native.world,forge.position,D.Vec3(0,forge.angleY,0))
  g.root:addChild(body)
  native.count=native.count+1
  -- The original hearth box still owns movement. This hollow shell is for sight.
  self.byBody[body]=true
 end)
end

function Collision.activeInStage(zone,phase,folk)
 return zone=="village" or zone==phase or zone=="folk" and folk
  or zone=="foundation" and (phase=="works" or phase=="raised" or phase=="fort" or phase=="modern")
end

local function syncFlagSight(self,phase)
 local native,shape=self.game.native,self.alertFlagMesh
 for _,flag in ipairs(self.alertFlags) do
  local pole,spec=flag.pole,flag.spec
  if pole.body and (phase~="alert" or (shape and not flag.meshBody)) then
   self.byBody[pole.body]=nil
   pole.body:removeFromParent()
   native.count=native.count-1
   pole.body,flag.meshBody=nil,nil
  end
  if phase=="alert" and not pole.body then
   if shape then
    local def=D.BodyDef3D()
    def.type=D.PhysicsWorld3D.Static
    assert(def:attach(shape),spec.path)
    pole.body=D.Body3D(def,native.world,D.Vec3(table.unpack(spec.pos)),D.Vec3(0,spec.yaw,0))
    native.root:addChild(pole.body)
    native.count=native.count+1
    flag.meshBody=true
   else
    pole.body=native:box(pole.x,pole.y,pole.z,pole.w,pole.h,pole.d,pole.yaw)
   end
   self.byBody[pole.body]=true
  end
 end
end

local function syncLandGateSight(self,gate)
 local native=self.game.native
 local phase=self.phase
 if phase=="fort" or phase=="modern" then
  if gate.shape and not gate.body then
   local spec=gate.spec
   local def=D.BodyDef3D();def.type=D.PhysicsWorld3D.Static
   assert(def:attach(gate.shape),spec.id)
   local body=D.Body3D(def,native.world,D.Vec3(spec.x,0,spec.z),D.Vec3(0,spec.yaw,0))
   native.root:addChild(body)
   native.count=native.count+1
   gate.body=body
   self.byBody[body]=true
  end
 elseif gate.body then
  self.byBody[gate.body]=nil
  gate.body:removeFromParent()
  native.count=native.count-1
  gate.body=nil
 end
end

local function installLandGateSight(self)
 local native=self.game.native
 self.landGateSight={}
 for _,spec in ipairs(require("LandGateFrames")) do
  local gate={spec=spec}
  self.landGateSight[#self.landGateSight+1]=gate
  D.FixtureDef3D:loadMeshAsync("scene_new/land_gates/"..spec.id..".glb",function(shape)
   if not shape or not native.world.parent then return end
   gate.shape=shape
   syncLandGateSight(self,gate)
  end)
 end
end

function Collision.new(game,placements)
 local self=setmetatable({game=game,boxes={},cells={},byBody={},alertFlags={},propCompounds={}},Collision)
 local mainBridge
 for _,p in ipairs(placements) do
  local spec=p.spec
  if spec.id=="main-bridge" then mainBridge=p end
  local x,y,z=table.unpack(spec.pos)
  local s=spec.scale
  local angle=math.rad(spec.yaw)
  local cs,sn=math.cos(angle),math.sin(angle)
  local kind=spec.reuse or spec.id
  local profile=not spec.boxes and roundProfiles[kind]
  if profile then self.propCompounds[#self.propCompounds+1]=roundCompound(self,spec,profile) end
  local compound=compoundProps[kind] and {spec=spec,boxes={},parts={}}
  for _,b in ipairs(spec.boxes or parts[kind] or empty) do
   add(self,spec.id,spec.zone,x+s*(b[1]*cs+b[3]*sn),y+s*b[2],z+s*(-b[1]*sn+b[3]*cs),
    b[4]*s,b[5]*s,b[6]*s,spec.yaw+(b[7] or 0),b[8])
   local indexed=self.boxes[#self.boxes]
   indexed.boardingRail=b.boardingRail
   if compound then
    indexed.shared=true
    compound.boxes[#compound.boxes+1]=indexed
    if not b.seeThrough then compound.parts[#compound.parts+1]=indexed end
   end
   if spec.id=="alert-standard" then
    -- The planted pole owns movement. Reuse the flag mesh for rays so
    -- the cloth edge and finial match the visible silhouette.
    indexed.shared=true
    self.alertFlags[#self.alertFlags+1]={pole=indexed,spec=spec}
   end
  end
  if compound then self.propCompounds[#self.propCompounds+1]=compound end
 end
 if #self.alertFlags>0 then
  D.FixtureDef3D:loadMeshAsync(self.alertFlags[1].spec.path,function(shape)
   if not shape or not game.native.world.parent then return end
   self.alertFlagMesh=shape
   syncFlagSight(self,self.phase)
  end)
 end

 local targets=require("YardTargets")
 for _,point in ipairs(targets.positions) do
  local x,z=table.unpack(point)
  local y=game.map:elevation(x,z)
  local s=targets.scale
  for _,b in ipairs(targets.boxes) do
   add(self,"yard-target","village",x+s*b[1],y+s*b[2],z+s*b[3],b[4]*s,b[5]*s,b[6]*s,0)
  end
 end

 -- The tree art is batched by region. Index trunks separately from the
 -- foliage so both navigation and the native camera can use the same solids.
 for _,group in ipairs(require("TreeTrunkCollision")) do
  local id,boxes=group[1],group[2]
  for _,box in ipairs(boxes) do
   add(self,id,"village",box[1],box[2],box[3],box[4],box[5],box[6],0)
  end
 end

 -- Identical stone stacks remain in the construction and raised-stage meshes.
 for _,zone in ipairs({"works","raised"}) do
  add(self,"worksite-stone-stack",zone,27.83,.31,87.01,1.86,.62,.83,0)
  add(self,"worksite-stone-stack",zone,31.33,.31,89.11,1.86,.62,.83,0)
 end

 -- Parapets are 2.25 H from the centerline of the fitted arch. Follow the
 -- rising deck in short runs so the boxes do not fill the navigation arch.
 local alongYaw=math.deg(math.atan(-Arch.uz,Arch.ux))
 local run=2*Arch.half/24
 local railStart=#self.boxes+1
 for _,side in ipairs({-2.25,2.25}) do
  for i=0,23 do
   local a=-Arch.half+i*run
   local b=a+run
   local x,z=Arch.world((a+b)*.5,side)
   local low,high=.01,.403
   local ya,yb=Arch.deck(a),Arch.deck(b)
   local grade=(yb-ya)/(b-a)
   add(self,"main-bridge-rail","village",x,(ya+yb+low+high)*.5,z,run+.012,high-low,.19,alongYaw,grade)
  end
  -- These raised crowns belong to the nineteen stone posts, not the
  -- openings between them. Keep the camera ray clear in those openings.
  for index=-9,9 do
   local s=index*1.195524
   local x,z=Arch.world(s,side)
   add(self,"main-bridge-rail-crown","village",x,Arch.deck(s)+.475,z,.235,.181,.222,alongYaw)
  end
 end

 if mainBridge then
  local rails={}
  for i=railStart,#self.boxes do rails[#rails+1]=self.boxes[i] end
  installMainBridgeSight(self,mainBridge,rails)
 end

 -- One static native compound holds the timber assembly. Logical contact
 -- still indexes its narrow boards, rails and piles separately.
 local west=WestBridge
 local start=#self.boxes+1
 local truss=west.truss
 local left,right=west.trussNode(0),west.trussNode(truss.panels)
 local stations=west.breaks(0,west.length)
 for index=1,#stations-1 do
  local a,b=stations[index],stations[index+1]
  local ya,yb=west.tread(a),west.tread(b)
  local w=b-a+.008
  local mid,base,grade=(a+b)*.5,(ya+yb)*.5,(yb-ya)/(b-a)
  local x,z=west.point(mid,0)
  add(self,"west-bridge-deck","village",x,base-(west.soffitDepth+.012)*.5,z,
   w,west.soffitDepth-.012,3.196,west.yaw,grade)
  self.boxes[#self.boxes].walkableDeck=true
  for _,side in ipairs({-1,1}) do
   local rx,rz=west.point(mid,side*truss.side)
   if mid>left and mid<right then
    add(self,"west-bridge-truss-chord","village",rx,base+truss.top-truss.topDepth*.5,rz,
     w,truss.topDepth,truss.width,west.yaw,grade)
    add(self,"west-bridge-truss-chord","village",rx,base+truss.bottom-truss.bottomDepth*.5,rz,
     w,truss.bottomDepth,truss.width,west.yaw,grade)
   else
    for _,h in ipairs({.263,.51}) do
     add(self,"west-bridge-rail","village",rx,base+h-.032,rz,w,.064,.075,west.yaw,grade)
    end
   end
  end
 end
 for _,side in ipairs({-1,1}) do
  local offset=side*truss.side
  for index=0,truss.panels do
   local along=west.trussNode(index)
   local x,z=west.point(along,offset)
   local bearing=index==0 or index==truss.panels
   local low=bearing and -.208 or -.108
   local top=truss.top+.030
   add(self,"west-bridge-truss-post","village",x,west.tread(along)+(low+top)*.5,z,
    truss.post,top-low,truss.post,west.yaw)
   if index<truss.panels then
    local nextAlong=west.trussNode(index+1)
    local even=index%2==0
    local a=west.tread(along)+(even and truss.lowNode or truss.highNode)
    local b=west.tread(nextAlong)+(even and truss.highNode or truss.lowNode)
    local wx,wz=west.point((along+nextAlong)*.5,offset)
    add(self,"west-bridge-truss-web","village",wx,(a+b)*.5,wz,
     nextAlong-along,truss.web,truss.webWidth,west.yaw,(b-a)/(nextAlong-along))
   end
  end
 end
 for index=0,14 do
  local along=.13+(west.length-.26)*index/14
  if along<left-truss.transitionPostGap or along>right+truss.transitionPostGap then
   local h=west.tread(along)
   for _,side in ipairs({-1,1}) do
    local x,z=west.point(along,side*truss.side)
    add(self,"west-bridge-rail-post","village",x,h+.258,z,.134,.676,.135,west.yaw)
   end
  end
 end
 for _,s in ipairs(west.pierStations) do
  for _,along in ipairs({s,west.length-s}) do
   local h=west.tread(along)-west.soffitDepth
   local x,z=west.point(along,0)
   local breadth=s==left and truss.bearingWidth or 2.82
   add(self,"west-bridge-bearing","village",x,h-.034,z,.245,.172,breadth,west.yaw)
   for _,side in ipairs({-1.09,0,1.09}) do
    local px,pz=west.point(along,side)
    add(self,"west-bridge-pile","village",px,(h-1.14)*.5,pz,.193,h+1.14,.205,west.yaw)
   end
  end
 end
 for _,along in ipairs({-.64,west.length+.64}) do
  local x,z=west.point(along,0)
  add(self,"west-bridge-abutment","village",x,-.215,z,1.00,.319,2.62,west.yaw)
 end
 local compound={}
 for index=start,#self.boxes do compound[#compound+1]=self.boxes[index] end
 local wx,wz=west.point(west.length*.5,0)
 local body=game.native:compound(wx,0,wz,west.yaw,compound)
 self.byBody[body]=true
 for _,b in ipairs(compound) do b.body,b.shared=body,true end
 -- Foot placement already uses DockBerth.surface. Register the same hard
 -- surface once for Dora camera rays without adding a second walking blocker.
 local gangplank=game.native:compound(Berth.skiffLanding[1],0,Berth.skiffLanding[2],0,Berth.gangplankFixtures())
 self.byBody[gangplank]=true
 installForgeSight(self)
 installLandGateSight(self)
 return self
end

local function syncStairCamera(self,phase)
 local height=Stair.height(phase)
 if height==self.stairHeight then return end
 local native=self.game.native
 if self.stairBody then
  self.byBody[self.stairBody]=nil
  self.stairBody:removeFromParent()
  native.count=native.count-1
  self.stairBody=nil
 end
 self.stairHeight=height
 if height then
  local body=native:compound(Stair.x,0,Stair.foot,0,Stair.cameraBoxes(height))
  self.stairBody=body
  self.byBody[body]=true
 end
end

function Collision:sync(phase,folk)
 if self.phase==phase and self.folk==folk then return end
 self.phase,self.folk=phase,folk
 syncStairCamera(self,phase)
 syncFlagSight(self,phase)
 for _,gate in ipairs(self.landGateSight) do syncLandGateSight(self,gate) end
 local native=self.game.native
 for _,fixture in ipairs(self.propCompounds) do
  local spec=fixture.spec
  if Collision.activeInStage(spec.zone,phase,folk) then
   if not fixture.body then
    local x,y,z=table.unpack(spec.pos)
    local body=native:compound(x,y,z,spec.yaw,fixture.parts or fixture.boxes)
    self.byBody[body]=true
    fixture.body=body
    for _,b in ipairs(fixture.boxes) do b.body=body end
   end
  elseif fixture.body then
   local body=fixture.body
   self.byBody[body]=nil
   body:removeFromParent()
   native.count=native.count-1
   fixture.body=nil
   for _,b in ipairs(fixture.boxes) do b.body=nil end
  end
 end
 -- Walkability belongs to FortWallPhysics; these bodies are for scene rays.
 for _,fixture in ipairs(stageCameraFixtures) do
  local key,boxes=fixture[1],fixture[2]
  local body=self[key]
  if phase=="fort" or phase=="modern" then
   if not body then
    body=native:compound(85,0,56,0,boxes)
    self[key]=body
    self.byBody[body]=true
   end
  elseif body then
   self.byBody[body]=nil
   body:removeFromParent()
   native.count=native.count-1
   self[key]=nil
  end
 end
 for _,b in ipairs(self.boxes) do
  if not b.shared then
   if Collision.activeInStage(b.zone,phase,folk) then
    if not b.body then
     b.body=native:box(b.x,b.y,b.z,b.nativeWidth or b.w,b.nativeHeight or b.h,b.d,b.yaw,b.tilt)
     self.byBody[b.body]=true
    end
   elseif b.body then
    self.byBody[b.body]=nil
    b.body:removeFromParent();native.count=native.count-1;b.body=nil
   end
  end
 end
end

-- Map headroom already checks the indexed scene boxes. Keep the original
-- wall/roof ray independent so a newly blocked old save can recover.
function Collision:baseHeadroom(x,y,z,height)
 local top,bottom=y+height+.005,y+.02
 local clear=true
 self.game.native.world:raycast(D.Vec3(x,top,z),D.Vec3(x,bottom,z),function(body)
  if not self.byBody[body] then clear=false end
  return true
 end)
 return clear and not self.game.doorwork:hit(x,top,z,x,bottom,z)
end

local function distance(b,x,z)
 local dx,dz=x-b.x,z-b.z
 if b.radius then return math.sqrt(dx*dx+dz*dz)-b.radius end
 local u,v=dx*b.c-dz*b.s,dx*b.s+dz*b.c
 local du,dv=math.abs(u)-b.a,math.abs(v)-b.b
 if du<=0 and dv<=0 then return math.max(du,dv) end
 return math.sqrt(math.max(0,du)^2+math.max(0,dv)^2)
end

function Collision:blocker(x,z,foot,radius,height,phase,fromX,fromZ)
 local activePhase=phase or self.phase
 local folk=not phase and self.folk
 for ix=cell(x-radius),cell(x+radius) do
  local row=self.cells[ix]
  if row then for iz=cell(z-radius),cell(z+radius) do
   for _,b in ipairs(row[iz] or empty) do
    if Collision.activeInStage(b.zone,activePhase,folk) and foot<b.high-.005 and foot+height>b.low+.005 then
     local dx,dz=x-b.x,z-b.z
     local along=dx*b.c-dz*b.s
     -- The low outer rail can enter the shoulder radius beside the boarding
     -- opening. Use the planted foot span only while the board or bow supports it.
     local solidRadius=b.boardingRail and Berth.boardingRadius(x,z,foot,radius) or radius
     local touches
     if b.radius then
      touches=dx*dx+dz*dz<(b.radius+solidRadius)^2
     else
      local du=math.max(0,math.abs(along)-b.a)
      local dv=math.max(0,math.abs(dx*b.s+dz*b.c)-b.b)
      touches=du*du+dv*dv<solidRadius*solidRadius
     end
     if touches then
      local y=b.grade and b.y+b.grade*math.max(-b.a,math.min(b.a,along)) or nil
      -- An uphill board can enter the actor's radius before their centre
      -- reaches that board. The walk surface already owns foot placement.
      local onDeck=b.walkableDeck and foot>=WestBridge.tread(WestBridge.localPoint(x,z))-.040
      if not onDeck and (not y or foot<y+b.h*.5-.005 and foot+height>y-b.h*.5+.005)
       and (not fromX or distance(b,x,z)<=distance(b,fromX,fromZ)+.00001) then return b end
     end
    end
   end
  end end
 end
end

function Collision:constrain(ax,az,bx,bz,foot,radius,height,phase)
 local dx,dz=bx-ax,bz-az
 if dx==0 and dz==0 then return bx,bz end
 local n=math.max(1,math.ceil(math.sqrt(dx*dx+dz*dz)/.055))
 if n>1 then
  -- The existing steps are needed only when their swept footprint meets a
  -- box at this height. Keep the exact contact and escape tests below.
  local x0,x1=math.min(ax,bx)-radius,math.max(ax,bx)+radius
  local z0,z1=math.min(az,bz)-radius,math.max(az,bz)+radius
  local possible=false
  local activePhase=phase or self.phase
  local folk=not phase and self.folk
  for ix=cell(x0),cell(x1) do
   local row=self.cells[ix]
   if row then for iz=cell(z0),cell(z1) do
    for _,b in ipairs(row[iz] or empty) do
     if b.minX<=x1 and b.maxX>=x0 and b.minZ<=z1 and b.maxZ>=z0
      and foot<b.high-.005 and foot+height>b.low+.005 and Collision.activeInStage(b.zone,activePhase,folk) then
      possible=true;break
     end
    end
    if possible then break end
   end end
   if possible then break end
  end
  if not possible then return bx,bz end
 end
 local x,z=ax,az
 for i=1,n do
  local px,pz=ax+i*dx/n,az+i*dz/n
  if self:blocker(px,pz,foot,radius,height,phase,x,z) then return x,z end
  x,z=px,pz
 end
 return x,z
end

function Collision:restorePoint(map,x,z,phase)
 local foot=map:elevation(x,z)
 local r,h=map.data.actor.radius,map.data.actor.height
 local original=self:blocker(x,z,foot,r,h,phase)
 if not map:clear(x,z,foot,true) or not original then return end
 for i=1,14 do
  for j=0,23 do
   local a=j*math.pi/12
   local dx,dz=i*.05*math.cos(a),i*.05*math.sin(a)
   local px,pz=x+dx,z+dz
   if math.abs(map:elevation(px,pz)-foot)<.10 and not self:blocker(px,pz,foot,r,h,phase) then
    local clear=true
    for k=1,i do
     local qx,qz=x+dx*(k/i),z+dz*(k/i)
     local prevX,prevZ=x+dx*((k-1)/i),z+dz*((k-1)/i)
     if not map:clear(qx,qz,foot,true) or math.abs(map:elevation(qx,qz)-foot)>=.10
      or self:blocker(qx,qz,foot,r,h,phase,prevX,prevZ) then clear=false;break end
    end
    if clear then return px,pz end
   end
  end
 end
 -- Older versions let saved players stand under the closed skiff canopy.
 -- The ramp landing is the nearest defined walkable deck on that vessel.
 if original.id=="moored-skiff" then
  local px,pz=table.unpack(Berth.skiffLanding)
  local y=map:elevation(px,pz)
  if map:clear(px,pz,y,true) and not self:blocker(px,pz,y,r,h,phase) then return px,pz end
 end
end

return Collision
