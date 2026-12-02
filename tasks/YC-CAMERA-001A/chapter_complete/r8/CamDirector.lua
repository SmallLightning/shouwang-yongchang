local data=require("CamShots")
local cues=require("CamCues")
local D=require("Dora")
local T={};T.__index=T
local function restFragment(stage,i)
 return stage.fragmentRest and stage.fragmentRest[i] or D.Vec3(88+i*.47,.18,-.7+i%3*.4)
end
function T.new(stage,rig,log)
 return setmetatable({s=stage,r=rig,log=log,events={},finishes=0},T)
end
function T:start(index,last)
 if self.active or self.r.mode~="explore" then return false end
 self.saved=self.r:snapshot();local h=self.s.hero;self.foot={h.x,h.z,h.heading}
 self.active=true;self.last=last or 19;self.r.mode="cinematic";self.events={};self:enter(index or 1);return true
end
function T:enter(i)
 if i<=6 then
  if not self.memory then self.memory=require("SiegeMemory").new(self.s) end
  if i==1 then self.memory.clock=0;self.memory.reverseStart=nil end
 end
 if self.memory then self.memory.root.visible=i<=6 end
 self.i=i;self.elapsed=0;self.waiting=false;self.shot=(self.variants and self.variants[i]) or data.shots[i]
 local q=self.shot;self.log("shot "..q[1].." "..q[4])
 local h=self.s.hero
 if q[2]<=2 then h.x,h.z=89.8,.18
 elseif q[2]<=4 then h.x,h.z=-6,2.75
 elseif q[2]==5 then h.x,h.z=5,5.55
 elseif q[2]==6 then h.x,h.z=9,-2.35
 else h.x,h.z=13,.7 end
 h.heading=0
 if self.placement then self.placement(self,q) end
end
function T:finish(why)
 if not self.active then return end
 if self.memory then self.memory.root.visible=false end
 self.active=false;self.waiting=false;self.finishes=self.finishes+1
 local h=self.s.hero;h.x,h.z,h.heading=table.unpack(self.foot)
 self.s:tickActor(h,"idle",0);self.s.gate.angleY=0;self.s.rope.angleY=0
 h.jade:getMaterial(0).emissive=D.Color3(0)
 for _,n in ipairs(self.s.trainingProps) do n.visible=false end
 for _,a in pairs(self.s.actors) do self.s:tickActor(a,"idle",0) end
 for i,n in ipairs(self.s.fragments) do n.position=restFragment(self.s,i) end
 self.r:restore(self.saved);self.log("director exit "..why.." restored foot and orbit")
end
function T:advance()
 if self.i>=self.last then self:finish("end") else self:enter(self.i+1) end
end
function T:update(dt)
 local q=self.shot;self.elapsed=math.min(q[5],self.elapsed+dt)
 local u=self.elapsed/q[5];local f=u*u*(3-2*u);local m=(self.marks or data.marks)[q[3]]
 if q[3]=="jade" then
  self.s:tickActor(self.s.hero,"fall",self.elapsed,1)
  if self.visualHero then m=self.visualHero:worldAnchor("Jade") else local h=self.s.hero;m={h.x+.34,(h.floorY or 0)+.21,h.z+.1} end
 end
 local p={};for i=1,3 do
  p[i]=m[i]+q[6][i]+(q[7][i]-q[6][i])*f;p[i+3]=m[i]+q[8][i]
 end
 if q[1]=="09" and self.visualHero then
  local head=self.visualHero:worldAnchor("Head")
  p[5]=m[2]+.19+.58*math.max(0,math.min(1,head[2]-m[2]))
 end
 self.r:look(p)
 if self.memory and self.i<=6 then require("SiegeMemory").sample(self.memory,dt,self.i,u,self.siegeSound) end
 local act=q[9];local h=self.s.hero
 self.s:tickActor(h,act=="jade" and "fall" or act,self.elapsed,act=="jade" and 1 or f)
 self.s:tickActor(self.s.actors.boatman,(act=="rope" or act=="signal") and act or "listen",self.elapsed)
 self.s:tickActor(self.s.actors.de,act=="signal" and "signal" or "listen",self.elapsed)
 self.s:tickActor(self.s.actors.instructor,act=="drill" and "signal" or "idle",self.elapsed)
 for i,n in ipairs(self.s.trainingProps) do n.visible=act=="drill" and i==math.min(3,1+math.floor(u*3)) end
 local pendant=h.jade:getMaterial(0);pendant.emissive=D.Color3((act=="jade" or act=="rewind") and 0x3e9775 or 0)
 if act=="rope" then local rope=self.workRope or self.s.rope;rope.angleY=12*math.sin(self.elapsed*3) end
 if act=="breach" then self.s.gate.angleY=-72*f end
 if act=="rewind" then
  local released=not self.visualHero or self.visualHero.clip=="Rewind" and self.visualHero.node.elapsed>=41/30
  local r=self.i==5 and math.min(1,u/.8)^1.35 or released and f or 0;self.s.gate.angleY=-72*(1-r)
  for i,n in ipairs(self.s.fragments) do
   local rest=restFragment(self.s,i)
   n.position=D.Vec3(rest.x,rest.y+(1+i%3*.3)*r,rest.z-1.5*r)
  end
 end
 if u>=.35 and not self.events[q[1]] then
  self.events[q[1]]=true;local cue=cues[act]
  if not self.visualHero then self.log(("proxy event %s %s PLACEHOLDER_%s silent"):format(q[1],cue[1],cue[2])) end
 end
 if u>=1 then if act=="choice" then self.waiting=true else self:advance() end end
end
return T
