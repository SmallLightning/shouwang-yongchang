local D=require("Dora")
local Dialogue=require("DialogueActors")
local mat=require("R2Mat")
local clips=require("ClipEvents")
local tracks=require("AnchorTrails")
local coatTrack=require("SiegeHitTrack")
local SiegeMemory=require("SiegeMemory")
local Hero={};Hero.__index=Hero
local actorModel="motion/GuSuchuan-ACT-R2.glb"
function Hero.new(c)
 local n=D.Model3D(actorModel)
 if not n then c.log("ACT-R2 failed to load; rigid proxy retained");return end
 local names={};for i=0,n.animationCount-1 do names[n:getAnimationName(i)]=true end
 for name in pairs(clips) do if not names[name] then c.log("model missing "..name.."; retaining proxy");return end end
 local anchor=D.Node3D();c.actorRoot:addChild(anchor);anchor:addChild(n)
 n.scale=D.Vec3(.413054415,.413054415,.413054415);n.y=.039501042;n.angleY=180
 local sockets={};for _,name in ipairs({"Head","Jade","FootL","FootR","HandL","HandR"}) do
  local socket=D.Node3D();if n:attachToNode(name,socket) then sockets[name]=socket end
 end
 local blade,guardBlade
 if sockets.HandR then
  blade=assert(D.Model3D("v2models/MIL-HERO-WEAPON-01.glb"));sockets.HandR:addChild(blade);blade.visible=false
  guardBlade=D.Model3D("gu_jian_template.glb")
  if guardBlade then anchor:addChild(guardBlade);guardBlade.visible=false end
 end
 c.h.s.hero.root.visible=false;c.log("ACT-R2 registered "..n.animationCount.." native clips; foot scale .413054415")
 local swordRig=D.Content:exist("GuSuchuan-rig-v2.glb") and D.Model3D("GuSuchuan-rig-v2.glb")
 if swordRig then
  anchor:addChild(swordRig);swordRig.scale=n.scale;swordRig.y=n.y;swordRig.angleY=180;swordRig.visible=false
  local weapon=D.Model3D("gu_jian_template.glb")
  if not weapon or not swordRig:attachToNode("socket_weapon_r",weapon) then swordRig:removeFromParent();swordRig=nil end
 end
 local hero=setmetatable({swordRig=swordRig,blade=blade,guardBlade=guardBlade,node=n,anchor=anchor,sockets=sockets,c=c,elapsed=0,age=0},Hero)
 if swordRig then
  local ok,layer=pcall(require,"HeroExploration")
  local err
  if ok then hero.exploration,err=layer.new(hero) else err=layer end
  if not hero.exploration then c.log("Exploration animation layers unavailable: "..tostring(err)) end
 end
 return hero
end
function Hero:worldAnchor(name,time,clip)
 local layer=self.exploration
 if layer and layer.active and not time and not clip then
  local p=layer:point(name)
  if p then return {p.x,p.y,p.z} end
 end
 clip=clip or self.clip or "Idle"
 local arr=tracks[clip][name]
 local t0=time or self.node.elapsed;local spec=clips[clip];if spec.loop=="loop" then t0=t0%spec.seconds end
 local t=math.min(math.max(0,t0*30),#arr/3-1)
 local i=math.floor(t)*3+1;local j=math.min(i+3,#arr-2);local f=t-math.floor(t)
 local function axis(k) return (arr[i+k]+(arr[j+k]-arr[i+k])*f)*.413054415 end
 local x,y,z=-axis(0),axis(1),-axis(2)
 local a=self.c.h.s.hero
 local b=self.c.tactics.b
 if b then local h=b.hero;a={x=h.x,z=h.z,heading=h.yaw,floorY=self.c.g.map:elevation(h.x,h.z)} end
 local cs,sn=math.cos(a.heading),math.sin(a.heading)
 return {a.x+x*cs+z*sn,(a.floorY or 0)+mat.lift(self.c,a.x,a.z)+.039501042+y+(self.c.air or 0),a.z-x*sn+z*cs}
end
function Hero:prologueStrikeMark()
 local x,y,z,dx,dy,dz=table.unpack(coatTrack)
 local h=self.c.h.s.hero
 local cs,sn=math.cos(h.heading),math.sin(h.heading)
 local point=D.Vec3(h.x+x*cs+z*sn,(h.floorY or 0)+mat.lift(self.c,h.x,h.z)+y,h.z-x*sn+z*cs)
 return point,D.Vec3(dx*cs+dz*sn,dy,dz*cs-dx*sn)
end
function Hero:set(name)
 if self.clip==name then return end
 local spec=assert(clips[name],name)
 self.clip=name;self.elapsed=-.00001;self.age=0
 assert(self.node:play(name,spec.loop=="loop")>0,name)
 self:events(-.00001,0)
end
function Hero:events(first,last,clip)
 clip=clip or self.clip
 for _,m in ipairs(clips[clip].events) do
  if m[1]/30>first and m[1]/30<=last then self.c:actorEvent(m[2],clip,m[1]) end
 end
end
function Hero:prepareCutPose(clip,speed)
 local pose=D.Model3D(actorModel)
 if not pose then
  self.c.log(clip.." pose unavailable; using primary actor")
  return false
 end
 pose.visible=false
 pose.scale=self.node.scale;pose.y=self.node.y;pose.angleY=self.node.angleY
 self.anchor:addChild(pose)
 -- A small advance lets us confirm that Dora has sampled the clip.
 pose.speed=speed
 if pose:play(clip,false)<=0 then
  pose:removeFromParent()
  self.c.log(clip.." pose clip unavailable; using primary actor")
  return false
 end
 return pose
end
function Hero:wakeSettled()
 return self.clip=="Wake" and not self.node.playing
end
local function wakeEase(frame,first,full,release,last)
 local t=math.max(0,math.min(1,(frame-first)/(full-first),(last-frame)/(last-release)))
 return t*t*(3-2*t)
end
local function wakeSpeed(elapsed)
 -- Ease through the leg tuck and the transfer from palm to knee, keeping the authored contact poses.
 local frame=elapsed*30
 return 1-.47*wakeEase(frame,55,61,69,74)-.34*wakeEase(frame,88,93,100,105)
end
-- One loop's displacement, measured from the planted halves of the scaled foot tracks.
local stride={Walk=1.88,Run=2.72}
local gaitDuration={Start=.12,Stop=.28,Turn=.40}
local function explorationClip(self,motion)
 local previous=self.clip
 local moving=previous=="Walk" or previous=="Run" or previous=="Start"
 local speed=motion.speed
 if motion.pivot or previous=="Turn" and self.age<gaitDuration.Turn and speed<.16 then return "Turn" end
 if speed>=(moving and .10 or .16) and (motion.intent or speed>.36) then
  if (previous=="Idle" or previous==nil) or previous=="Start" and self.age<gaitDuration.Start then return "Start" end
  if speed>=2.85 or previous=="Run" and speed>=2.60 then return "Run" end
  return "Walk"
 end
 if moving or previous=="Stop" and self.age<gaitDuration.Stop then return "Stop" end
 return "Idle"
end

local acts={fall="Death",breach="Block",wake="Wake",jade="Death",rewind="Rewind",signal="TurnToYard",drill="WangThink",choice="TalkReply",listen="TalkListen",touch="DoorTouch",reveal="Look"}
function Hero:update(dt)
 local c=self.c;local g,h=c.g,c.h;local a=h.s.hero;local s=g.story
 self.anchor.position=D.Vec3(a.x,(a.floorY or 0)+mat.lift(c,a.x,a.z),a.z);self.anchor.angleY=math.deg(a.heading)
 self.anchor.visible=s.page~="声明" and not c.tactics.b
 self.anchor.angleX,self.anchor.angleZ=0,0

 if self.blade then self.blade.visible=c.tactics.b~=nil end
 local shot=h.dir.active and h.dir.shot[1]
 local siegeShot=shot and tonumber(shot)
 siegeShot=siegeShot and siegeShot<=3 and siegeShot or nil
 local siegePose,siegeSpeed,siegeHit
 local namingAfterWake=s.page=="命名" and self:wakeSettled()
 local moving=math.sqrt(g.vx*g.vx+g.vz*g.vz);local wanted="Idle"
 local groundGait=s.page=="探索" and not c.tactics.b and not h.dir.active and not c.airAge
  and (g.dashTime or 0)<=0 and not g.uiState.roadText
 local layer=self.exploration
 if layer and s.page=="探索" and not c.tactics.b and not h.dir.active and not s.film and not g.uiState.roadText and
  (not self.held or not groundGait or g.motion.speed>=.16 or self.age>=clips[self.held].seconds) then
  self.held=nil
  self.node.visible=false
  self.swordRig.visible=false
  if self.guardBlade then self.guardBlade.visible=false end
  if c.airAge then self.anchor.y=g:foot().y+mat.lift(c,a.x,a.z) end
  local visible=layer:update(dt)
  self.clip=visible=="dodge_jade" and "Dodge" or visible=="idle_sword" and "Idle" or visible=="water_walk" and "Idle" or visible
  self.swordPose=visible~="Jump" and visible or nil
  return
 end
 if layer and layer:hide() then
  self.clip,self.swordPose,self.swordSerial=nil,nil,nil
 end
 local waterGait=groundGait and self.swordRig and g.map:waterAt(a.x,a.z) and g.map:bridgeHeight(a.x,a.z)<=0
 if c.tactics.b then
  local b=c.tactics.b;local fighter=b.hero
  self.anchor.visible=true;self.anchor.position=D.Vec3(fighter.x,g.map:elevation(fighter.x,fighter.z)+.03,fighter.z)
  self.anchor.angleY=math.deg(fighter.yaw)+(fighter.art and fighter.art.name=="whirl" and 360*math.min(1,fighter.art.age/.44) or 0)
  wanted=fighter.hp<=0 and "Down" or (fighter.pushUntil or -1)>b.clock and "Dodge" or fighter.action
 elseif h.dir.active then
  local q=h.dir.shot;wanted=acts[q[9]] or "Idle"
  if siegeShot then
   wanted,siegeHit,siegeSpeed,siegePose=SiegeMemory.action(siegeShot,h.dir.elapsed)
   if siegeShot==3 then
    local x,z,pitch,roll=SiegeMemory.recoil(h.dir.elapsed)
    self.anchor.x,self.anchor.z=self.anchor.x+x,self.anchor.z+z
    self.anchor.angleX,self.anchor.angleZ=pitch,roll
   end
   if siegeHit and siegeHit~=self.siegeHit then self.clip=nil end
  elseif shot=="04" or shot=="05" or shot=="06" then wanted="Death" end
  self.siegeHit=siegeHit
  if shot=="06" then
   if self.comaPose==nil then self.comaPose=self:prepareCutPose("ComaBreath",.01) end
   local pose=self.comaPose
   if pose and not pose.paused and pose.elapsed>0 then pose:pause() end
  end
  if q[1]=="07" or q[1]=="08" then wanted="ComaBreath";self.waking=false end
  if (shot=="08" or shot=="09") and not self.waking then
   if self.wakePose==nil then self.wakePose=self:prepareCutPose("Wake",.01) end
   local pose=self.wakePose
   if pose and not pose.paused and pose.elapsed>0 then pose:pause() end
  end
  if shot=="09" then
   -- Keep the native pose seam while the close-up overlaps the approach.
   local move=c.dockMove
   local ready=not move or move.edit and move.edit.phase~="depart" or not move.edit and move.remaining<=1
   if self.clip=="ComaBreath" and (not self.wakePose or self.wakePose.paused) and h.dir.elapsed>.6 and ready and
    (self.node.elapsed+.01<self.elapsed or math.floor(self.node.elapsed/clips.ComaBreath.seconds)>math.floor(self.elapsed/clips.ComaBreath.seconds)) then self.waking=true end
   wanted=self.waking and "Wake" or "ComaBreath"
  end
  if q[1]=="11" then wanted="TalkListen" end
  if q[1]=="22" then wanted=({[3]="Pickup",[4]="TalkReply",[8]="Inspect",[9]="Inspect",[10]="Look"})[s.step] or "TalkListen" end
 elseif namingAfterWake then wanted="Wake"
 elseif (groundGait and g.motion.speed or moving)<.16 and self.held and self.age<clips[self.held].seconds then wanted=self.held
 elseif s.page=="交谈" or g.uiState.roadText then
  local speaker=Dialogue.resolve(c.g);wanted=speaker and speaker.hero and "TalkReply" or "TalkListen"
 elseif groundGait then
  wanted=waterGait and "Idle" or explorationClip(self,g.motion)
 elseif moving>.16 then
  if self.clip=="Idle" or self.clip=="Stop" or self.clip=="Start" and self.age<.4 then wanted="Start" elseif moving>2.85 then wanted="Run" else wanted="Walk" end
 elseif self.clip=="Walk" or self.clip=="Run" or self.clip=="Start" or self.clip=="Stop" and self.age<.5 then wanted="Stop" end
 if self.held and wanted~=self.held then self.held=nil end
 if c.airAge then
  wanted="Jump"
  self.anchor.y=c.tactics.b and ((c.tactics.b.hero.footY or 0)+.03) or (g:foot().y+mat.lift(c,a.x,a.z))
 end
 if wanted=="Attack01" and c.tactics.b then local seq=c.tactics.b.hero.swingSerial;if seq~=self.lastSwing then self.clip=nil;self.lastSwing=seq end end
 if not c.airAge and (g.dashTime or 0)>0 then wanted="Dodge" end
 self:set(wanted);self.age=self.age+dt
 self.node.speed=wanted=="Wake" and wakeSpeed(self.node.elapsed) or wanted=="Jump" and ((c.airAge<.10 or c.airAge>=.72) and (8/30)/.10 or (14/30)/.62) or c.tactics.b and (wanted=="Attack01" and (c.tactics.b.hero.chain==4 and 1.65 or 3.0) or 1) or wanted=="Walk" and math.max(.15,moving*clips.Walk.seconds/(2*.94)) or wanted=="Run" and math.max(.15,moving*clips.Run.seconds/(2*1.36)) or 1
 if siegeSpeed then self.node.speed=siegeSpeed end
 if wanted=="ComaBreath" and shot=="09" and c.dockMove and c.dockMove.edit and c.dockMove.edit.phase=="wake" then
  self.node.speed=1.2
 end
 if groundGait then
  if stride[wanted] then self.node.speed=math.max(.04,g.motion.speed*self.node.duration/stride[wanted])
  elseif gaitDuration[wanted] then self.node.speed=self.node.duration/gaitDuration[wanted] end
 end
 local t=self.node.elapsed;local prev=self.elapsed
 if groundGait and stride[wanted] then
  local length=self.node.duration
  local first=math.max(0,prev)
  local crossed=t+1e-5<first or math.floor(t/length)>math.floor(first/length)
  if crossed then
   self:events(first%length,length)
   self:events(-.00001,t%length)
  else self:events(first%length,t%length) end
 else
  if t+1e-4<prev and clips[wanted].loop=="loop" then self:events(prev,clips[wanted].seconds);prev=-.00001 end
  self:events(math.max(prev,0),t)
  if t+1e-4<self.elapsed and clips[wanted].loop=="loop" then self:events(-.00001,0) end
 end
 self.elapsed=t
 if shot=="05" then
  -- The battlefield rewinds while the hero holds the last Death pose.
  self:events(self.rewindCueTime or -.00001,h.dir.elapsed,"Rewind")
  self.rewindCueTime=h.dir.elapsed
 else self.rewindCueTime=nil end
 local wakePose=self.wakePose
 local showWakePose=shot=="09" and wanted=="Wake" and t==0 and wakePose and wakePose.paused
 if showWakePose then
  -- play() resets the primary skeleton before Dora samples the first Wake pose.
  wakePose.visible=true
 elseif self.wakePose~=nil and (wanted=="Wake" or shot~="08" and shot~="09") then
  if wakePose then wakePose:removeFromParent() end
  self.wakePose=nil
 end
 local comaPose=self.comaPose
 local showComaPose=shot=="07" and wanted=="ComaBreath" and t==0 and comaPose and comaPose.paused
 if showComaPose then
  comaPose.visible=true
 elseif comaPose~=nil and shot~="06" then
  if comaPose then comaPose:removeFromParent() end
  self.comaPose=nil
 end
 if self.guardBlade then
  local guarding=wanted=="Block" and c.tactics.b~=nil
  local prologueBlade=siegeShot and (not siegePose or not self.swordRig) and wanted~="Death"
  self.guardBlade.visible=guarding or not not prologueBlade
  if self.guardBlade.visible then
   -- Native Block poses supply the hand position. The straight blade crosses the chest.
   local grip=self:worldAnchor("HandR")
   local position=D.Vec3(table.unpack(grip))
   if prologueBlade then
    position.x=position.x+self.anchor.x-a.x
    position.z=position.z+self.anchor.z-a.z
   end
   local p=self.anchor:convertToNodeSpace(position)
   self.guardBlade.position=D.Vec3(p.x,p.y-.024,p.z+.055)
   self.guardBlade.scale=D.Vec3(.42,.42,.42)
   self.guardBlade.angles=D.Vec3(2,p.x<0 and -91 or 91,p.x<0 and -11 or 11)
   self.blade.visible=false
  end
 end
 if self.swordRig then
  local b=c.tactics.b;local hero=b and b.hero
  local x,z=hero and hero.x or g.map.x,hero and hero.z or g.map.y
  local water=g.map:waterAt(x,z) and g.map:bridgeHeight(x,z)<=0 and not c.airAge and not h.dir.active
  local pose=water and not namingAfterWake and "water_walk" or nil
  local expSwing=not hero and (g.exploreSwingTime or 0)>0
  if siegeShot then
   pose=siegePose
  elseif hero and wanted~="Down" and wanted~="Jump" then
   if wanted=="Attack01" then pose=({"slash_1","slash_2","slash_3","heavy_break"})[hero.chain or 1]
   elseif wanted=="Block" then pose=nil
   elseif wanted=="Dodge" then pose="dodge_jade"
   elseif not water then pose=(wanted=="Run" or wanted=="Walk") and "run_sword" or "idle_sword" end
  elseif not hero and not h.dir.active and not namingAfterWake and wanted~="Down" and wanted~="Jump" and wanted~="TalkListen" and wanted~="TalkReply" then
   if expSwing then pose=({"slash_1","slash_2","slash_3"})[g.exploreSwingChain or 1]
   elseif wanted=="Dodge" then pose="dodge_jade"
   elseif waterGait then pose=g.motion.speed>=.10 and "water_walk" or "idle_sword"
   elseif groundGait and (stride[wanted] or gaitDuration[wanted]) then pose=wanted
   elseif not water then pose=(wanted=="Run" or wanted=="Walk") and "run_sword" or "idle_sword" end
  end
  self.sheathUntil=nil
  self.swordRig.visible=pose~=nil
  local serial=(hero and wanted=="Attack01") and hero.swingSerial or (expSwing and g.exploreSwingSerial or nil)
  if pose and (pose~=self.swordPose or (serial and self.swordSerial~=serial)) then
   local loop=pose=="water_walk" or pose=="idle_sword" or pose=="run_sword" or stride[pose]~=nil
   assert(self.swordRig:play(pose,loop)>0,pose)
  end
  if pose then
   if siegeShot then self.swordRig.speed=pose:match("^slash") and 2.34 or 1
   elseif groundGait and pose==wanted then self.swordRig.speed=self.node.speed
   elseif waterGait and pose=="water_walk" then self.swordRig.speed=math.max(.04,g.motion.speed/2.45)
   else self.swordRig.speed=b and (b.hitStop or 0)>0 and 0 or pose=="dodge_jade" and 2.6 or pose=="heavy_break" and 1.7 or pose:match("^slash") and 2.1 or 1 end
  end
  if pose=="water_walk" then
   -- Dora elapsed keeps advancing across loops. Compare against the local 18-frame clip.
   local cursor=self.swordRig.elapsed % .60
   local prev=self.waterElapsed
   -- Author's 30 Hz clip has L at frame 0 and R at frame 9; looping crosses frame 0.
   if prev==nil or cursor+.001<prev then c.waterContact="WATER_TAP_L";c:emit("WATER_STEP") end
   if (prev==nil or prev<.30 or cursor<prev) and cursor>=.30 then c.waterContact="WATER_TAP_R";c:emit("WATER_STEP") end
   self.waterElapsed=cursor
  else self.waterElapsed=nil end
  self.swordPose=pose;self.swordSerial=serial
 end
 self.node.visible=not showComaPose and not showWakePose and not self.swordPose
end
function Hero:once(name) self.held=name;self:set(name);self.age=0 end
return Hero
