local D=require("Dora")
return function(dir,root)
 local lines={};local function note(s)lines[#lines+1]=s;D.Content:save(dir.."/chapter.log",table.concat(lines,"\n")) end
 local c=require("CamCampaign").new(note,D.Path(root,"ui-cue-test.sav"))
 local s=c.g.story;s:advanceIntro();s:advanceIntro();s:advanceIntro("试听")
 local function frame(back)
  D.sleep();c:tick(.016,{right=0,forward=0,wheel=0,dx=0,dy=0,back=back},false)
 end
 c.h.ui:setPage("map");frame(false);frame(true)
 assert(c.audio.seen.UI_CANCEL=="playing","cancel did not play")
 c.h.ui:setPage("hud");s.battle=require("battle").new(3);s.page="演练";frame(false)
 assert(not c.tactics:command("move") and s.battle.orders==2,"rejected same-zone move")
 assert(c.audio.seen.UI_ERROR=="playing","error did not play")
 note("map/cancel and rejected order entered native game handlers; two orders retained")
 c:close()
end