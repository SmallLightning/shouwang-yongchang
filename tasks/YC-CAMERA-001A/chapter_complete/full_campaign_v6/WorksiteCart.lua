local D=require("Dora")
local A=require("APackActors")
local poses=require("WorksiteGripPoses")
local V=D.Vec3

local Cart={}
local wheelRadius=.280
-- X runs down the cart, Z across it. These fixtures cover the bed, wheels
-- and separate grips for both walking clearance and camera rays.
local fixtures={
 {x=.101,y=.351,z=0,w=.970,h=.251,d=.570},
 {x=.124,y=.550,z=0,w=.605,h=.289,d=.500},
 {x=.208,y=.280,z=-.333,w=.560,h=.560,d=.122},
 {x=.208,y=.280,z=.333,w=.560,h=.560,d=.122},
 {x=-.734,y=.457,z=-.212,w=1.025,h=.250,d=.113},
 {x=-.734,y=.457,z=.212,w=1.025,h=.250,d=.113},
}

local function distance(part,dx,dz)
 local u=math.abs(dx)-part.w*.5
 local v=math.abs(dz)-part.d*.5
 if u<=0 and v<=0 then return math.max(u,v) end
 return math.sqrt(math.max(0,u)^2+math.max(0,v)^2)
end

local function overlapsHeight(part,foot,height)
 return foot<part.y+part.h*.5 and foot+height>part.y-part.h*.5
end

local function cartAxes(self,x,z)
 return x*self.forwardX+z*self.forwardZ,z*self.forwardX-x*self.forwardZ
end

function Cart:blocks(x,z,foot,radius,height,fromX,fromZ)
 local body=self.body
 local dx,dz=cartAxes(self,x-body.x,z-body.z)
 if dx< -1.25-radius or dx>.59+radius or math.abs(dz)>.4+radius then return false end
 if fromX then fromX,fromZ=cartAxes(self,fromX-body.x,fromZ-body.z) end
 local y=foot-body.y
 for _,part in ipairs(fixtures) do
  if overlapsHeight(part,y,height) then
   local clearance=distance(part,dx-part.x,dz-part.z)
   if clearance<radius and (not fromX or clearance<=distance(part,fromX-part.x,fromZ-part.z)+.00001) then
    return true
   end
  end
 end
 return false
end

function Cart:clearsPlayer(nextX,map,air,nextZ)
 local x,z,y=self.body.x,self.body.z,self.body.y
 local px,pz=cartAxes(self,map.x-x,map.y-z)
 local shift=cartAxes(self,nextX-x,(nextZ or z)-z)
 local r,h=map.data.actor.radius,map.data.actor.height
 if math.abs(pz)>.4+r or px<math.min(0,shift)-1.25-r or px>math.max(0,shift)+.59+r then return true end
 for _,part in ipairs(fixtures) do
  if overlapsHeight(part,map.z+air-y,h) then
   local dx,dz=px-part.x,pz-part.z
   local nearest=math.max(math.min(0,shift),math.min(dx,math.max(0,shift)))
   if distance(part,dx-nearest,dz)<r then
    local before=distance(part,dx,dz)
    local after=distance(part,dx-shift,dz)
    -- An older save may already overlap. Allow the cart to back away from it.
    if before>=r or nearest~=0 or after<=before then return false end
   end
  end
 end
 return true
end

function Cart:enableCollision(native,scene)
 if self.collider then return end
 local x,y,z=self.body.x,self.body.y,self.body.z
 local parts={}
 local yaw=self.body.angleY-90
 local fx,fz=self.forwardX,self.forwardZ
 for _,part in ipairs(fixtures) do
  parts[#parts+1]={x=x+part.x*fx-part.z*fz,y=y+part.y,z=z+part.x*fz+part.z*fx,w=part.w,h=part.h,d=part.d,yaw=yaw}
 end
 self.collider=native:compound(x,y,z,yaw,parts,D.PhysicsWorld3D.Kinematic)
 if scene then scene.byBody[self.collider]=true end
end

function Cart:disableCollision(native,scene)
 local body=self.collider
 if not body then return end
 if scene then scene.byBody[body]=nil end
 body:removeFromParent()
 native.count=native.count-1
 self.collider=nil
end

function Cart.profile(sideGuide)
 return sideGuide and poses.guide or poses.front
end

function Cart.worker(parent,id,x,z)
 local actor=A.new(parent,id,"motion/worksite/"..id..".glb")
 actor.root.position=V(x,0,z)
 return actor
end

function Cart.poseWorker(actor,profile,dt)
 local x,z=actor.root.x,actor.root.z
 local shift=x-(actor.walkX or x)
 A.reset(actor,x,z)
 actor.root.angleY=profile.yaw
 local clip,speed=profile.clips[3],1
 if dt>0 and math.abs(shift)>.00015 then
  clip=profile.clips[shift>0 and 1 or 2]
  speed=A.strideRate(actor,math.abs(shift),dt)
 end
 A.play(actor,clip,speed)
end

function Cart.fit(body)
 local wheels={}
 for _,side in ipairs({-1,1}) do
  local wheel=assert(D.Model3D("stages/stonecart-wheel.glb"))
  wheel.position=V(side*.333,wheelRadius,.208)
  body:addChild(wheel)
  wheels[#wheels+1]=wheel
 end
 local yaw=math.rad(body.angleY)
 return setmetatable({body=body,wheels=wheels,roll=0,forwardX=math.sin(yaw),forwardZ=math.cos(yaw)},{__index=Cart})
end

function Cart:move(x,y,z,continuous)
 local body=self.body
 if continuous then
  local yaw=math.rad(body.angleY)
  local distance=(x-body.x)*math.sin(yaw)+(z-body.z)*math.cos(yaw)
  self.roll=(self.roll+math.deg(distance/wheelRadius))%360
  for _,wheel in ipairs(self.wheels) do wheel.angleX=self.roll end
 end
 local position=V(x,y,z)
 body.position=position
 if self.collider and (self.collider.x~=x or self.collider.y~=y or self.collider.z~=z) then
  self.collider.position=position
 end
end

return Cart
