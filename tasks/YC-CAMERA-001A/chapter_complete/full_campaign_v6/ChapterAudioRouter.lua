local D=require("Dora")
local files=require("AudioBindings")
local exploration=require("ExplorationAudio")
local R={}
local alias={
 MUS_THEME_WATCH_CODA="MUS_THEME_WATCH_MOTIF",
 SFX_HERO_FOOTSTEP_WOOD="SFX_FOOTSTEP_WOOD",SFX_HERO_FOOTSTEP_STONE="SFX_FOOTSTEP_STONE",SFX_HERO_FOOTSTEP_SOIL="SFX_TRAINING_FOOTSTEP",
 SFX_JADE_MUSIC_RELEASE="MUS_THEME_JADE_RELEASE",SFX_INCENTIVE_COIN="SFX_COIN_LIGHT",SFX_BASKET="SFX_BAMBOO_BASKET",SFX_CLOTH="SFX_CLOTH_MOVE",SFX_REED_WIND="AMB_REEDS_WIND",SFX_PAPER="SFX_PAPER_FLIP",SFX_GRAIN_BAG="SFX_BAMBOO_BASKET",SFX_ITEM_PICKUP="UI_ITEM_PICK",
 SFX_BOAT_TIMBER="AMB_BOAT_WOOD",SFX_BOAT_ROPE="AMB_ROPE_FRICTION",SFX_BODY_CONTACT="SFX_CLOTH_MOVE",
 SFX_PALM_BRACE="SFX_CLOTH_MOVE",SFX_JADE_GRASP="SFX_JADE_IDLE",SFX_JADE_GLOW_START="SFX_JADE_GLOW",
 SFX_JADE_SETTLE="SFX_JADE_CRACKLE",SFX_REWIND_RELEASE="SFX_JADE_RELEASE",SFX_TASK_COMPLETE="UI_TASK_COMPLETE",
 SFX_UI_PAGE_OPEN="UI_PAGE_OPEN",SFX_UI_CONFIRM="UI_CONFIRM",SFX_ANTICIPATE="SFX_CLOTH_MOVE",SFX_ROLL_GROUND_CONTACT="SFX_CLOTH_MOVE"
}
local beds={DOCK="AMB_DOCK_WATER_SOFT",FARMLAND="AMB_REEDS_WIND",VILLAGE="AMB_VILLAGE_FAR",MARKET="AMB_VILLAGE_FAR"}
local function trace(c,op,id,arg)
 if not c.audioTrace then return end
 c.audioTrace[#c.audioTrace+1]=("%.6f,%s,%s,%.5f"):format(D.App.totalTime,op,id or "",arg or 0)
end
local function state(c)
 if not c.audio then
  c.audio={musicBus=D.AudioBus(),bedBus=D.AudioBus(),fxBus=D.AudioBus(),lanes={},hot={},voices={},last={},variants={},occasion=8,occasionIndex=0}
  local save=c.g and c.g.savePath
  local root=save and save:gsub("\\","/"):match("^(.*)/[^/]*$") or D.Content.searchPaths[1]
  c.audio.hotFolder=D.Path(root,"hot_audio")
  c.audio.fxBus.volume=.66
 end
 return c.audio
end
local function voice(c,id,bus,loop,volume,path)
 if id=="AMB_BIRDS_NATURAL" then return nil,"disabled_by_policy" end
 path=path or state(c).hot[id] or files[id]
 if not path then return nil,"reserved" end
 if not D.Content:exist(path) then return nil,"missing_file" end
 local n=D.AudioSource(path,false,bus)
 if not n then return nil,"load_failed" end
 n.looping=loop;n.volume=volume
 if not n:playBackground() then return nil,"play_failed" end
 return n,"playing"
end
local function record(c,id,reason)
 local a=state(c)
 if not a.seen then a.seen={} end
 if a.seen[id]~=reason then a.seen[id]=reason;c.log("audio_native "..id.." "..reason) end
end
local function isOneShotMusic(id)
 return id=="MUS_THEME_JADE_CHARGE" or id=="MUS_THEME_JADE_RELEASE" or id=="MUS_THEME_JADE_TAIL"
  or id=="MUS_THEME_WATER_TOWN_LOOP" or id=="MUS_THEME_WATER_TOWN_LOOP_B"
end
local function lane(c,key,id)
 local a=state(c);local old=a.lanes[key]
 local path=id and (a.hot[id] or files[id])
 if id=="MUS_THEME_WATER_TOWN_LOOP" and c.audioReview=="step" then
  if not a.stepChecked then
   a.stepChecked=true
   a.stepPath=D.Content:exist(exploration.stepMusic) and exploration.stepMusic or nil
   if not a.stepPath then record(c,id,"step_preview_missing_using_original") end
  end
  path=a.stepPath or path
 end
 if old and old.id==id and old.path==path and (not id or (old.n and old.n.playing)) then return "same_theme" end
 local n,status
 if id then
  local looping=key=="rewind" or key=="bed" or (key=="music" and not isOneShotMusic(id))
  local bus=key=="rewind" and a.fxBus or key=="bed" and a.bedBus or a.musicBus
  n,status=voice(c,id,bus,looping,.001,path)
  if not n and a.stepPath and path==a.stepPath then
   record(c,id,"step_preview_"..status.."_using_original")
   a.stepPath=nil
   path=a.hot[id] or files[id]
   n,status=voice(c,id,bus,looping,.001,path)
  end
  record(c,id,status)
  if not n then return status end
 end
 if key=="music" and a.fadingMusic and a.fadingMusic~=old and a.fadingMusic.playing then
  a.fadingMusic:stop(.18);a.fadingMusic=nil
 end
 if old and old.n then
  old.n:stop(.85)
  if key=="music" then a.fadingMusic=old.n end
  a.voices[#a.voices+1]=old.n
 end
 trace(c,key,id,0)
 a.lanes[key]={id=id,n=n,age=0,path=path}
 return status or "silence"
end
function R.dispatch(c,key,walking)
 local id=alias[key] or key
 local enabled=exploration.enabled(c)
 local motion=c.g.motion
 local speed=motion and motion.speed or 0
 if enabled and id=="SFX_WATER_STEP" then
  local surface=exploration.surface(c,"VILLAGE")
  walking=surface=="WATER" and not c.airAge
  id="SFX_EXPLORE_STEP_"..surface
 end
 local effect=enabled and exploration.effects[id]
 if effect then
  if walking and speed<.10 then return "no_walk_motion" end
  local a=state(c)
  local time=D.App.totalTime
  if time-(a.last[id] or -1)<effect.cooldown then return "rate_limited" end
  a.last[id]=time
  local variant=(a.variants[id] or 0)%#effect.paths+1
  local path=effect.paths[variant]
  a.variants[id]=variant
  local n,status=voice(c,id,a.fxBus,false,effect.gain,path)
  if not n then
   record(c,id,"candidate_"..status.."_using_"..effect.fallback)
   path=a.hot[effect.fallback] or files[effect.fallback]
   n,status=voice(c,effect.fallback,a.fxBus,false,effect.gain,path)
  else
   record(c,id,status)
  end
  if n then
   trace(c,"sample",path,effect.gain)
   a.voices[#a.voices+1]=n
   trace(c,"sfx",id,effect.gain*.66)
  end
  return status
 end
 if key:find("^SFX_UI_BATTLE_") then id="UI_PRESS" end
 if key=="MUS_THEME_SILENCE" then return lane(c,"music",nil) end
 if key=="MUS_THEME_WATER_TOWN" and not c.h.dir.active then id="MUS_THEME_WATER_TOWN_LOOP" end
 if key=="MUS_THEME_WATCH" and c.h.dir.active then id="MUS_THEME_WATCH_SIMPLE" end
 if key:match("^MUS_") then return lane(c,"music",id) end
 if key:match("^SFX_UI_") and not files[id] then id=key:sub(5) end
 if not files[id] then return "reserved" end
 local a=state(c);local time=D.App.totalTime
 if time-(a.last[id] or -1)<(id:find("FOOTSTEP") and .105 or .075) then return "rate_limited" end
 a.last[id]=time
 local n,status=voice(c,id,a.fxBus,false,.85)
 if n then a.voices[#a.voices+1]=n;trace(c,"sfx",id,.561) end
 record(c,id,status);return status
end
function R.update(c,dt,zone)
 local a=state(c)
 local shot=c.h.dir.active and c.h.dir.shot and c.h.dir.shot[1]
 if shot=="06" and c.h.dir.elapsed>c.h.dir.shot[5]*.58 and a.lanes.music and a.lanes.music.id=="MUS_THEME_JADE_RELEASE" then
  lane(c,"music","MUS_THEME_JADE_TAIL")
 end
 -- Alternate ONLY the two daily water-town tracks (ours + teammate's) cleanly & never drop to silence.
 local ml=a.lanes.music
 if ml and ml.id and ml.n and not ml.n.playing then
  local fallback
  if ml.id=="MUS_THEME_WATER_TOWN_LOOP" then fallback="MUS_THEME_WATER_TOWN_LOOP_B"
  elseif ml.id=="MUS_THEME_WATER_TOWN_LOOP_B" then fallback="MUS_THEME_WATER_TOWN_LOOP"
  else
   fallback=c.theme and c.theme~="SILENCE" and ("MUS_THEME_"..c.theme) or "MUS_THEME_WATER_TOWN_LOOP"
   if isOneShotMusic(fallback) and fallback~="MUS_THEME_WATER_TOWN_LOOP" and fallback~="MUS_THEME_WATER_TOWN_LOOP_B" then
    fallback="MUS_THEME_WATER_TOWN_LOOP"
   end
  end
  lane(c,"music",fallback)
 end
 lane(c,"rewind",shot=="05" and "SFX_REWIND_LOOP" or nil)
 local gain=c.mix or {music=1,ambient=1,effects=1}
 -- Do not cut or heavily duck BGM during normal daily dialogue; gentle duck only on major cutscenes.
 local duckScale=c.h.dir.active and .62 or (c.g.story.page=="交谈" and .84 or 1.0)
 local music=duckScale*gain.music
 if a.musicLevel~=music then a.musicLevel=music;a.musicBus:fadeVolume(.35,music);trace(c,"music_gain","",music) end
 if a.fxLevel~=gain.effects then a.fxLevel=gain.effects;a.fxBus:fadeVolume(.12,.66*gain.effects) end
 local indoors=zone=="ANCESTRAL_HALL_IN"
 local ambDuck=c.h.dir.active or c.g.story.page=="交谈"
 local level=(ambDuck and .5 or 1)*(indoors and .13 or .53)*gain.ambient
 if a.bedLevel~=level then a.bedLevel=level;trace(c,"bed_gain","",level);a.bedBus:fadeVolume(.55,level) end
 local villageSound=c.g.story.page~="声明" and not zone:find("BATTLE") and (not shot or tonumber(shot)>=7)
 local bed=villageSound and (beds[zone] or "AMB_VILLAGE_FAR") or nil
 lane(c,"bed",bed)
 for _,v in pairs(a.lanes) do
  if v.n and v.age<.85 then v.age=math.min(.85,v.age+dt);v.n.volume=v.age/.85 end
 end
 for i=#a.voices,1,-1 do if not a.voices[i].playing then table.remove(a.voices,i) end end
 if villageSound and zone=="DOCK" then
  a.occasion=a.occasion-dt
  if a.occasion<=0 then
   local sounds={"AMB_BOAT_WOOD","AMB_ROPE_FRICTION","AMB_PADDLE_WATER"}
   a.occasionIndex=a.occasionIndex%3+1;R.dispatch(c,sounds[a.occasionIndex]);a.occasion=8+a.occasionIndex*1.7
  end
 end
end
function R.close(c)
 local a=c.audio;if not a then return end
 for _,v in pairs(a.lanes) do if v.n then v.n:stop() end end
 for _,n in ipairs(a.voices) do n:stop() end
 c.audio=nil
end
return R
