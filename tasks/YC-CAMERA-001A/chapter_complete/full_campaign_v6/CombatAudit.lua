local D=require("Dora")
return function(mode,dir,root)
 if mode=="soundAudit" then
  local R=require("ChapterAudioRouter")
  local c={log=print,h={dir={active=false}},g={story={page="探索"}}}
  local function probe(id)
   local status=R.dispatch(c,id);print("PROBE "..id.." "..status);return status
  end
  assert(probe("MUS_THEME_WATCH")=="playing");assert(probe("MUS_THEME_WATCH")=="same_theme")
  R.update(c,.1,"DOCK");D.sleep(.3)
  c.g.story.page="交谈";R.update(c,.4,"ANCESTRAL_HALL_IN");D.sleep(.65)
  print("audio buses ducked",c.audio.musicBus.volume,c.audio.bedBus.volume)
  assert(c.audio.musicBus.volume<.40 and c.audio.bedBus.volume<.1)
  assert(probe("AMB_BIRDS_NATURAL")=="disabled_by_policy")
  assert(probe("SFX_FOOTSTEP_WOOD")=="playing")
  c.g.story.page="探索";R.update(c,.1,"MARKET");D.sleep(.7)
  assert(c.audio.musicBus.volume>.6);R.close(c);return
 end
 require("CombatReel")(mode,dir,root)
end