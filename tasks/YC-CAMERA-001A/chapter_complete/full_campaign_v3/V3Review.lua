local D=require("Dora")
return function(mode,path,root)
 local a=D.App;local film=mode=="v3Film";local w=mode=="v3QHD" and 2560 or film and 1280 or 1920
 a.fullScreen=w==2560;if not a.fullScreen then a.winSize=D.Size(w,w*9/16) end;D.sleep(.7)
 local lines={};local function note(m) lines[#lines+1]=m;D.Content:save(path.."/test.log",table.concat(lines,"\n")) end
 local c=require("CamCampaign").new(note,D.Path(path,"test.sav"));local g=c.g
 local times={"frame,wall_s"};local due=0
 local function frame(i)
  D.sleep();g.uiState.auditActions={};g.uiState.auditRects={}
  c:tick(a.deltaTime,i or {right=0,forward=0,dx=0,dy=0,wheel=0},true)
  if c.reviewPose then c.h.r:look(c.reviewPose) end
  if film and a.totalTime>=due then due=a.totalTime+1/15;local n=#times;times[n+1]=("%d,%.6f"):format(n,a.totalTime);a:saveScreenshot(("%s/f%05d.tga"):format(path,n)) end
 end
 local function hold(t)local endAt=a.totalTime+t;repeat frame() until a.totalTime>=endAt end
 local filmHolds={["ui-pause-confirm-fixed"]=1.6,["ui-map-fixed"]=1.6,["world-horizon-manned-boat"]=2.1,["fort-walkway"]=1.6,["homestead-teapot-build"]=2.2,["homestead-cooking-qte"]=2,["story-branch"]=2,["story-paper-dispatch-echo"]=2,["command-hero-route"]=1.65,["siege-boss-rally"]=1.8}
 local function shot(n)hold(.45);a:saveScreenshot(path.."/"..n..".tga");hold(film and filmHolds[n] or .1) end
 if mode=="v3Rules" then require("V3Pointer")(c,frame,hold,note);c:close();return end
 c:selectChapter("chapter4");c.calendar.active=false;c.calendar.root.visible=false;c.calendarDay=8;c.calendarStory=g.story
 c.h.ui:setPage("pause");hold(.36);assert(g.uiState.auditActions["读取最近存档"])();shot("ui-pause-confirm-fixed")
 g.uiState.screen.confirm=nil;g.uiState.modal=nil;c.h.ui:setPage("map");g.uiState.mapDest="market";shot("ui-map-fixed")
 c.h.ui:setPage("hud")
 if mode~="v3Before" then require("V3Cases")(c,frame,hold,shot,note,mode,path) end
 if film then D.Content:save(path.."/frames.csv",table.concat(times,"\n")) end;c:close()
end