local D=require("Dora")
return function(mode,dir,root,probe)
 local log={};local function note(s)log[#log+1]=s;if dir then D.Content:save(dir.."/chapter.log",table.concat(log,"\n")) end end
 local A=D.App
 local browserTest=mode=="battleBrowserTest" or mode=="battleFilm"
 if mode~="chapter" and mode~="battle" then A.fullScreen=false;A.winSize=mode=="chapterFilm" and D.Size(768,432) or D.Size(1280,720);D.sleep(.25) end
 local slot=D.Path(root,mode=="chapter" and "chapter-player.sav" or browserTest and "battle-browser-test.sav" or mode=="battleTest" and "battle-acceptance.sav" or mode=="battle" and "battle-practice.sav" or "chapter-acceptance.sav")
 local c=require("CamCampaign").new(note,slot)
 local ok,msg=xpcall(function()
  if mode=="battle" or mode=="battleTest" or browserTest then
   local s=c.g.story;s:advanceIntro();s:advanceIntro();s:advanceIntro("")
   s.step,s.day=13,3;local p=require("registry_data").targets.pei.point
   c.g.map.x,c.g.map.y=p[1]+.6,p[2];c.g.map.z=c.g.map:elevation(c.g.map.x,c.g.map.y)
   assert(c.g:interact() and c.g:interact() and s.battle and s.battle.waves==3)
   if mode=="battleTest" then require("BattleExercise")(c,dir,note);return end
  end
  if mode=="villageTest" then require("CamVillageExercise")(c,dir,note);return end
  if mode=="campaignTest" or mode=="chapterFilm" then require("CamCampaignExercise")(c,dir,note,mode=="chapterFilm");return end
  if mode=="continueTest" then assert(c.g:restore() and c.g.story.page=="结尾" and c.g.story.step==15);note("fresh process loaded chapter ending "..c.g.story.name);return end
  local bridge=require("CamBridge").new(root);local battleLink=require("BattleLink").new(root);local nextRead=0
  local K,M=D.Keyboard,D.Mouse
  local frames={"frame,wall_s"};local recording=false
  while not K:isKeyDown("F10") and not (probe and probe.frames and probe.frames>=45) do
   if browserTest then
    if D.Content:exist(dir.."/complete.txt") then break end
    if A.runningTime>145 then error("browser test client timed out") end
   end
   if probe then probe.frames=(probe.frames or 0)+1 end
   D.sleep()
   if A.runningTime>=nextRead then nextRead=A.runningTime+.12;if D.Content:exist(D.Path(root,"ui-events.txt")) then bridge:poll(c.h) end
    if D.Content:exist(D.Path(root,"battle-link.touch")) then battleLink:poll(c.tactics) end
   end
   local function key(s)return K:isKeyDown(s)end
   local function axis(a,b)return (K:isKeyPressed(a) and 1 or 0)-(K:isKeyPressed(b) and 1 or 0) end
   if c.g.story.page=="探索" then
    for _,b in ipairs({{"M","map"},{"B","inventory"},{"T","codex"},{"L","codex"}}) do
     if key(b[1]) then c.h.ui:setPage(c.h.ui.page==b[2] and "hud" or b[2]) end
    end
   end
   c:tick(math.min(.1,A.deltaTime),{drag=M.rightButtonPressed,dx=M.delta.x,dy=M.delta.y,wheel=M.wheel.y,
    left=M.leftButtonPressed,mx=M.position.x,my=M.position.y,
    squad=key("1") and 1 or key("2") and 2 or key("3") and 3 or key("4") and 4,
    zone=key("Z") and 1 or key("X") and 2 or key("C") and 3,
    order=key("G"),start=key("Return"),focus=key("Tab"),right=axis("D","A"),forward=axis("W","S"),reset=key("R"),interact=key("F") or key("E") or key("Return"),
    back=key("Escape"),skip=key("Space"),guide=key("H"),window=key("V"),aid=key("J")},true)
   if mode=="battleFilm" and c.tactics.b then
    local index=#frames
    frames[index+1]=("%d,%.6f"):format(index,A.totalTime)
    A:saveScreenshot(("%s/live%05d.tga"):format(dir,index))
    recording=true
   end
  end
  if recording then D.Content:save(dir.."/wall.csv",table.concat(frames,"\n"));D.sleep(.15) end
 end,debug.traceback)
 c:close();if D.Content:exist(D.Path(root,"battle-link.touch")) then D.Content:save(D.Path(root,"battle-state.json"),'{"active":false}') end;note("chapter camera and scene released")
 if not ok then error(msg) end
end