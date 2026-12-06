local D=require("Dora")
local events=require("ClipEvents")
local rig=require("motion.exploration.tracks")
local Layer={}
Layer.__index=Layer

local parts="motion/exploration/"
local stride={Walk=1.88,Run=2.72,water_walk=2.45}
local single={Start=.12,Stop=.28,Turn=.40}
local swingDuration=.38
local upper={
 Chest=.65,Neck=.5,Head=.35,
 UpperArmL=1,ForearmL=1,HandL=1,UpperArmR=1,ForearmR=1,HandR=1,
 FingersR=1,ThumbR=1
}
local jointId={}
for i,entry in ipairs(rig.joints) do jointId[entry[1]]=i end

local function clamp(x)
 return math.max(0,math.min(1,x))
end

local function ease(x)
 x=clamp(x)
 return x*x*(3-2*x)
end

local function blendQuaternion(out,o,a,i,b,j,w)
 local ax,ay,az,aw=a[i],a[i+1],a[i+2],a[i+3]
 local bx,by,bz,bw=b[j],b[j+1],b[j+2],b[j+3]
 local dot=ax*bx+ay*by+az*bz+aw*bw
 if dot<0 then bx,by,bz,bw,dot=-bx,-by,-bz,-bw,-dot end
 local s,t=1-w,w
 if dot<.9995 then
  local angle=math.acos(dot)
  local den=math.sin(angle)
  s,t=math.sin(s*angle)/den,math.sin(t*angle)/den
 end
 local x,y,z,h=ax*s+bx*t,ay*s+by*t,az*s+bz*t,aw*s+bw*t
 local inv=1/math.sqrt(x*x+y*y+z*z+h*h)
 out[o],out[o+1],out[o+2],out[o+3]=x*inv,y*inv,z*inv,h*inv
end

local function sampleTrack(row,time,out)
 local id,path,step,times,values=table.unpack(row)
 local lo,hi=1,#times
 while lo<hi do
  local mid=math.floor((lo+hi+1)/2)
  if times[mid]<=time then lo=mid else hi=mid-1 end
 end
 local next=math.min(lo+1,#times)
 local w=not step and next~=lo and clamp((time-times[lo])/(times[next]-times[lo])) or 0
 local n=path==2 and 4 or 3
 local a,b=(lo-1)*n+1,(next-1)*n+1
 local at=path==1 and 1 or path==2 and 4 or 8
 local dst=out[id]
 if path==2 and w>0 then blendQuaternion(dst,at,values,a,values,b,w)
 else
  for k=0,n-1 do dst[at+k]=values[a+k]+(values[b+k]-values[a+k])*w end
 end
end

local function copy(from,to)
 for i,src in ipairs(from) do
  local dest=to[i]
  for k=1,10 do dest[k]=src[k] end
 end
end

local function pose()
 local p={}
 for i,entry in ipairs(rig.joints) do p[i]={table.unpack(entry,4)} end
 return p
end

local bind=pose()
local function sample(name,time,out)
 copy(bind,out)
 for _,track in ipairs(rig.clips[name].tracks) do sampleTrack(track,time,out) end
end

local function blendJoint(out,a,b,w)
 for k=1,3 do out[k]=a[k]+(b[k]-a[k])*w end
 blendQuaternion(out,4,a,4,b,4,w)
 for k=8,10 do out[k]=a[k]+(b[k]-a[k])*w end
end

local function mix(out,a,b,w)
 for i,joint in ipairs(out) do blendJoint(joint,a[i],b[i],w) end
end

local function angles(x,y,z,w)
 -- The Lua Node3D binding in 1.10.2.7 exposes X-Y-Z Euler rotations in degrees.
 local sy=2*(x*z+y*w)
 if math.abs(sy)>.9999999 then
  return D.Vec3(math.deg(math.atan(2*(y*z+x*w),1-2*(x*x+z*z))),sy>0 and 90 or -90,0)
 end
 return D.Vec3(
  math.deg(math.atan(2*(x*w-y*z),1-2*(x*x+y*y))),
  math.deg(math.asin(sy)),
  math.deg(math.atan(2*(z*w-x*y),1-2*(y*y+z*z))))
end

local function point(p,i,x,y,z)
 while i~=0 do
  local t=p[i]
  x,y,z=x*t[8],y*t[9],z*t[10]
  local a,b,c,d=t[4],t[5],t[6],t[7]
  local u,v,w=2*(b*z-c*y),2*(c*x-a*z),2*(a*y-b*x)
  x,y,z=x+d*u+b*w-c*v+t[1],y+d*v+c*u-a*w+t[2],z+d*w+a*v-b*u+t[3]
  i=rig.joints[i][2]
 end
 return x,y,z
end

local function ankles(p)
 local lx,ly,lz=point(p,jointId.FootL,0,0,0)
 local rx,ry,rz=point(p,jointId.FootR,0,0,0)
 return {lx,ly,lz,rx,ry,rz}
end

local phases={}
do
 local scratch=pose()
 for _,name in ipairs({"Walk","Run","water_walk"}) do
  local list={}
  for i=0,23 do
   sample(name,rig.clips[name].duration*i/24,scratch)
   list[i+1]=ankles(scratch)
  end
  phases[name]=list
 end
end

local function matchingPhase(name,p)
 local foot=ankles(p)
 local left=foot[2]<=foot[5]
 local best,index=math.huge,0
 for k,target in ipairs(phases[name]) do
  local error=0
  for j=1,6 do
   local dominant=(j<=3)==left
   error=error+(foot[j]-target[j])^2*(dominant and 1 or .45)
  end
  if error<best then best,index=error,k-1 end
 end
 return rig.clips[name].duration*index/24
end

function Layer.new(hero)
 local self=setmetatable({
  hero=hero,active=false,root=D.Node3D(),joints={},posed={},
  pose=pose(),base=pose(),sampled=pose(),baseFrom=pose(),fullFrom=pose(),upperFrom=pose()
 },Layer)
 self.root.visible=false
 local ok,err=pcall(function()
  assert(D.Content:exist(parts.."atlas.png"),"exploration atlas")
  for i in ipairs(rig.joints) do
   self.joints[i]=D.Node3D()
   self.posed[i]={}
  end
  for i,entry in ipairs(rig.joints) do
   local name,parent,hasMesh=entry[1],entry[2],entry[3]
   local joint=self.joints[i]
   local host=parent==0 and self.root or self.joints[parent]
   host:addChild(joint)
   if hasMesh then
    local mesh=assert(D.Model3D(parts..name..".glb"),name)
    joint:addChild(mesh)
   end
  end
  local weapon=assert(D.Model3D("gu_jian_template.glb"),"weapon socket")
  self.joints[jointId.socket_weapon_r]:addChild(weapon)
  self.root.y=hero.node.y
  self.root.scale=hero.node.scale
  self.root.angleY=180
  self:render()
 end)
 if not ok then
  self.root:cleanup()
  return nil,err
 end
 hero.anchor:addChild(self.root)
 return self
end

function Layer:render()
 for i,joint in ipairs(self.joints) do
  local p,old=self.pose[i],self.posed[i]
  if p[1]~=old[1] or p[2]~=old[2] or p[3]~=old[3] then joint.position=D.Vec3(p[1],p[2],p[3]) end
  if p[4]~=old[4] or p[5]~=old[5] or p[6]~=old[6] or p[7]~=old[7] then joint.angles=angles(p[4],p[5],p[6],p[7]) end
  if p[8]~=old[8] or p[9]~=old[9] or p[10]~=old[10] then joint.scale=D.Vec3(p[8],p[9],p[10]) end
  for k=1,10 do old[k]=p[k] end
 end
end

function Layer:point(name)
 local node=self.joints[jointId[name]]
 return node and node:convertToWorldSpace(D.Vec3(0,0,0))
end

function Layer:hide()
 if not self.active then return false end
 self.root.visible=false
 self.active=false
 self.gait,self.full,self.recovery,self.swingSerial=nil,nil,nil,nil
 self.swingCarry=false
 self.suppressContacts=0
 return true
end

local function chooseGait(current,age,motion,wet,recovering)
 local speed=motion.speed
 if wet then return speed>=.10 and "water_walk" or "idle_sword" end
 local moving=current=="Walk" or current=="Run" or current=="Start"
 if not recovering and (motion.pivot or current=="Turn" and age<single.Turn and speed<.16) then return "Turn" end
 if speed>=(moving and .10 or .16) and (motion.intent or speed>.36) then
  if not recovering and (not current or current=="idle_sword" or current=="Start" and age<single.Start) then return "Start" end
  return (speed>=2.85 or current=="Run" and speed>=2.60) and "Run" or "Walk"
 end
 if moving or current=="water_walk" or current=="Stop" and age<single.Stop then return "Stop" end
 return "idle_sword"
end

function Layer:updateGait(dt,motion,wet,leavingAction)
 local prev=self.gait
 local name=chooseGait(prev,self.gaitAge,motion,wet,leavingAction)
 local length=rig.clips[name].duration
 local changing=prev~=name or leavingAction
 if changing then
  copy(self.base,self.baseFrom)
  self.gait,self.gaitAge,self.gaitFade=name,0,0
  if leavingAction and stride[name] then self.gaitTime=matchingPhase(name,self.pose)
  elseif stride[name] and stride[prev] then self.gaitTime=self.gaitTime/rig.clips[prev].duration*length
  else self.gaitTime=0 end
  if not prev or leavingAction then self.gaitFade=.08 end
 end
 local begin=self.gaitTime
 local change=stride[name] and motion.speed*dt*length/stride[name] or single[name] and dt*length/single[name] or dt
 self.gaitAge=self.gaitAge+dt
 self.gaitFade=math.min(.08,self.gaitFade+dt)
 local loop=stride[name] or name=="idle_sword"
 local finish=begin+change
 self.gaitTime=loop and finish%length or math.min(finish,length)
 sample(name,self.gaitTime,self.sampled)
 mix(self.base,self.baseFrom,self.sampled,ease(self.gaitFade/.08))
 if self.suppressContacts>0 or leavingAction then return end
 if name=="water_walk" then
  local c=self.hero.c
  local function tap(side)
   c.waterContact="WATER_TAP_"..side
   c:emit("WATER_STEP")
  end
  if changing then tap("L") end
  if begin<length/2 and finish>=length/2 then tap("R") end
  if finish>=length then tap("L") end
 elseif events[name] then
  if finish>=length and loop then
   self.hero:events(begin,length-1e-6,name)
   self.hero:events(-1e-6,self.gaitTime,name)
  else self.hero:events(changing and -1e-6 or begin,self.gaitTime,name) end
 end
end

local function jumpTime(age)
 if age<.10 then return age/.10*(8/30) end
 return math.min(1,(8+(age-.10)/.62*14)/30)
end

function Layer:update(dt)
 local c,g=self.hero.c,self.hero.c.g
 local full=c.airAge and "Jump" or (g.dashTime or 0)>0 and "dodge_jade" or nil
 local leavingAction=self.full~=nil and not full
 local timeLeft=g.exploreSwingTime or 0
 if not full and timeLeft>0 and g.exploreSwingSerial~=self.swingSerial then
  self.swingCarry=self.swingSerial~=nil
  if self.swingCarry then copy(self.pose,self.upperFrom) end
  self.swingSerial=g.exploreSwingSerial
 end
 local wet=g.map:waterAt(g.map.x,g.map.y) and g.map:bridgeHeight(g.map.x,g.map.y)<=0
 if not self.active then
  self.active=true
  self.root.visible=true
  self.gait=nil
  self.suppressContacts=0
  sample("idle_sword",0,self.base)
  copy(self.base,self.pose)
 end
 if full then
  if self.full~=full then
   copy(self.pose,self.fullFrom)
   self.fullFade=0
   self.fullTime=nil
  end
  self.recovery=nil
  local time=full=="Jump" and jumpTime(c.airAge) or clamp((.16-g.dashTime)/.16)*.56
  sample(full,time,self.sampled)
  local fadeDur=full=="dodge_jade" and .03 or .08
  mix(self.pose,self.fullFrom,self.sampled,ease(self.fullFade/fadeDur))
  self.fullFade=self.fullFade+dt
  if full=="Jump" and self.fullTime and self.fullTime<8/30 and time>=8/30 then
   self.hero:events(self.fullTime,8/30,"Jump")
  end
  self.fullTime=time
 else
  if leavingAction then
   copy(self.pose,self.fullFrom)
   self.recovery=0
   self.suppressContacts=.12
  end
  self:updateGait(dt,g.motion,wet,leavingAction)
  self.suppressContacts=math.max(0,self.suppressContacts-dt)
  copy(self.base,self.pose)
  if self.recovery then
   mix(self.pose,self.fullFrom,self.base,ease(self.recovery/.12))
   self.recovery=self.recovery+dt
   if self.recovery>=.12 then self.recovery=nil end
  end

  if timeLeft>0 then
   local elapsed=swingDuration-timeLeft
   local clip="slash_"..g.exploreSwingChain
   sample(clip,elapsed/swingDuration*rig.clips[clip].duration,self.sampled)
   -- Blending from the previous upper-body pose keeps links of the combo continuous.
   local fadeIn=ease(elapsed/.08)
   local fadeOut=ease(timeLeft/.08)
   for name,weight in pairs(upper) do
    local i=jointId[name]
    if self.swingCarry then blendJoint(self.pose[i],self.upperFrom[i],self.pose[i],fadeIn) end
    blendJoint(self.pose[i],self.pose[i],self.sampled[i],weight*fadeIn*fadeOut)
   end
   if fadeIn*fadeOut>.5 then
    local hilt=jointId.sheathed_hilt
    for k=8,10 do self.pose[hilt][k]=self.sampled[hilt][k] end
   end
  else
   self.swingSerial=nil
   self.swingCarry=false
  end
 end
 self.full=full
 self:render()
 return full or self.gait
end

return Layer
