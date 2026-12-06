local D = require("Dora")
local V = D.Vec3
local C = {}
local prefix = "catalog_battle/"
local failed = {}

local actors = {
 archer = {"SOL-001.draw", 1.00/2.1718},
 spear = {"SOL-002.equipped", 1.00/2.1681},
 shield = {"SOL-003.equipped", 1.02/2.2182},
 raider = {"ENM-001.equipped", 1.02/2.1594},
 raiderBow = {"ENM-002.equipped", 1.00/2.0969},
 commander = {"ENM-004.equipped", 1.22/2.2081},
}
C.allies = {"archer","spear","shield","spear"}

local scenery = {
 {"BAT-001.draw",1.32,1,.0,5.1,1.0},
 {"BAT-003.draw",.94,1,-3,6.1,.81},
 {"BAT-002.draw",1.34,2,.0,-5.1,.73},
 {"BAT-006.draw",1.72,2,-3.3,-6.9,1.18},
 {"BAT-004.draw",1.48,3,-3.2,5.4,.70},
 {"BAT-005.draw",1.55,3,.6,-5.2,.78},
}

local function file(id)
 return prefix .. id .. ".glb"
end

local function load(id)
 local path = file(id)
 if failed[path] or not D.Content:exist(path) then return end
 local ok, node = pcall(D.Model3D, path)
 if ok and node then return node end
 failed[path] = true
 print("Battle catalog failed to load: " .. path)
end

local function uniform(node, scale)
 node.scale = V(scale, scale, scale)
end

function C.actor(parent, key)
 local spec = actors[key]
 if not spec then return end
 local body = load(spec[1])
 if not body then return end
 local holder = D.Node3D()
 holder:addChild(body)
 uniform(body, spec[2])
 body.angleY = 180
 body.y = -body:getLocalBoundsMin().y * spec[2]
 parent:addChild(holder)
 return holder, body
end

function C.staticActor(parent,key)
 local node=load("lod/"..key)
 if node then parent:addChild(node) end
 return node
end

function C.pose(state, body, dt, x, z, timeRate)
 local dx, dz = x-(state.catalogX or x), z-(state.catalogZ or z)
 state.catalogX, state.catalogZ = x, z
 local speed = dt>0 and math.sqrt(dx*dx+dz*dz)/dt or 0
 local clip = speed>.035 and "Walk" or "Idle"
 if state.catalogClip~=clip then
  if body:play(clip,true)<=0 then body:stop() end
  state.catalogClip=clip
 end
 body.speed = dt<=0 and 0 or clip=="Walk" and math.min(2.4,speed/.84) or timeRate
 return dx,dz
end

function C.arrow(parent)
 local body = load("WPN-005.draw")
 if not body then return end
 local holder = D.Node3D()
 holder:addChild(body)
 parent:addChild(holder)
 body.angleX = 90
 uniform(body, .44)
 body.z = -.305
 return holder, body
end

function C.preload(paths)
 local seen={}
 local function add(id)
  local path=file(id)
  if not seen[path] and D.Content:exist(path) then
   paths[#paths+1]=path;seen[path]=true
  end
 end
 for key,spec in pairs(actors) do add(spec[1]);add("lod/"..key) end
 for _, spec in ipairs(scenery) do add(spec[1]) end
 add("WPN-005.draw")
end

local function clearRoute(x,z,margin,march)
 for from=1,4 do
  for to=from+1,4 do
   local points=march[from][to].points
   for i=2,#points do
    local a,b=points[i-1],points[i]
    local dx,dz=b[1]-a[1],b[2]-a[2]
    local length=dx*dx+dz*dz
    local t=length>0 and math.max(0,math.min(1,((x-a[1])*dx+(z-a[2])*dz)/length)) or 0
    if (x-a[1]-dx*t)^2+(z-a[2]-dz*t)^2 < margin^2 then return false end
   end
  end
 end
 return true
end

local function clearGround(map,x,z,y,r)
 for i=0,8 do
  local angle = i*math.pi/4
  local reach = i==8 and 0 or r
  local px,pz = x+math.cos(angle)*reach,z+math.sin(angle)*reach
  if math.abs(map:elevation(px,pz)-y)>.065 or not map:clear(px,pz,y) then return false end
 end
 return true
end

local function propSpot(field,march,bearings,spec)
 local _,_,zone,forward,side,radius=table.unpack(spec)
 local p,dir=field.pads[zone],bearings[zone]
 for _,shift in ipairs({0,-2.1,2.1,-4.2,4.2}) do
  for _,offset in ipairs({0,.85,1.7,2.55,-.75,-1.5,3.4}) do
   local along=forward+shift
   local lateral=side+(side>0 and offset or -offset)
   local x=p[1]+along*dir[1]+lateral*dir[2]
   local z=p[2]+along*dir[2]-lateral*dir[1]
   local y=field.map:elevation(x,z)
   local separated=true
   for _, prop in ipairs(field.catalogProps) do
    separated=separated and (x-prop.x)^2+(z-prop.z)^2>(radius+prop.radius+.55)^2
   end
   if separated and clearRoute(x,z,radius+2.4,march) and clearGround(field.map,x,z,y,radius) then
    return x,y,z
   end
  end
 end
end

function C.dress(field,stage,march,bearings)
 if not field.map or field.catalogStage==stage and field.catalogProps then return end
 field.catalogStage=stage
 for _,prop in ipairs(field.catalogProps or {}) do prop.node:removeFromParent() end
 field.catalogProps={}
 for _,spec in ipairs(scenery) do
  local id,scale,zone,_,_,radius=table.unpack(spec)
  local x,y,z=propSpot(field,march,bearings,spec)
  local node=x and load(id)
  if node then
   uniform(node,scale)
   node.position=V(x,y-node:getLocalBoundsMin().y*scale,z)
   local dir=bearings[zone]
   node.angleY=math.deg(math.atan(dir[1],dir[2]))
   field.root:addChild(node)
   field.catalogProps[#field.catalogProps+1]={id=id,node=node,x=x,y=y,z=z,zone=zone,radius=radius}
  end
 end
end

return C
