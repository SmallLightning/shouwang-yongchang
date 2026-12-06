local D=require("Dora")
local siegeDressing=require("SiegeDressing")
local wallRun=require("WallRun")
local landingMat=require("R2Mat")
local ledgeDrop=.38
local C=require("registry_data")
local router=require("ChapterAudioRouter")
local explorationAudio=require("ExplorationAudio")
local zones={dock="DOCK",market="MARKET",farm="FARMLAND",granary="FARMLAND",smith="SMITHY",ancestral="ANCESTRAL_HALL_OUT",yard="TRAINING_GROUND",survey="FUTURE_FORT"}
local themes={["声明"]="WATCH",["命名"]="WATER_TOWN",["结尾"]="WATCH"}
local musicShot={["01"]="BATTLE",["02"]="BATTLE",["03"]="SILENCE",["04"]="JADE",["05"]="JADE_CHARGE",["06"]="JADE_RELEASE",["07"]="SILENCE",["08"]="WATER_TOWN",["09"]="WATER_TOWN",["14"]="WANG",["15"]="WANG",["16"]="WANG",["17"]="WANG",["18"]="WATCH",["19"]="SILENCE",["20"]="WATCH",["21"]="WATCH_CODA"}
local ambient={DOCK="WATER",MARKET="DISTANT_MARKET",FARMLAND="REED_WIND",SMITHY="BELLOWS",ANCESTRAL_HALL_OUT="VILLAGERS",TRAINING_GROUND="TRAINING_WOOD",BATTLE_FRONT="BATTLE_DISTANT",BATTLE_REAR="BATTLE_DISTANT"}
local function emit(c,id,detail,location,walking)
 local key=id:match("^MUS_") and id or "SFX_"..id
 c.cueCounts[key]=(c.cueCounts[key] or 0)+1
 local status=router.dispatch(c,key,walking)
 if c.cueCounts[key]<=2 or key:match("^MUS_") then c.log(("cue %s %s at %.2f %.2f %s"):format(key,status,location and location[1] or c.g.map.x,location and location[2] or c.g.map.y,detail or "")) end

end
local function feature(c)
 local g=c.g;local z=g.map:zone()
 if c.tactics.b then return c.tactics.b.phase=="交战" and "BATTLE_FRONT" or "BATTLE_REAR" end
 if g.inside=="ancestral-main" then return "ANCESTRAL_HALL_IN" end
 return z and zones[z.id] or "VILLAGE"
end
local function snapshot(c)
 local g,s=c.g,c.g.story;local b=s.battle or c.tactics.b
 return {step=s.step,page=s.page,b=b,phase=b and b.phase,wave=b and b.wave,aid=b and b.aid or 0,
  wounded=s.wounded,day=s.day,ap=s.ap,zone=feature(c),shot=c.h.dir.active and c.h.dir.shot[1]}
end
local function tickEvents(c,old,new)
 if c.soundZone~=new.zone then
  if c.soundZone then c:emit("ZONE_EXIT_"..c.soundZone) end
  c.soundZone=new.zone;c:emit("ZONE_ENTER_"..new.zone)
 end
 if new.shot~=old.shot then
  if new.shot then c:emit("SHOT_"..new.shot) end
  local k=({["01"]="BATTLE_DISTANT",["04"]="JADE_CHARGE",["05"]="REWIND_START",["06"]="REWIND_END",["07"]="BOAT_TIMBER",["08"]="BOAT_ROPE",["19"]="TRAINING_WOOD"})[new.shot]
  if k then local m=c.h.dir.marks[c.h.dir.shot[3]];c:emit(k,new.shot,m and {m[1],m[3]}) end
 end
 if old.step~=new.step and new.step>old.step then
  c:emit(("STORY_%02d"):format(new.step));c:emit("TASK_COMPLETE")
  local k=({[3]="GRAIN_BAG",[4]="WOOD_CRATE",[9]="ANVIL",[11]="PAPER"})[old.step];if k then c:emit(k) end
 end
 if old.page~=new.page then c:emit("UI_PAGE_OPEN",new.page) end
 if new.b and (old.phase~=new.phase or old.b~=new.b) then c:emit(new.phase=="交战" and "WAVE_START" or (new.phase=="间歇" and "WAVE_END" or "DIRECTION_ALERT")) end
 if old.b and not new.b then c:emit("WAVE_END") end
 if old.aid<new.aid then c:emit("AID_ZONE") end
 if old.ap>new.ap then c:emit("UI_CONFIRM") end
 local shotTheme=musicShot[new.shot]
 if shotTheme=="WATER_TOWN" then shotTheme="WATER_TOWN_LOOP" end
 local theme=shotTheme or themes[new.page] or "WATER_TOWN_LOOP"
 if c.tactics.report then theme="WATCH"
 elseif new.b then
  local p=new.b.pressure[new.b:threat()] or 0
  if new.phase=="交战" then
   local wantHigh=(c.theme=="BATTLE_HIGH") and (p>4.2) or (p>7.5)
   local target=wantHigh and "BATTLE_HIGH" or "BATTLE_LOW"
   local now=D.App.totalTime
   if (c.theme=="BATTLE_HIGH" or c.theme=="BATTLE_LOW") and target~=c.theme and (now-(c.battleMusicAt or -99))<8.0 then
    theme=c.theme
   else
    theme=target
   end
  else
   theme="BATTLE_PREP"
  end
 elseif not new.shot and new.zone:find("ANCESTRAL") then theme="WANG_LOOP" end
 if theme=="WATER_TOWN" then theme="WATER_TOWN_LOOP" end
 -- Keep whichever daily water-town track (A or B) is already playing uninterrupted during daily explore/dialogue!
 local sameDaily=(theme=="WATER_TOWN_LOOP") and (c.theme=="WATER_TOWN_LOOP" or c.theme=="WATER_TOWN_LOOP_B")
 if theme~=c.theme and not sameDaily then
  c.theme=theme
  if theme=="BATTLE_HIGH" or theme=="BATTLE_LOW" then c.battleMusicAt=D.App.totalTime end
  c:emit("MUS_THEME_"..theme)
  if new.b then c.log(("music_transition %.4f %s wave=%d phase=%s pressure=%.3f"):format(D.App.totalTime,theme,new.wave,new.phase,new.b.pressure[new.b:threat()])) end
 end
end
local function install(c)
 c.h.chapterHost=c;c.cueCounts={};c.emit=emit;c.h.dir.marks.survey={30.2527,0,89.4365}
 c.actorEvent=function(self,event,clip,frame)
  if event=="DOOR_CONTACT" and c.touchingDoor then
   c.g.doorwork:contact(c.touchingDoor);c.touchingDoor=nil;return
  end
  if event=="JADE_SETTLE" and self.h.dir.active and self.h.dir.shot[1]=="06" then router.dispatch(self,"MUS_THEME_JADE_TAIL") end
  local tag=event
  if event=="FOOT_L_CONTACT" or event=="FOOT_R_CONTACT" then
   local zone=feature(self)
   local fallback=self.g.inside and explorationAudio.surface(self,zone)
    or zone=="DOCK" and "WOOD"
    or (zone=="FARMLAND" or zone=="FUTURE_FORT" or zone=="TRAINING_GROUND") and "SOIL" or "STONE"
   tag="HERO_FOOTSTEP_"..fallback
   if explorationAudio.enabled(self) then
    if self.airAge or self.exploreLandSound then return end
    local surface=explorationAudio.surface(self,zone)
    if surface=="WATER" and self.avatar and self.avatar.swordRig then return end
    tag="EXPLORE_STEP_"..surface
   end
  end
  local a=self.avatar;local source
  if a then
   local part=event=="FOOT_L_CONTACT" and "FootL" or event=="FOOT_R_CONTACT" and "FootR" or event:find("JADE") and "Jade" or "HandR"
   local p=a:worldAnchor(part);source={p[1],p[3]}
  end
  local walking=clip=="Walk" and (event=="FOOT_L_CONTACT" or event=="FOOT_R_CONTACT")
  self:emit(tag,clip.." F"..frame,source,walking)
 end
 require("ChapterProps")(c)
 c.dressing=require("QualityVillage").new(c)
 landingMat.install(c)
 c.road=require("RoadLife").new(c)
 c.avatar=require("HeroActor").new(c)
 c.h.dir.visualHero=c.avatar
 c.g.doorwork.onCue=function(opened,x,z)
  c:emit(opened and "WOOD_DOOR_OPEN" or "WOOD_DOOR_CLOSE",nil,{x,z})
 end
 local operate=c.g.operate
 function c.g:operate(kind,doorId)
  local hand=kind=="door" and c.avatar and self.vx^2+self.vz^2<.16^2
   and (self.dashTime or 0)<=0 and c.avatar.clip~="DoorTouch"
  local ok,id,waiting=operate(self,kind,doorId,hand)
  if not ok then return false end
  if kind=="window" then
   c:emit("WOOD_WINDOW")
   if c.avatar then c.avatar:once("DoorTouch") end
  elseif waiting then
   c.touchingDoor=id
   c.avatar:once("DoorTouch")
  elseif c.touchingDoor==id then
   c.touchingDoor=nil
  end
  return true,id
 end
 c.calendar=require("R6Presentation").calendar(c)
 local follow=c.g.cam.update
 function c.g.cam:update(dt,position)
  local height=c.fallCameraHeight
  local edge=c.fallCameraEdge
  if not height and edge and edge-position.y>ledgeDrop then height=edge end
  local rig=c.h.r
  if height and height>position.y then
   rig.ledgeLowerY=position.y+rig.offset
   if edge then
    local g=c.g
    local speed=math.sqrt(g.vx*g.vx+g.vz*g.vz)
    local lead=speed>.001 and .28/speed or 0
    rig.ledgeProbeX,rig.ledgeProbeZ=position.x+g.vx*lead,position.z+g.vz*lead
   end
   position=D.Vec3(position.x,height,position.z)
  end
  follow(self,dt,position)
  rig.ledgeLowerY,rig.ledgeProbeX,rig.ledgeProbeZ=nil,nil,nil
 end
 local advance=c.tick
 function c:tick(dt,i,draw)
  self.exploreLandSound=nil
  local motion=self.g.motion
  motion.speed,motion.intent,motion.pivot=0,false,false
  require("BagItems").update(self.g)
  local current=self.g.story
  landingMat.sync(self)
  if self.calendarStory~=current then
   self.calendarStory=current;self.calendarDay=current.day;self.firstDawn=false
  end
  local dawn=self.h.dir.active and self.h.dir.i==7 and not self.firstDawn
  if current.day>self.calendarDay or dawn then
   self.firstDawn=true;self.calendar:start(current.day)
  end
  self.calendarDay=current.day
  if self.calendar.active then
   if draw and not i.skip then self.dressing:prepareUpcomingBattle() end
   if draw then self.panel(dt,{}) end
   self.calendar:update(dt,i.skip);router.update(self,dt,feature(self));return
  end
  local battle=self.tactics.b
  if battle then battle.timingLog=self.log end
  local old=snapshot(self)
  local page=self.h.ui.page
  if draw then
   if i.back and self.homeMenu~="formation" and not self.g.uiState.settings.firstDisplay and not self.tactics.orderPrompt and not require("Spotlight").group(self,page~="hud") and not self.h.dir.active and not self.g.uiState.modal and not self.g.uiState.settings.pending and not self.g.uiState.roadText then
    if page~="hud" then self.h.ui:setPage(page=="settings" and self.g.uiState.prevOverlay or "hud")
    elseif self.g.story.page~="声明" then self.h.ui:setPage("pause") end
    router.dispatch(self,"UI_CANCEL");i.back=false
   end
   self.panel(dt,i)
   if page~="hud" or self.h.ui.page~="hud" or self.g.uiState.consumed then
    landingMat.sync(self)
    self.g.vx,self.g.vz=0,0;tickEvents(self,old,snapshot(self));router.update(self,dt,feature(self));return
   end
  end
  local g,h=self.g,self.h
  g.sprinting=i.run and h.ui:ownsWorld() and g.story.page=="探索" and not self.menu and not h.dir.active
  local oldUI=self.previousUI or h.ui.page
  local fighting=self.tactics.b
  local swingBefore,dodgeStarted,landed,takeoff
  if not fighting and g.story.page=="探索" and h.ui:ownsWorld() and not h.dir.active and not g.panelHover then
   g.dashCD=math.max(0,(g.dashCD or 0)-dt);g.dashTime=math.max(0,(g.dashTime or 0)-dt)
   swingBefore=g.exploreSwingTime or 0
   g.exploreSwingTime=math.max(0,swingBefore-dt)
   if i.exploreSwing and g.exploreSwingTime<=0.06 then
    g.exploreSwingChain=((g.exploreSwingChain or 0)%3)+1
    g.exploreSwingSerial=(g.exploreSwingSerial or 0)+1
    g.exploreSwingTime=explorationAudio.swingDuration
    swingBefore=g.exploreSwingTime
    self:emit("SWING")
   end
   if i.roll and g.dashCD==0 then dodgeStarted=true;g.dashTime=.16;g.dashCD=.62
    g.dashX,g.dashZ=h.r:axis(i.right,i.forward);local l=(g.dashX^2+g.dashZ^2)^.5
    if l<.01 then g.dashX,g.dashZ=math.sin(g.angle),math.cos(g.angle) else g.dashX,g.dashZ=g.dashX/l,g.dashZ/l end
   end
  end
  local canJump=h.ui:ownsWorld() and not h.dir.active and not self.homeMenu and not g.uiState.modal and
   ((not fighting and g.story.page=="探索") or (fighting and fighting.phase=="交战" and fighting.heroMode and fighting.hero.hp>0))
  if not canJump and (h.dir.active or fighting and fighting.phase~="交战") then self.airAge=nil;self.air=0;self.exploreJumpSound=nil end
  if not self.airAge then self.passiveDrop=nil end
  local ax,az=fighting and fighting.hero.x or g.map.x,fighting and fighting.hero.z or g.map.y
  local beforeFloor=g.map:elevation(ax,az)
  if i.jump and canJump and not self.airAge then
   if not wallRun.start(self,fighting,ax,az,beforeFloor) then
    self.airAge=0;self.launchFloor=beforeFloor
    self.exploreJumpSound=explorationAudio.enabled(self)
   end
  end
  if self.wallAscent then
   wallRun.step(self,fighting,dt)
  elseif self.airAge then
   if fighting then i.strike=false;i.roll=false end
   local before=self.airAge;self.airAge=self.airAge+dt
   if self.exploreJumpSound and before<.10 and self.airAge>=.10 then
    takeoff=true
    self.exploreJumpSound=nil
   end
   local flight=math.max(0,self.airAge-.10)
   local floor=g.map:elevation(ax,az)
   self.air=math.max(0,(self.launchFloor or floor)-floor+11.25*flight*(.62-flight))
   if flight>=.62 and (self.air<=.05 or flight>=1.15) then
    if explorationAudio.enabled(self) then landed=true
    else self:emit(g.inside and "HERO_FOOTSTEP_WOOD" or "HERO_FOOTSTEP_STONE") end
    self.airAge=nil;self.launchFloor=nil;self.air=0;self.passiveDrop=nil
   end
  end
  if not fighting and not h.dir.active then
   local fov=g.sprinting and (i.right~=0 or i.forward~=0) and 56 or 52
   D.View.fieldOfView=D.View.fieldOfView+(fov-D.View.fieldOfView)*(1-math.exp(-dt*5))
  end
  g.footOffset=self.air or 0
  if fighting then fighting.hero.footY=g.map:elevation(fighting.hero.x,fighting.hero.z)+g.footOffset end
  g.itemToast=math.max(0,(g.itemToast or 0)-dt)
  if not fighting and canJump then
   -- The follow adapter runs after horizontal movement, before passive fall detection.
   if not self.airAge then self.fallCameraEdge=beforeFloor
   elseif self.passiveDrop then self.fallCameraHeight=beforeFloor+self.air end
  end
  advance(self,dt,i,draw)
  self.fallCameraEdge,self.fallCameraHeight=nil,nil
  landingMat.sync(self)
  local endX,endZ=fighting and fighting.hero.x or g.map.x,fighting and fighting.hero.z or g.map.y
  if not self.airAge and canJump and beforeFloor-g.map:elevation(endX,endZ)>ledgeDrop then
   self.airAge=.41;self.launchFloor=beforeFloor-11.25*.31*.31;self.passiveDrop=true
  end
  if self.airAge and self.launchFloor then
   local x,z=fighting and fighting.hero.x or g.map.x,fighting and fighting.hero.z or g.map.y
   local time=math.max(0,self.airAge-.10)
   self.air=math.max(0,self.launchFloor+11.25*time*(.62-time)-g.map:elevation(x,z));g.footOffset=self.air
  end
  local actionAudio=explorationAudio.enabled(self)
  self.exploreLandSound=landed and not self.airAge and actionAudio
  if actionAudio then
   if self.exploreLandSound then self:emit("EXPLORE_LAND_"..explorationAudio.surface(self,feature(self))) end
   if takeoff then self:emit("EXPLORE_TAKEOFF") end
   if dodgeStarted and not self.airAge then self:emit("EXPLORE_DODGE") end
   local mark=explorationAudio.swingMark[g.exploreSwingChain]
   if mark and swingBefore and g.exploreSwingTime>0 and not self.airAge and (g.dashTime or 0)<=0 then
    local boundary=explorationAudio.swingDuration-mark
    if swingBefore>boundary and g.exploreSwingTime<=boundary then
     self:emit("EXPLORE_SWING_"..g.exploreSwingChain,"swing "..g.exploreSwingSerial)
    end
   end
  end
  if self.tactics.b then local hero=self.tactics.b.hero;hero.footY=g.map:elevation(hero.x,hero.z)+(self.air or 0) end
  if old.page=="序章" and self.g.story.page=="命名" and not self.firstDawn then
   self.firstDawn=true;self.calendar:start(1)
  end
  if oldUI~=h.ui.page and h.ui.page=="hud" then router.dispatch(self,"UI_PAGE_CLOSE") end
  self.previousUI=h.ui.page
  if i.back then router.dispatch(self,"UI_CANCEL") end
  if self.avatar then
   self.avatar:update(dt)
   if self.tactics.b and (self.tactics.b.hitStop or 0)>0 then self.avatar.node.speed=0 end
  end
  if self.touchingDoor and not g.doorwork.byId[self.touchingDoor].wait then self.touchingDoor=nil end
  if h.dir.active and h.dir.i<=6 and h.s.root.visible then
   siegeDressing.sample(h.s,self.avatar)
  end
  self.dressing:tick(dt)
  self.road:update(dt,false)
  tickEvents(self,old,snapshot(self))
  router.update(self,dt,feature(self))
 end
 local close=c.close
 function c:close()
  local edit=self.estateScene and self.estateScene.formationEdit
  if edit and edit.editor then edit.editor:close() end
  if self.h.dir.active then self.h.dir:finish("shutdown");self.after=nil end
  self.calendar.root:removeFromParent();router.close(self)
  if self.ambience then D.Audio:stop(self.ambience) end
  close(self)
 end
end
return {install=install}
