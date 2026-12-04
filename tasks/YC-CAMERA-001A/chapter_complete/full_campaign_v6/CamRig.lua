local D=require("Dora")
local V=D.Vec3
local R={};R.__index=R
local function clamp(x,a,b)return math.max(a,math.min(b,x))end
local function wrap(x)return (x+math.pi)%(2*math.pi)-math.pi end
local function mix(a,b,k)return a+(b-a)*k end
local function copy(t)local r={};for k,v in pairs(t) do r[k]=v end;return r end
local lensRays={{0,0},{.10,0},{-.10,0},{0,.09},{0,-.09}}
local turnProbeTimes={.08,.16,.25,.34}

local function clearance(self,x,y,z,yaw,pitch,dist,rays,blockers)
 local sy,cy=math.sin(yaw),math.cos(yaw)
 local vx,vy,vz=sy*math.cos(pitch),math.sin(pitch),cy*math.cos(pitch)
 local limit=dist
 for _,q in ipairs(rays) do
  local ox,oy,oz=x+q[1]*cy,y+q[2],z-q[1]*sy
  local ex,ey,ez=ox+vx*dist,oy+vy*dist,oz+vz*dist
  self.stage.world:raycast(V(ox,oy,oz),V(ex,ey,ez),function(body,p)
   local hit=(p.x-ox)*vx+(p.y-oy)*vy+(p.z-oz)*vz
   limit=math.min(limit,math.max(.13,hit-.15))
   if blockers then blockers[body]=true;self.rayHits=self.rayHits+1 end
   return true
  end)
  local doors=self.stage.doors
  local hit=doors and doors:trace(ox,oy,oz,ex,ey,ez)
  if hit then
   limit=math.min(limit,math.max(.13,hit*dist-.15))
   if blockers then self.rayHits=self.rayHits+1 end
  end
 end
 return limit
end

local turnRays={{0,0},{.10,0},{-.10,0}}
local function easeForTurn(self,dt,x,y,z,yawBefore,dist,hard)
 if dt<=0 or not self.lastFocusX then return hard end
 local turn=wrap(self.yaw-yawBefore)/dt
 local moveX,moveZ=(x-self.lastFocusX)/dt,(z-self.lastFocusZ)/dt
 if math.abs(turn)<.18 and moveX^2+moveZ^2<.25 then return hard end
 local shown=self.safeDist or dist
 local speed=0
 for _,ahead in ipairs(turnProbeTimes) do
  local projected=clearance(self,x+clamp(moveX*ahead,-.58,.58),y,z+clamp(moveZ*ahead,-.58,.58),
   self.yaw+clamp(turn*ahead,-.67,.67),self.pitch,shown,turnRays)
  speed=math.max(speed,(shown-projected)/(.025+ahead*.66))
 end
 return speed>0 and math.min(hard,math.max(.13,shown-speed*dt)) or hard
end
function R.new(stage)
 local r=setmetatable({stage=stage,node=D.Camera3D("YC-CAMERA-001A"),mode="explore",
  yaw=.48,pitch=.36,dist=4.3,offset=.64,delay=1.45,inactive=0,auto=true,invert=false,sens=1,
  obsX=160,obsZ=0,rayHits=0},R)
 D.Director:pushCamera(r.node);r.goal={yaw=r.yaw,pitch=r.pitch,dist=r.dist}
 return r
end
function R:snapshot()
 return {yaw=self.yaw,pitch=self.pitch,dist=self.dist,offset=self.offset,goal=copy(self.goal)}
end
function R:restore(s)
 self.mode="explore";self.yaw,self.pitch,self.dist,self.offset=s.yaw,s.pitch,s.dist,s.offset
 self.goal=copy(s.goal);self.inactive=0;self.followX=nil;self.followZ=nil;self.safeDist=nil
 self.lastFocusX,self.lastFocusZ=nil,nil
 self.blendFrom=self.pose;self.blendTime=0
end
function R:observe()
 if self.mode=="observer" then self:restore(self.prior);return end
 self.prior=self:snapshot();self.mode="observer";self.goal={yaw=self.yaw,pitch=.52,dist=16}
 self.obsX,self.obsZ=160,0;self.safeDist=nil;self.blendFrom=nil
end
function R:input(dx,dy,wheel)
 if dx==0 and dy==0 and wheel==0 then return end
 local observer=self.mode=="observer"
 self.goal.yaw=wrap(self.goal.yaw-dx*.006*self.sens)
 self.goal.pitch=clamp(self.goal.pitch+dy*.004*self.sens*(self.invert and -1 or 1),observer and .26 or .09,observer and 1.38 or 1.15)
 self.goal.dist=clamp(self.goal.dist*math.exp(-wheel*.13),observer and 5 or 1.8,observer and 46 or 9.5)
 self.inactive=0
end
function R:axis(right,forward)
 local n=math.max(1,math.sqrt(right*right+forward*forward));local c,s=math.cos(self.yaw),math.sin(self.yaw)
 return (right*c-forward*s)/n,(-right*s-forward*c)/n
end
function R:look(p)
 self.pose=p;self.node:lookAt(V(p[1],p[2],p[3]),V(p[4],p[5],p[6]),V(0,1,0))
end
function R:tick(dt,moving,panX,panZ,paused)
 local a=self.stage.hero;local k=1-math.exp(-dt*10)
 local yawBefore=self.yaw
 if not paused then self.inactive=self.inactive+dt end
 self.yaw=wrap(self.yaw+wrap(self.goal.yaw-self.yaw)*k)
 self.pitch=mix(self.pitch,self.goal.pitch,k);self.dist=mix(self.dist,self.goal.dist,k)
 local x,y,z
 if self.mode=="observer" then
  self.obsX=clamp(self.obsX+panX*dt*self.dist*.65,139,181);self.obsZ=clamp(self.obsZ+panZ*dt*self.dist*.65,-16,16)
  x,y,z=self.obsX,.35,self.obsZ
 else
  local follow=1-math.exp(-dt*6.8)
  self.followX=mix(self.followX or a.x,a.x,follow);self.followZ=mix(self.followZ or a.z,a.z,follow)
  x,y,z=self.followX,a.root.position.y+self.offset,self.followZ
 end
 local vx,vy,vz=math.sin(self.yaw)*math.cos(self.pitch),math.sin(self.pitch),math.cos(self.yaw)*math.cos(self.pitch)
 local limit=self.dist;local blockers={}
 if self.mode=="explore" then
  -- Five parallel rays protect the lens near-plane and catch thin jambs.
  limit=clearance(self,x,y,z,self.yaw,self.pitch,self.dist,lensRays,blockers)
  if not paused and not self.blendFrom then limit=easeForTurn(self,dt,x,y,z,yawBefore,self.dist,limit) end
  self.lastFocusX,self.lastFocusZ=x,z
 else
  self.lastFocusX,self.lastFocusZ=nil,nil
 end
 for _,b in ipairs(self.stage.blocks) do if b.fade then
  b.hold=blockers[b.body] and .16 or math.max(0,b.hold-dt)
  local target=b.hold>0 and .30 or 1
  local alpha=mix(b.alpha,target,1-math.exp(-dt*9))
  if math.abs(alpha-target)<.003 then alpha=target end
  if math.abs(alpha-b.alpha)>.00001 then
   b.alpha=alpha;local m=b.node:getMaterial(0);m.alphaMode=alpha<1 and 2 or 0;m.baseColor=D.Color((math.floor(alpha*255)<<24)|b.rgb)
  end
 end end
 self.safeDist=math.min(limit,mix(self.safeDist or limit,limit,1-math.exp(-dt*5)))
 local d=self.safeDist
 local p={x+vx*d,math.max(.17,y+vy*d),z+vz*d,x,y,z}
 if self.mode=="observer" then p[1]=clamp(p[1],135,185);p[3]=clamp(p[3],-19,19);p[2]=clamp(p[2],3,45) end
 if self.blendFrom then
  self.blendTime=self.blendTime+dt;local f=math.min(1,self.blendTime/.42);local v=f*f*(3-2*f)
  -- Never fly through unrelated sets. A cross-set cut preserves the saved orbit.
  if math.abs(self.blendFrom[1]-p[1])<12 and limit>=self.dist-.01 then for i=1,6 do p[i]=mix(self.blendFrom[i],p[i],v) end end
  if f>=1 then self.blendFrom=nil end
 end
 self:look(p)
end
function R:close() D.Director:removeCamera(self.node) end
return R
