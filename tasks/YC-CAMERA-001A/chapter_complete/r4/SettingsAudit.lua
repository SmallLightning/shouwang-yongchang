local D=require("Dora")
return function(dir)
 local A=D.App
 A.fullScreen=false;A.winSize=D.Size(1280,720);D.sleep(.6)
 local evidence={};local function note(x) evidence[#evidence+1]=x;D.Content:save(dir.."/settings.log",table.concat(evidence,"\n")) end
 local c=require("CamCampaign").new(note,D.Path(dir,"player.sav"))
 local p=c.g.uiState.settings
 local function frame()
  D.sleep();c:tick(A.deltaTime,{dx=0,dy=0,right=0,forward=0,wheel=0},true)
 end
 c.h.ui:setPage("settings");frame()
 assert(p:request(2));local deadline=A.totalTime+18
 repeat frame() until not p.pending or A.totalTime>deadline
 D.sleep(.4);assert(not p.pending and A.bufferSize.width==1280 and A.bufferSize.height==720,"timeout rollback")
 note("15s real-time timeout restored original 1280x720")
 assert(p:request(2));D.sleep(.5);assert(p:finish(true) and A.bufferSize.width==1920);note("confirmed 1920x1080")
 assert(p:request(1));D.sleep(.5);assert(p:finish(false));D.sleep(.3);assert(A.bufferSize.width==1920,"cancel restore")
 p:volume("music",.41);p:volume("ambient",.52);p:volume("effects",.63)
 local h={chapterHost={h={r={}}},savePath=c.g.savePath}
 local persisted=require("UISettings").new(h)
 assert(persisted.music==.41 and persisted.ambient==.52 and persisted.effects==.63);note("saved/reloaded independent three audio controls")
 local audio=require("ChapterAudioRouter")
 for _,id in ipairs({"MUS_THEME_WANG","MUS_THEME_WANG_LOOP","MUS_THEME_BATTLE","MUS_THEME_BATTLE_PREP","MUS_THEME_BATTLE_LOW","MUS_THEME_BATTLE_HIGH"}) do
  assert(audio.dispatch(c,id)=="playing",id);D.sleep(.15);note("native approved theme "..id)
 end
 assert(audio.dispatch(c,"AMB_BIRDS_NATURAL")=="disabled_by_policy");note("bird silent")
 c:close()
end