local D=require("Dora")
local mat=require("R2Mat")
local clips=require("ClipEvents")
local tracks=require("AnchorTrails")
local Hero={};Hero.__index=Hero
function Hero.new(c)
 local n=D.Model3D("motion/GuSuchuan-ACT-R2.glb")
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
 return setmetatable({swordRig=swordRig,blade=blade,guardBlade=guardBlade,node=n,anchor=anchor,sockets=sockets,c=c,elapsed=0},Hero)
end
function Hero:worldAnchor(name)
 local arr=tracks[self.clip or "Idle"][name]
 local t0=self.node.elapsed;local spec=clips[self.clip or "Idle"];if spec.loop=="loop" then t0=t0%spec.seconds end
 local t=math.min(math.max(0,t0*30),#arr/3-1)
 local i=math.floor(t)*3+1;local j=math.min(i+3,#arr-2);local f=t-math.floor(t)
 local function axis(k) return (arr[i+k]+(arr[j+k]-arr[i+k])*f)*.413054415 end
 local x,y,z=-axis(0),axis(1),-axis(2)
 local a=self.c.h.s.hero
 local b=self.c.tactics.b
 if b then local h=b.hero;a={x=h.x,z=h.z,heading=h.yaw,floorY=self.c.g.map:elevation(h.x,h.z)} end
 local cs,sn=math.cos(a.heading),math.sin(a.heading)
 return {a.x+x*cs+z*sn,(a.floorY or 0)+mat.lift(a.x,a.z)+.039501042+y+(self.c.air or 0),a.z-x*sn+z*cs}
end
function Hero:set(name)
 if self.clip==name then return end
 local spec=assert(clips[name],name)
 self.clip=name;self.elapsed=-.00001;self.age=0
 assert(self.node:play(name,spec.loop=="loop")>0,name)
 self:events(-.00001,0)
end
function Hero:events(first,last)
 for _,m in ipairs(clips[self.clip].events) do
  if m[1]/30>first and m[1]/30<=last then self.c:actorEvent(m[2],self.clip,m[1]) end
 end
end
local acts={fall="Death",breach="Block",wake="Wake",jade="Death",rewind="Rewind",signal="TurnToYard",drill="WangThink",choice="TalkReply",listen="TalkListen",touch="DoorTouch",reveal="Look"}
function Hero:update(dt)
 local c=self.c;local g,h=c.g,c.h;local a=h.s.hero;local s=g.story
 self.anchor.position=D.Vec3(a.x,(a.floorY or 0)+mat.lift(a.x,a.z),a.z);self.anchor.angleY=math.deg(a.heading)
 self.anchor.visible=s.page~="声明" and not c.tactics.b

 if self.blade then self.blade.visible=c.tactics.b~=nil end
 local moving=math.sqrt(g.vx*g.vx+g.vz*g.vz);local wanted="Idle"
 if c.tactics.b then
  local b=c.tactics.b;local fighter=b.hero
  self.anchor.visible=true;self.anchor.position=D.Vec3(fighter.x,g.map:elevation(fighter.x,fighter.z)+.03,fighter.z)
  self.anchor.angleY=math.deg(fighter.yaw)+(fighter.art and fighter.art.name=="whirl" and 360*math.min(1,fighter.art.age/.44) or 0)
  wanted=fighter.hp<=0 and "Down" or (fighter.pushUntil or -1)>b.clock and "Dodge" or fighter.action
 elseif h.dir.active then
  local q=h.dir.shot;wanted=acts[q[9]] or "Idle"
  if q[1]=="07" or q[1]=="08" then wanted="ComaBreath";self.waking=false end
  if q[1]=="09" then
   -- Wait for the native breathing loop to cross its authored seam after the boatman approaches.
   if self.clip=="ComaBreath" and h.dir.elapsed>.6 and (self.node.elapsed+.01<self.elapsed or math.floor(self.node.elapsed/clips.ComaBreath.seconds)>math.floor(self.elapsed/clips.ComaBreath.seconds)) then self.waking=true end
   wanted=self.waking and "Wake" or "ComaBreath"
  end
  if q[1]=="11" then wanted="TalkListen" end
  if q[1]=="06" then wanted="Rewind" end
  if q[1]=="22" then wanted=({[3]="Pickup",[4]="TalkReply",[8]="Inspect",[9]="Inspect",[10]="Look"})[s.step] or "TalkListen" end
 elseif moving<.16 and self.held and self.age<(clips[self.held].seconds) then wanted=self.held
 elseif s.page=="交谈" then wanted="TalkListen"
 elseif moving>.16 then
  if self.clip=="Idle" or self.clip=="Stop" or self.clip=="Start" and self.age<.4 then wanted="Start" elseif moving>2.85 then wanted="Run" else wanted="Walk" end
 elseif self.clip=="Walk" or self.clip=="Run" or self.clip=="Start" or self.clip=="Stop" and self.age<.5 then wanted="Stop" end
 if self.held and wanted~=self.held then self.held=nil end
 if c.airAge then
  wanted="Jump"
  self.anchor.y=c.tactics.b and ((c.tactics.b.hero.footY or 0)+.03) or (g:foot().y+mat.lift(a.x,a.z))
 end
 if wanted=="Attack01" then local seq=c.tactics.b.hero.swingSerial;if seq~=self.lastSwing then self.clip=nil;self.lastSwing=seq end end
 if not c.airAge and (g.dashTime or 0)>0 then wanted="Dodge" end
 self:set(wanted);self.age=self.age+dt
 self.node.speed=wanted=="Jump" and ((c.airAge<.10 or c.airAge>=.72) and (8/30)/.10 or (14/30)/.62) or c.tactics.b and (wanted=="Attack01" and (c.tactics.b.hero.chain==4 and 1.65 or 3.0) or 1) or wanted=="Walk" and math.max(.15,moving*clips.Walk.seconds/(2*.94)) or wanted=="Run" and math.max(.15,moving*clips.Run.seconds/(2*1.36)) or 1
 local t=self.node.elapsed;local prev=self.elapsed
 if t+1e-4<prev and clips[wanted].loop=="loop" then self:events(prev,clips[wanted].seconds);prev=-.00001 end
 self:events(math.max(prev,0),t)
 if t+1e-4<self.elapsed and clips[wanted].loop=="loop" then self:events(-.00001,0) end
 self.elapsed=t
 if self.guardBlade then
  local guarding=wanted=="Block" and c.tactics.b~=nil
  self.guardBlade.visible=guarding
  if guarding then
   -- Native Block poses supply the hand position. The straight blade crosses the chest.
   local grip=self:worldAnchor("HandR")
   local p=self.anchor:convertToNodeSpace(D.Vec3(table.unpack(grip)))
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
  local pose=water and "water_walk" or nil
  local expSwing=not hero and (g.exploreSwingTime or 0)>0
  if hero and wanted~="Down" and wanted~="Jump" then
   if wanted=="Attack01" then pose=({"slash_1","slash_2","slash_3","heavy_break"})[hero.chain or 1]
   elseif wanted=="Block" then pose=nil
   elseif wanted=="Dodge" then pose="dodge_jade"
   elseif not water then pose=(wanted=="Run" or wanted=="Walk") and "run_sword" or "idle_sword" end
  elseif not hero and not h.dir.active and wanted~="Down" and wanted~="Jump" and wanted~="TalkListen" then
   if expSwing then pose=({"slash_1","slash_2","slash_3"})[g.exploreSwingChain or 1]
   elseif wanted=="Dodge" then pose="dodge_jade"
   elseif not water then pose=(wanted=="Run" or wanted=="Walk") and "run_sword" or "idle_sword" end
  end
  self.sheathUntil=nil
  self.node.visible=not pose;self.swordRig.visible=pose~=nil
  local serial=(hero and wanted=="Attack01") and hero.swingSerial or (expSwing and g.exploreSwingSerial or nil)
  if pose and (pose~=self.swordPose or (serial and self.swordSerial~=serial)) then
   self.swordRig:play(pose,pose=="water_walk" or pose=="idle_sword" or pose=="run_sword")
  end
  if pose then self.swordRig.speed=b and (b.hitStop or 0)>0 and 0 or pose=="heavy_break" and 1.7 or pose:match("^slash") and 2.1 or 1 end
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
end
function Hero:once(name) self.held=name;self:set(name);self.age=0 end
return Hero