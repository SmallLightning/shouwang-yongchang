local D=require("Dora")
local Host={};Host.__index=Host
function Host.new(log)
 local self=setmetatable({log=log,t=0,visited={},vx=0,vz=0},Host)
 self.old={D.View.fieldOfView,D.View.nearPlaneDistance,D.View.farPlaneDistance,D.Director.clearColor}
 D.View.fieldOfView=52;D.View.nearPlaneDistance=.045;D.View.farPlaneDistance=60;D.Director.clearColor=D.Color(0xffcdd5cb)
 self.s=require("CamStage").new();self.r=require("CamRig").new(self.s);self.ui=require("CamInput").new(self.r)
 self.dir=require("CamDirector").new(self.s,self.r,log)
 self.caption=require("CamCaption")(self);self.listener=D.Node();D.Director.entry:addChild(self.listener)
 self.listener:gslot("AppEvent",function(e)
  if e=="WindowFocusLost" then self.ui:focus(false) elseif e=="WindowFocused" or e=="WindowFocusGained" then self.ui:focus(true) end
 end)
 for _,a in pairs(self.s.actors) do self.s:tickActor(a,"idle",0) end
 self.r:tick(1,false,0,0,false);return self
end
function Host:action(k)
 if k=="exit" then self.done=true;return end
 if not self.ui.focused then return end
 if (k=="back" or k==self.ui.page) and self.ui.page~="hud" then self.ui:setPage("hud");return end
 if not self.ui:ownsWorld() then return end
 if self.dir.active then
  if k=="skip" then self.dir:finish("skip");self.ui:flush()
  elseif k=="interact" and self.dir.waiting then self.dir:advance();self.ui:flush() end
  return
 end
 if k=="observe" or k=="back" and self.r.mode=="observer" then self.r:observe();self.ui:flush()
 elseif k=="reset" then self.r.goal.yaw=self.s.hero.heading+math.pi;self.r.goal.pitch=.36;self.r.inactive=0
 elseif k=="movie" then self.dir:start()
 elseif k=="interact" and self.r.mode=="explore" then
  local a=self.s.hero
  if (a.x+7.5)^2+(a.z-3.43)^2<9 then self.dir:start(10,12)
  elseif (a.x-9)^2+(a.z+1.7)^2<9 then self.dir:start(14,19) end
 elseif k=="back" then self.ui:setPage("pause")
 elseif k=="map" or k=="inventory" or k=="codex" then self.ui:setPage(k) end
end
function Host:tick(dt,i)
 self.caption:update();dt=math.min(.1,dt);self.t=self.t+dt
 local dx,dy,w,r,f=self.ui:consume(i)
 if self.dir.active then
  if self.ui:ownsWorld() or self.ui.page=="dialogue" then self.dir:update(dt) end
  return
 end
 self.r:input(dx,dy,w)
 local ax,az=self.r:axis(r,f);local a=self.s.hero;local moving=false
 if self.r.mode=="explore" and self.ui:ownsWorld() then
  local k=1-math.exp(-dt*14);local speed=i.run and 3.8 or 2.45;self.vx=self.vx+(ax*speed-self.vx)*k;self.vz=self.vz+(az*speed-self.vz)*k
  local x,z=a.x,a.z;local nx=x+self.vx*dt;local nz=z+self.vz*dt
  if self.s:walkable(nx,z) then a.x=nx end;if self.s:walkable(a.x,nz) then a.z=nz end
  moving=(a.x-x)^2+(a.z-z)^2>(.015*dt)^2
  if moving then local desired=math.atan(a.x-x,a.z-z)
   a.heading=a.heading+((desired-a.heading+math.pi)%(2*math.pi)-math.pi)*k end
  local action=moving and (i.run and "run" or "walk") or "idle"
  if moving and not self.wasMoving then a.startAt=self.t end
  if not moving and self.wasMoving then a.stopAt=self.t end
  self.wasMoving=moving;self.s:tickActor(a,action,self.t)
  if moving and not self.visited.bridge and (a.x-5)^2+(a.z-5.55)^2<2 then
   self.visited.bridge=true;self.dir:start(13,13);return
  end
 else self.vx,self.vz=0,0 end
 self.r:tick(dt,moving,ax,az,not self.ui:ownsWorld())
end
function Host:close()
 if self.dir.active then self.dir:finish("unmount") end
 self.caption.node:removeFromParent();self.listener:removeFromParent();self.r:close();self.s:close()
 D.View.fieldOfView,D.View.nearPlaneDistance,D.View.farPlaneDistance,D.Director.clearColor=table.unpack(self.old)
end
return Host