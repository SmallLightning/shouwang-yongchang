local D=require("Dora")
local A=D.App
local function neutral() return {dx=0,dy=0,right=0,forward=0,wheel=0} end
return function(mode,dir,root)
 local movie=mode=="reviewFilm"
 local width=({reviewHD=1280,reviewFHD=1920,reviewQHD=2560,reviewFilm=1280})[mode]
 A.fullScreen=width==2560
 if not A.fullScreen then A.winSize=D.Size(width,width*9/16) end
 D.sleep(.7)
 assert(A.bufferSize.width==width and A.bufferSize.height==width*9/16,"framebuffer "..A.bufferSize.width)
 local lines={}
 local function note(s) lines[#lines+1]=s;D.Content:save(dir.."/chapter.log",table.concat(lines,"\n")) end
 local c=require("CamCampaign").new(note,D.Path(dir,"test.sav"))
 local g,t=c.g,c.tactics
 local frames={"frame,wall_s"};local nextFrame=0
 local rectLog={"screen,control,left,top,right,bottom,visual_width,visual_height"}
 local function tick(input)
  g.uiState.auditRects={}
  D.sleep();c:tick(math.min(.1,A.deltaTime),input or neutral(),true)
  if movie and A.totalTime>=nextFrame then
   nextFrame=A.totalTime+.14
   local i=#frames;A:saveScreenshot(("%s/f%05d.tga"):format(dir,i));frames[i+1]=("%d,%.6f"):format(i,A.totalTime)
  end
 end
 local function hold(sec) local endAt=A.totalTime+sec;repeat tick() until A.totalTime>=endAt end
 local function capture(name)
  hold(movie and 1.15 or .55)
  if not movie then A:saveScreenshot(dir.."/ui-"..name..".tga");D.sleep(.08) end
  for text,box in pairs(g.uiState.auditRects) do
   rectLog[#rectLog+1]=('%s,"%s",%.1f,%.1f,%.1f,%.1f,%d,%d'):format(name,text:gsub('"','""'):gsub("\n"," "),box[1],box[2],box[3],box[4],A.visualSize.width,A.visualSize.height)
  end
  note(("UI %s %dx%d mode=%s step=%d"):format(name,A.bufferSize.width,A.bufferSize.height,c.h.ui.page,g.story.step))
 end
 local function page(id) c.h.ui:setPage(id);tick() end
 local ok,err=xpcall(function()
  capture("title")
  local s=g.story;s:advanceIntro();s:advanceIntro();s:advanceIntro("");capture("hud-dock")
  local pos=g:target("boat").point;g.map.x,g.map.y=pos[1]+.4,pos[2];g.map.z=g.map:elevation(g.map.x,g.map.y)
  assert(g:interact());c.lastStory=s;c.played["交谈1"]=true
  capture("dialogue-boatman");assert(g:interact())
  for _,key in ipairs({"map","inventory","pause","settings","codex"}) do
   page(key)
   local x,z,step,time=g.map.x,g.map.y,s.step,g.ticks
   local i=neutral();i.forward=1;i.right=1;i.drag=true;i.dx=75;i.interact=true;i.inspect=true
   tick(i);assert(x==g.map.x and z==g.map.y and step==s.step and time==g.ticks,"focus leakage "..key)
   capture(key)
   if key=="settings" then
    local v=g.uiState.settings;g.uiState.screen.setTab="声音设置"
    v:volume("music",.46);v:volume("ambient",.38);v:volume("effects",.57)
    hold(.75);assert(math.abs(c.audio.musicBus.volume-.7*.46)<.02 and math.abs(c.audio.bedBus.volume-.53*.38)<.025 and math.abs(c.audio.fxBus.volume-.66*.57)<.02,"bus gains")
    note("three bus gains real "..c.audio.musicBus.volume.." "..c.audio.bedBus.volume.." "..c.audio.fxBus.volume)
    capture("settings-audio")
    for _,k in ipairs({"music","ambient","effects"}) do v:volume(k,1) end
   end
   page("hud")
  end
  local hall=require("registry_data").buildings["ancestral-main"].center
  g.map.x,g.map.y=hall[1],hall[2];g.map.z=g.map:elevation(g.map.x,g.map.y);hold(2)
  assert(c.audio.seen.MUS_THEME_WANG_LOOP=="playing","hall loop")
  s.step,s.day,s.page=13,3,"演练";local b=require("battle").new(3);s.battle=b;tick()
  capture("battle-deploy");assert(t:command("start"))
  local i=neutral();i.toggle=true;tick(i);capture("battle-live")
  local hadBreak=false;local start=A.totalTime
  while not t.report do
   if b.phase~="交战" then
    if not hadBreak then capture("battle-intermission");hadBreak=true end
    assert(t:command("start"))
   end
   tick()
   assert(A.totalTime-start<120,"battle timeout")
  end
  capture("battle-settle")
  for _,id in ipairs({"MUS_THEME_WANG_LOOP","MUS_THEME_BATTLE_PREP","MUS_THEME_BATTLE_LOW","MUS_THEME_BATTLE_HIGH"}) do assert(c.audio.seen[id]=="playing",id);note("native music "..id) end
 end,debug.traceback)
 D.Content:save(dir.."/rects.csv",table.concat(rectLog,"\n"))
 D.Content:save(dir.."/frames.csv",table.concat(frames,"\n"));c:close()
 if not ok then error(err) end
end