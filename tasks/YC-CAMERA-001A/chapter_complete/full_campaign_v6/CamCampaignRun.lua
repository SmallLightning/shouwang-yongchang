local D=require("Dora")
return function(mode,dir,root,probe,launchOptions)
 local options=launchOptions or require("LaunchOptions");local YC_INPUT_PROBE=options.input
 local entry=mode
 if mode=="campaign" or mode:match("^chapter[1-4]$") or mode=="epilogue" or mode=="homestead" then mode="chapter" end
 local log={};local lastFlush=-1
 local function flush()
  if dir then D.Content:save(dir.."/chapter.log",table.concat(log,"\n")) end
  lastFlush=D.App.runningTime
 end
 local function note(s)
  log[#log+1]=s
  if D.App.runningTime-lastFlush>=2 then flush() end
 end
 local A=D.App
 if mode=="chapter" or mode=="battle" then
  if not options.keepWindow then
   local w=options.width
   local m=require("DesktopMetrics")
   A.fullScreen=(m.width==w and m.height==w*9/16)
   if not A.fullScreen then
    if w>m.workWidth-16 or w*9/16>m.workHeight-42 then w=1280 end
    A.winSize=D.Size(w,w*9/16)
   end
  end
  D.sleep(.35)
  D.Content:save(dir.."/window-ready.txt",tostring(A.bufferSize.width)..","..A.bufferSize.height)
 end
 local sizes={auditHD={1280,720},auditFHD={1920,1080},auditQHD={2560,1440}}
 local browserTest=mode=="battleBrowserTest" or mode=="battleFilm"
 if mode~="chapter" and mode~="battle" then A.fullScreen=false;A.winSize=mode=="chapterFilm" and D.Size(768,432) or D.Size(1280,720);D.sleep(.25) end
 local quality=sizes[mode:gsub("^qualityUi","audit"):gsub("^quality","audit")]
 if mode=="qualityRepeatFHD" then quality=sizes.auditFHD end
 if mode=="qualityReel" then A.winSize=D.Size(1280,720);D.sleep(.25) end
 if quality then A.winSize=D.Size(table.unpack(quality));D.sleep(.45) end
 if sizes[mode] then A.winSize=D.Size(table.unpack(sizes[mode]));D.sleep(.45) end
 local slot=D.Path(root,mode=="chapter" and "campaign-v6-autosave.sav" or browserTest and "battle-browser-test.sav" or mode=="battleTest" and "battle-acceptance.sav" or mode=="battle" and "battle-practice.sav" or (mode=="campaignTest" or mode=="chapterFilm" or mode=="continueTest") and "chapter-acceptance.sav" or (mode.."-test.sav"))
 if YC_INPUT_PROBE then slot=D.Path(dir,"operator-check.sav") end
 local create=require("CamCampaign").new
 local c
 if mode=="chapter" or mode=="battle" then
  c=require("CampaignStartup").build(create,note,slot)
 else
  c=create(note,slot)
 end
 c.audioReview=options.audioReview
 if (mode=="chapter" or mode=="battle") and not probe and not YC_INPUT_PROBE and not options.skipFirstDisplay then
  c.g.uiState.settings:beginDisplay()
 end
 local pointer=require("ActionMouse")
 local focusNode=D.Node();D.Director.ui:addChild(focusNode)
 focusNode:gslot("AppEvent",function(e)
  if e=="WindowFocusLost" or e=="WindowHidden" or e=="WindowMinimized" then
   c.h.ui:focus(false);D.Mouse.relativeMode=false;c.mouseLocked=false
   if not probe and not YC_INPUT_PROBE and not browserTest then
    c.windowPaused=true
    if c.audio then
     c.audio.musicBus:fadeVolume(.12,0);c.audio.bedBus:fadeVolume(.12,0);c.audio.fxBus:fadeVolume(.12,0)
    end
   end
  elseif e=="WindowFocusGained" or e=="WindowExposed" or e=="WindowRestored" then
   c.h.ui:focus(true)
   if c.windowPaused then
    c.windowPaused=false
    if c.audio then
     c.audio.musicLevel=nil;c.audio.bedLevel=nil;c.audio.fxLevel=nil
    end
   end
  end
 end)
 local ok,msg=xpcall(function()
  if entry:match("^chapter[1-4]$") or entry=="epilogue" or entry=="homestead" then c:selectChapter(entry) end
  if mode=="battle" or mode=="battleTest" or browserTest then
   local s=c.g.story;s:advanceIntro();s:advanceIntro();s:advanceIntro("")
   s.step,s.day=13,3;local p=c.g:target("pei").point
   c.g.map.x,c.g.map.y=p[1]+.6,p[2];c.g.map.z=c.g.map:elevation(c.g.map.x,c.g.map.y)
   assert(c.g:interact() and c.g:interact() and s.battle and s.battle.waves==3)
   if mode=="battle" then c.tactics:begin(s.battle) end
   if mode=="battleTest" then require("BattleExercise")(c,dir,note);return end
  end
  if mode:find("^qualityUi") then require("QualityUI")(c,dir,note,quality);return end
  if mode=="qualityReel" then require("QualityReel")(c,dir,note);return end
  if mode:find("^quality") then require("QualityPerf")(c,dir,note,quality);return end
  if mode=="interiors" then require("ChapterInteriors")(c,dir,note);return end
  if mode=="introLive" then require("IntroLive")(c,dir,note);return end
  if sizes[mode] or mode=="branchTest" then require("ChapterAudit")(c,dir,note,sizes[mode]);return end
  if mode=="villageTest" then require("CamVillageExercise")(c,dir,note);return end
  if mode=="campaignTest" or mode=="chapterFilm" then require("CamCampaignExercise")(c,dir,note,mode=="chapterFilm");return end
  if mode=="continueTest" then assert(c.g:restore() and c.g.story.page=="结尾" and c.g.story.step==15);assert(c.g.story.optional.r8Guide,"tutorial flag missing in saved ending");note("fresh process loaded chapter ending "..c.g.story.name.." and guide flag");return end
  if mode=="chapterUITest" then
   local s=c.g.story;s:advanceIntro();s:advanceIntro();s:advanceIntro("联调");c.g:save()
  end
  local bridge=require("CamBridge").new(root);local battleLink=require("BattleLink").new(root);local nextRead=0
  local K,M=D.Keyboard,D.Mouse
  local wasLeft=false;local frames={"frame,wall_s"};local recording=false;local captureDue=0
  while not c.exitRequested and not K:isKeyDown("F10") and not (probe and probe.frames and probe.frames>=45) do
   if browserTest or mode=="chapterUITest" then
    if D.Content:exist(dir.."/complete.txt") then break end
    if A.runningTime>145 then error("browser test client timed out") end
   end
   if probe then probe.frames=(probe.frames or 0)+1 end
   D.sleep()
   if A.runningTime>=nextRead then nextRead=A.runningTime+.12;if D.Content:exist(D.Path(root,"ui-events.txt")) then bridge:poll(c.h) end
    if D.Content:exist(D.Path(root,"battle-link.touch")) then battleLink:poll(c.tactics) end
   end
   if YC_INPUT_PROBE then
    c.g.uiState.auditRects={}
    if D.Content:exist(dir.."/pointer-xy") then
     local a,b=(D.Content:load(dir.."/pointer-xy") or ""):match("^(%d+) (%d+)$")
     if a then c.probeX,c.probeY=tonumber(a),tonumber(b) end
     D.Content:remove(dir.."/pointer-xy")
    end
    require("BackgroundPointer").sample(c.g.uiState,c.probeX,c.probeY,M.leftButtonPressed)
    if D.Content:exist(dir.."/quit") then break end
    if D.Content:exist(dir.."/capture") then local id=(D.Content:load(dir.."/capture") or ""):match("^([%w_-]+)");D.Content:remove(dir.."/capture");if id then A:saveScreenshot(dir.."/"..id..".tga") end end
   end
   if c.windowPaused then
    c.panel(0,{})
    goto continue_loop
   end
   local function key(s)return K:isKeyDown(s)end
   local function axis(a,b)return (K:isKeyPressed(a) and 1 or 0)-(K:isKeyPressed(b) and 1 or 0) end
   if not c.tactics.b and c.g.story.page=="探索" and not c.calendar.active and not c.h.dir.active and not c.g.uiState.modal and not c.homeMenu then
    for _,b in ipairs({{"M","map"},{"B","inventory"},{"T","codex"},{"L","codex"},{"P","pause"}}) do
     if key(b[1]) and not (c.h.ui.page=="hud" and (b[1]=="B" and c.spotKey=="explore2" or b[1]=="M" and c.spotKey=="explore3")) and (c.h.ui.page=="hud" or c.h.ui.page==b[2]) and not c.menu then c.h.ui:setPage(c.h.ui.page==b[2] and "hud" or b[2]) end
    end
   end
   if YC_INPUT_PROBE and (wasLeft~=M.leftButtonPressed or M.position.x~=c.lastMX or M.position.y~=c.lastMY) then
    local im=require("ImGui").GetMousePos()
    note(("pointer SDL %s %.1f %.1f ImGui %.1f %.1f"):format(tostring(M.leftButtonPressed),M.position.x,M.position.y,im.x,im.y))
    c.lastMX,c.lastMY=M.position.x,M.position.y
   end
   local shiftHeld=K:isKeyPressed("LShift") or K:isKeyPressed("RShift")
   local shiftPressed=key("LShift") or key("RShift") or shiftHeld and not c.previousShift
   c.previousShift=shiftHeld
   local spaceHeld=K:isKeyPressed("Space")
   local spacePressed=key("Space") or spaceHeld and not c.previousSpace
   c.previousSpace=spaceHeld
   if YC_INPUT_PROBE and shiftPressed then note("native keyboard LShift edge") end
   local clicked=M.leftButtonPressed and not wasLeft;wasLeft=M.leftButtonPressed
   local alt=K:isKeyPressed("LAlt") or K:isKeyPressed("RAlt")
   local locked,changed=pointer.update(c,alt)
   local heroFight=c.tactics.b and c.tactics.b.heroMode and c.tactics.b.phase=="交战"
   c:tick(math.min(.1,A.deltaTime),{lockedLook=locked,freeCursor=alt,drag=locked or not pointer.follow(c) and M.rightButtonPressed,dx=changed and 0 or M.delta.x,dy=changed and 0 or M.delta.y,wheel=M.wheel.y,
    bag=key("B"),atlas=key("M"),rally=key("Q"),rotateBuild=key("R"),left=M.leftButtonPressed,mx=M.position.x,my=M.position.y,
    squad=key("1") and 1 or key("2") and 2 or key("3") and 3 or key("4") and 4 or key("5") and 5 or key("6") and 6,
    zone=key("Z") and 1 or key("X") and 2 or key("C") and 3,
    run=shiftHeld,cycle=key("Tab"),fold=key("M") or key("Tab"),home=key("Home") or key("F1"),jump=spacePressed,order=key("G"),start=key("Return"),focus=false,right=axis("D","A"),forward=axis("W","S"),skillDash=heroFight and key("E"),skillWhirl=heroFight and key("R"),reset=not heroFight and key("R"),interact=key("F") or not heroFight and key("E") or key("Return"),
    memoryExit=key("F8"),decor=key("U"),toggle=key("V"),exploreSwing=locked and not heroFight and not changed and clicked,strike=key("J") or locked and heroFight and not changed and clicked,guard=K:isKeyPressed("K") or locked and heroFight and not changed and M.rightButtonPressed,roll=shiftPressed,jade=key("Y"),back=key("Escape"),skip=key("Space"),guide=key("H"),window=key("V"),aid=key("J")},true)
   pointer.update(c,alt)
   if YC_INPUT_PROBE and (not c.probeTime or A.runningTime>c.probeTime) then
    c.probeTime=A.runningTime+.15
    local rows={("state|%s|%s|%s|%s|%s|%s|%s"):format(c.g.story.page,c.tactics.b and c.tactics.b.phase or "-",tostring(c.tactics.folded),tostring(c.h.ui.page),tostring(c.g.story.optional.spotSkip),tostring(c.air),tostring(c.spotKey))}
    for id,r in pairs(c.g.uiState.auditRects or {}) do rows[#rows+1]=id:gsub("\n"," ").."|"..table.concat(r,"|") end
    D.Content:save(dir.."/controls.txt",table.concat(rows,"\n"))
   end
   if mode=="battleFilm" and c.tactics.b and A.runningTime>=captureDue then
    captureDue=A.runningTime+.11
    local index=#frames
    frames[index+1]=("%d,%.6f"):format(index,A.totalTime)
    A:saveScreenshot(("%s/live%05d.tga"):format(dir,index))
    recording=true
   end
   ::continue_loop::
  end
  if recording then D.Content:save(dir.."/wall.csv",table.concat(frames,"\n"));D.sleep(.15) end
 end,debug.traceback)
 focusNode:removeFromParent();D.Mouse.relativeMode=false;c:close();if D.Content:exist(D.Path(root,"battle-link.touch")) then D.Content:save(D.Path(root,"battle-state.json"),'{"active":false}') end;note("chapter camera and scene released");flush()
 if not ok then error(msg) end
end
