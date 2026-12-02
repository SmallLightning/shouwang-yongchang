local D=require("Dora")
local C=require("registry_data")
local router=require("ChapterAudioRouter")
local zones={dock="DOCK",market="MARKET",farm="FARMLAND",granary="FARMLAND",smith="SMITHY",ancestral="ANCESTRAL_HALL_OUT",yard="TRAINING_GROUND",survey="FUTURE_FORT"}
local themes={["声明"]="WATCH",["命名"]="WATER_TOWN",["结尾"]="WATCH"}
local musicShot={["01"]="BATTLE",["02"]="BATTLE",["03"]="SILENCE",["04"]="JADE",["05"]="JADE",["06"]="JADE",["07"]="SILENCE",["08"]="WATER_TOWN",["09"]="WATER_TOWN",["14"]="WANG",["15"]="WANG",["16"]="WANG",["17"]="WANG",["18"]="WATCH",["19"]="SILENCE",["20"]="WATCH",["21"]="WATCH_CODA"}
local ambient={DOCK="WATER",MARKET="DISTANT_MARKET",FARMLAND="REED_WIND",SMITHY="BELLOWS",ANCESTRAL_HALL_OUT="VILLAGERS",TRAINING_GROUND="TRAINING_WOOD",BATTLE_FRONT="BATTLE_DISTANT",BATTLE_REAR="BATTLE_DISTANT"}
local function emit(c,id,detail,location)
 local key=id:match("^MUS_") and id or "SFX_"..id
 c.cueCounts[key]=(c.cueCounts[key] or 0)+1
 local status=router.dispatch(c,key)
 if c.cueCounts[key]<=2 or key:match("^MUS_") then c.log(("cue %s %s at %.2f %.2f %s"):format(key,status,location and location[1] or c.g.map.x,location and location[2] or c.g.map.y,detail or "")) end

end
local function feature(c)
 local g=c.g;local z=g.map:zone()
 if c.tactics.b then return c.tactics.b.phase=="交战" and "BATTLE_FRONT" or "BATTLE_REAR" end
 if g.inside=="ancestral-main" then return "ANCESTRAL_HALL_IN" end
 return z and zones[z.id] or "VILLAGE"
end
local function snapshot(c)
 local g,s=c.g,c.g.story;local b=s.battle
 return {step=s.step,page=s.page,b=b,phase=b and b.phase,wave=b and b.wave,aid=b and b.aid or 0,
  wounded=s.wounded,day=s.day,ap=s.ap,zone=feature(c),shot=c.h.dir.active and c.h.dir.shot[1]}
end
local function tickEvents(c,old,new)
 if old.zone~=new.zone or not c.soundZone then
  if c.soundZone then c:emit("ZONE_EXIT_"..c.soundZone) end
  if c.ambience then D.Audio:stop(c.ambience);c.ambience=nil end
  c.soundZone=new.zone;c:emit("ZONE_ENTER_"..new.zone)
  local id=ambient[new.zone];if id then
   local file=router.resolve("SFX_"..id);if file and D.Content:exist(file) then c.ambience=D.Audio:play(file,true) end
   c.log("ambience "..id.." "..(c.ambience and "playing" or "silent").." zone="..new.zone)
  end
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
 if new.b and new.phase=="交战" and new.b.lastContact then
  if c.contactBattle~=new.b or c.contactWave~=new.wave then c.contactTimes={};c.contactBattle=new.b;c.contactWave=new.wave end
  for index,hit in pairs(new.b.lastContact) do
   if c.contactTimes[index]~=hit.time then
    c.contactTimes[index]=hit.time
    local cue=({"ARROW_RELEASE","SPEAR_SWING","SHIELD_HIT"})[new.b.units[index].kind]
    c:emit(cue,"squad="..index.." slot="..hit.slot.." zone="..hit.zone)
   end
  end
 end
 if old.aid<new.aid then c:emit("AID_ZONE") end
 if old.ap>new.ap then c:emit("UI_CONFIRM") end
 local theme=musicShot[new.shot] or themes[new.page] or "WATER_TOWN"
 if new.b then theme=new.phase=="交战" and (new.b.pressure[new.b:threat()]>6 and "BATTLE_HIGH" or "BATTLE_LOW") or "BATTLE_PREP"
 elseif c.tactics.report then theme="SILENCE"
 elseif not new.shot and new.zone:find("ANCESTRAL") then theme="WANG"
 elseif not new.shot and new.zone=="TRAINING_GROUND" then theme="SILENCE" end
 if theme~=c.theme then c.theme=theme;c:emit("MUS_THEME_"..theme) end
end
local function install(c)
 c.h.chapterHost=c;c.cueCounts={};c.emit=emit;c.h.dir.marks.survey={30.2527,0,89.4365}
 c.actorEvent=function(self,event,clip,frame)
  local tag=event
  if event=="FOOT_L_CONTACT" or event=="FOOT_R_CONTACT" then
   local zone=feature(self);tag="HERO_FOOTSTEP_"..(self.g.inside or zone=="DOCK" and "WOOD" or (zone=="FARMLAND" or zone=="FUTURE_FORT") and "SOIL" or "STONE")
   if self.g.inside then tag="HERO_FOOTSTEP_WOOD" end
  end
  local a=self.avatar;local source
  if a then
   local part=event=="FOOT_L_CONTACT" and "FootL" or event=="FOOT_R_CONTACT" and "FootR" or event:find("JADE") and "Jade" or "HandR"
   local p=a:worldAnchor(part);source={p[1],p[3]}
  end
  self:emit(tag,clip.." F"..frame,source)
 end
 require("ChapterProps")(c)
 c.dressing=require("QualityVillage").new(c)
 require("R2Mat").install(c)
 c.road=require("RoadLife").new(c)
 c.avatar=require("HeroActor").new(c)
 c.h.dir.visualHero=c.avatar
 local operate=c.g.operate
 function c.g:operate(kind)
  local ok=operate(self,kind);if ok then
   c:emit(kind=="window" and "WOOD_WINDOW" or "WOOD_DOOR")
   if c.avatar then c.avatar:once("DoorTouch") end
  end;return ok
 end
 local advance=c.tick
 function c:tick(dt,i,draw)
  local old=snapshot(self)
  local g,h=self.g,self.h
  g.sprinting=i.run and h.ui:ownsWorld() and g.story.page=="探索" and not self.menu and not h.dir.active
  if i.inspect and h.ui:ownsWorld() and g.story.page=="探索" and not self.menu and not h.dir.active and self.avatar then self.avatar:once("Inspect") end
  advance(self,dt,i,draw)
  if self.avatar then self.avatar:update(dt) end
  self.dressing:tick(dt)
  self.road:update(dt,i.inspect and not h.dir.active and h.ui:ownsWorld())
  tickEvents(self,old,snapshot(self))
 end
 local close=c.close
 function c:close()
  if self.h.dir.active then self.h.dir:finish("shutdown");self.after=nil end
  if self.streaming then D.Audio:stopStream(.2) end
  if self.ambience then D.Audio:stop(self.ambience) end
  close(self)
 end
end
return {install=install}