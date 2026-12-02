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
 local frames={"frame,wall_s"};local nextFrame=0;local filmed={}
 local rectLog={"screen,control,left,top,right,bottom,visual_width,visual_height"}
 local function tick(input)
  g.uiState.auditRects={}
  D.sleep();c:tick(math.min(.1,A.deltaTime),input or neutral(),true)
  local keyFrame=false
  if movie and t.field and t.field.effects then
   for _,kind in ipairs({"slash","spark","jade"}) do
    for _,a in ipairs(t.field.effects.pool[kind] or {}) do
     if not filmed[kind] and a.node.visible and a.t>(kind=="jade" and .24 or .035) then
      filmed[kind]=true;keyFrame=true
     end
    end
   end
  end
  if movie and (keyFrame or A.totalTime>=nextFrame) then
   nextFrame=A.totalTime+.14
   local i=#frames;A:saveScreenshot(("%s/f%05d.tga"):format(dir,i));frames[i+1]=("%d,%.6f"):format(i,A.totalTime)
  end
 end
 local function hold(sec) local endAt=A.totalTime+sec;repeat tick() until A.totalTime>=endAt end
 local function recordRects(name)
  for text,box in pairs(g.uiState.auditRects) do
   rectLog[#rectLog+1]=('%s,"%s",%.1f,%.1f,%.1f,%.1f,%d,%d'):format(name,text:gsub('"','""'):gsub("\n"," "),box[1],box[2],box[3],box[4],A.visualSize.width,A.visualSize.height)
  end
  note(("UI %s %dx%d mode=%s step=%d"):format(name,A.bufferSize.width,A.bufferSize.height,c.h.ui.page,g.story.step))
 end
 local function capture(name)
  hold(movie and 1.15 or .55)
  if not movie then A:saveScreenshot(dir.."/ui-"..name..".tga");D.sleep(.08) end
  recordRects(name)
 end
 local function page(id) c.h.ui:setPage(id);tick() end
 local ok,err=xpcall(function()
  capture("title")
  local s=g.story;s:advanceIntro();s:advanceIntro();s:advanceIntro("");capture("hud-dock")
  if movie then
   local untilTime=A.totalTime+1.55
   repeat local move=neutral();move.right=.55;move.forward=.7;tick(move) until A.totalTime>=untilTime
  end
  local pos=g:target("boat").point;g.map.x,g.map.y=pos[1],pos[2]+1.02;g.map.z=g.map:elevation(g.map.x,g.map.y)
  assert(g:interact());c.lastStory=s;c.played["交谈1"]=true
  capture("dialogue-boatman")
  if not movie then
   for shot=10,12 do
    c:scene(shot,shot);hold(.42)
    A:saveScreenshot(dir.."/boat-shot-"..shot..".tga")
    c.h.dir:finish("composition audit");c:finishScene()
   end
  end
  assert(g:interact())
  for _,key in ipairs({"map","inventory","pause","settings","codex"}) do
   if key=="codex" then g.uiState.screen.codexTab="角色详情" end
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
  local function talkAt(step,tag)
   s.page="探索";s.step=step;s.day=step==14 and 3 or 1
   local id=require("story").nodes[step][2];local p=g:target(id).point
   g.map.x,g.map.y=p[1]+.42,p[2];g.map.z=g.map:elevation(g.map.x,g.map.y)
   c.played["交谈"..step]=true;assert(g:interact())
   if step==5 then
    c:scene(16,17)
    while c.h.dir.active and c.h.dir.i~=17 do tick() end
    capture("dialogue-"..tag)
    while c.h.dir.active do tick() end
   else capture("dialogue-"..tag) end
  end
  talkAt(5,"wang-pei")
  if not movie then talkAt(14,"wang-shugao") end
  s.page="探索"
  local hall=require("registry_data").buildings["ancestral-main"].center
  g.map.x,g.map.y=hall[1],hall[2];g.map.z=g.map:elevation(g.map.x,g.map.y);hold(2)
  assert(c.audio.seen.MUS_THEME_WANG_LOOP=="playing","hall loop")
  s.step,s.day,s.page=13,3,"演练";local b=require("battle").new(3);s.battle=b;tick()
  capture("battle-deploy");assert(t:command("start"))
  local hadBreak,rewound=false,false;local start=A.totalTime
  local caught={}
  while not t.report do
   if b.phase~="交战" then
    if (t.field.effects.jadeTime or 0)>0 then tick()
    else
     if not hadBreak then capture("battle-intermission");hadBreak=true end
     assert(t:command("start"))
    end
   end
   local i=neutral()
   if b.wave==1 then
    if not b.heroMode then i.toggle=true end
    if b.clock<.45 then i.right=.88;i.forward=.47 end
    if b.clock>.55 and b.clock<1.2 then i.drag=true;i.dx=-7;i.dy=2 end
    i.guard=b.clock<4.6;i.strike=b.clock>4.6 and b.hero.cool<=0
   elseif b.wave==2 and not rewound then
    if not b.heroMode then i.toggle=true end
    if b.clock>2.2 then i.jade=true;rewound=true end
   elseif b.heroMode and (t.field.effects.jadeTime or 0)<=0 then i.toggle=true end
   tick(i)
   for _,kind in ipairs({"slash","spark","jade"}) do
    for _,slot in ipairs(t.field.effects.pool[kind] or {}) do
     if slot.node.visible and slot.t>(kind=="jade" and .24 or .035) and not caught[kind] then
      caught[kind]=true;note("native FX "..kind.." wave "..b.wave.." at "..slot.x..","..slot.z)
      if not movie then A:saveScreenshot(dir.."/vfx-"..kind..".tga")
       if kind=="slash" then recordRects("battle-live") end
      end
     end
    end
   end
   assert(A.totalTime-start<130,"battle timeout")
  end
  assert(caught.slash and caught.spark and caught.jade,"missing live effect")
  capture("battle-settle")
  for _,id in ipairs({"MUS_THEME_WANG_LOOP","MUS_THEME_BATTLE_PREP","MUS_THEME_BATTLE_LOW","MUS_THEME_BATTLE_HIGH"}) do assert(c.audio.seen[id]=="playing",id);note("native music "..id) end
 end,debug.traceback)
 D.Content:save(dir.."/rects.csv",table.concat(rectLog,"\n"))
 D.Content:save(dir.."/frames.csv",table.concat(frames,"\n"));c:close()
 if not ok then error(err) end
end