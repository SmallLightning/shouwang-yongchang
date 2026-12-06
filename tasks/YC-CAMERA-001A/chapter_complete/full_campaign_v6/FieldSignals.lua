local D=require("Dora")
local S={}
local V=D.Vec3
local rowing=require("FerryRowPose")
local bodyScale=16/33.52
local function mesh(parent,name)
 local n=assert(D.Model3D("v3models/"..name..".glb"));parent:addChild(n);return n
end
local function rower(parent,role)
 local model=assert(D.Model3D("motion/ferry/"..role..".glb"))
 parent:addChild(model)
 model.position=V(table.unpack(rowing.origin))
 model.angleY=180
 model.scale=V(bodyScale,bodyScale,bodyScale)
 assert(model:play(model:getAnimationName(0),true)>0)
 return model
end

function S.crew(parent,hostile)
 local role=hostile and "raider" or "pilot"
 local body=rower(parent,role)
 local oar=mesh(parent,"water/ferry-oar")
 oar.position=V(table.unpack(rowing.lock))
 local crew={body=body,active=body,oar=oar,seat=mesh(parent,"water/ferry-row-seat"),
  parent=parent,role=role}
 S.row(crew,1)
 return crew
end

local handoffTolerance=.024
local maxCatchup=6

local function playback(body,rate)
 if body.speed~=rate then body.speed=rate end
 if body.paused then body:resume() end
end

function S.pause(crew)
 crew.active:pause()
 if crew.synchronizing then
  crew.synchronizing:pause()
  crew.synchronizing=nil
 end
end

local function selectRower(crew,rate,remote)
 if remote and not crew.far then
  crew.far=rower(crew.parent,crew.role.."-overview")
  crew.far.visible=false
  crew.far:pause()
 end
 local target=remote and crew.far or crew.body
 local active=crew.active
 if target==active then
  if crew.synchronizing then
   crew.synchronizing:pause()
   crew.synchronizing=nil
  end
  return active
 end
 -- Model3D exposes elapsed time as read-only. Advance the hidden rig until
 -- its native clip agrees with the visible one before transferring the oar.
 local gap=(active.elapsed-target.elapsed)%rowing.seconds
 if math.min(gap,rowing.seconds-gap)>handoffTolerance then
  crew.synchronizing=target
  if rowing.seconds-gap<.16 then
   target:pause()
  else
   local horizon=math.max(.055,D.App.deltaTime*1.45)
   playback(target,rate+math.min(maxCatchup,gap/horizon))
  end
  return active
 end
 active:pause()
 active.visible=false
 target.visible=true
 crew.active=target
 crew.synchronizing=nil
 return target
end

function S.row(crew,rate,remote)
 local body=selectRower(crew,rate,remote)
 playback(body,rate)
 local angles=rowing.angles
 local phase=(body.elapsed%rowing.seconds)/rowing.seconds*(#angles-1)
 local i=math.floor(phase)
 local a,b,w=angles[i+1],angles[i+2],phase-i
 crew.oar.angleY=a[1]+(b[1]-a[1])*w
 crew.oar.angleZ=a[2]+(b[2]-a[2])*w
end

function S.turn(t,start,duration)
 local f=math.max(0,math.min(1,(t-start)/duration))
 return 180*f*f*(3-2*f)
end
function S.update(field,b,part,line,group)
 field.captureRings=field.captureRings or {}
 for z,progress in ipairs(b.capture or {}) do
  local ring=field.captureRings[z]
  if progress>0 and not ring then
   ring=group(field.root);field.captureRings[z]=ring
   local p=field.pads[z];ring.position=D.Vec3(p[1],field.map:elevation(p[1],p[2])+.19,p[2])
   ring:addChild(assert(D.Model3D("quality_models/rigid-capture.glb")))
  end
  if ring then
   ring.visible=progress>0
   if ring.visible then local r=1+.09*math.sin(D.App.totalTime*5);ring.scale=D.Vec3(r,1,r) end
  end
 end
 local route=b.heroRoute
 if route~=field.heroTrail then
  field.heroTrail=route;field.routeParts={};field.trailCursor=1
  if route then
   local x,z=route.x,route.z
   for _,p in ipairs(route.points) do
    local dx,dz=p[1]-x,p[2]-z;local length=math.sqrt(dx*dx+dz*dz)
    for j=0,math.ceil(length/2.3)-1 do
     local t=j*2.3/length;local f=math.min(1,t+1.35/length)
     field.routeParts[#field.routeParts+1]={x+t*dx,z+t*dz,x+f*dx,z+f*dz}
    end
    x,z=p[1],p[2]
   end
  end
  for _,node in ipairs(field.trailPool or {}) do node.visible=false end
 end
 if field.routeParts then
  field.trailPool=field.trailPool or {}
  for j=field.trailCursor,math.min(#field.routeParts,field.trailCursor+2) do
   local p=field.routeParts[j];local dx,dz=p[3]-p[1],p[4]-p[2];local node=field.trailPool[j]
   if not node then node=part(field.root,0,0,0,1,1,1,0x76c1ad);field.trailPool[j]=node end
   node.position=D.Vec3((p[1]+p[3])*.5,.22+field.map:elevation(p[1],p[2]),(p[2]+p[4])*.5)
   node.scale=D.Vec3(.16,.07,math.sqrt(dx*dx+dz*dz));node.angleY=math.deg(math.atan(dx,dz));node.visible=true
   field.trailCursor=j+1
  end
 end
 field.props=field.props or {}
 for _,n in pairs(field.props) do n.visible=false end
 for z,slot in pairs(b.devices or {}) do for kind,prop in pairs(slot) do
  local key=kind..z;local n=field.props[key];if not n then n=mesh(field.root,kind);field.props[key]=n end
  n.position=D.Vec3(prop.mountX or prop.x,(prop.mountY or 0)+.08,prop.mountZ or prop.z);n.visible=not prop.used
 end end
 require("SupportVisuals").update(field,b)
 if b.boss and b.boss.hp>0 then
  if not field.standard then field.standard=mesh(field.root,"boss-standard") end
  local e=b.boss;field.standard.visible=true;field.standard.position=D.Vec3(e.x,(e.floorY or 0)+.9,e.z);field.standard.angleY=math.deg(e.yaw)
 elseif field.standard then field.standard.visible=false end
end
return S
