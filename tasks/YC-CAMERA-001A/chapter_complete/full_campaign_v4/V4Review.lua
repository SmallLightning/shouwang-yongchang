local D=require("Dora")
return function(mode,path)
 if mode=="v4Perf" then return require("SiegeBenchmark")(path) end
 local a=D.App
 a.fullScreen=mode:match("QHD$")~=nil;if not a.fullScreen then a.winSize=D.Size(mode=="v4Film" and 1280 or 1920,mode=="v4Film" and 720 or 1080) end
 D.sleep(.7)
 if mode=="v4WarmProbe" then
  local w=D.EffekNode();local h=w:play("effects/fx_combo_heavy.efk",D.Vec2.zero,0);w:stop(h);D.sleep(.1);w:removeFromParent()
 end
 local notes={};local function log(m)notes[#notes+1]=m;D.Content:save(path.."/test.log",table.concat(notes,"\n"))end
 local c=require("CamCampaign").new(log,D.Path(path,"test.sav"));c:selectChapter("chapter4")
 c.calendar.active=false;c.calendar.root.visible=false;c.calendarDay=8;c.calendarStory=c.g.story
 local fx=c.fx;local map=c.g.map
 local x,z=145.4,26.2;local y=map:elevation(x,z)+2.2
 c.h.r:look({x+1,y+1.1,z+4,x,y,z})
 local ids={"combo_heavy","perfect_dodge","rally_horn","oil_fire","boss_break","cook_golden"}
 local film=mode=="v4Film";local frames={"frame,wall_s"};local due=0
 local playing=false
 local function frame(i)
  D.sleep()
  if playing then c.g.uiState.auditActions={};c.g.uiState.auditRects={};c:tick(a.deltaTime,i or {right=0,forward=0,dx=0,dy=0,wheel=0},true);if c.reviewPose then c.h.r:look(c.reviewPose) end end
  if film and a.totalTime>=due then due=a.totalTime+1/15;local n=#frames;frames[n+1]=("%d,%.6f"):format(n,a.totalTime);a:saveScreenshot(("%s/f%05d.tga"):format(path,n)) end
 end
 local function hold(t)local target=a.totalTime+t;repeat frame() until a.totalTime>=target end
 local function shot(n)a:saveScreenshot(path.."/"..n..".tga");frame() end
 if mode:match("^v4Siege") then
  playing=true;local s=c.g.story;s.step=29;s.day=8;c.calendarDay=8
  frame({skip=true});assert(s:act("uncle") and s:finishTalk());frame()
  local t,b=c.tactics,s.battle;t:command("guideSkip")
  local q={right=0,forward=0,dx=0,dy=0,wheel=0}
  for w=1,2 do assert(t:command("start"));while b.phase=="交战" do c:tick(.08,q,false) end end
  t.zone=1;assert(t:command("apparatus","pot"));assert(t:command("start"));b.spirit=100
  local p=b.devices[1].pot;local py=c.g.map:elevation(p.x,p.z)+.65
  c.reviewPose={p.x+3.8,py+4.5,p.z-4.6,p.x,py,p.z};hold(.6)
  log(("world oil trigger %.3f %.3f %.3f | wave %d"):format(p.x,py,p.z,b.wave))
  shot("charged-before");assert(t:command("release"));assert(c.fx.counts.oil_fire)
  for i=1,16 do frame();if i==4 or i==8 or i==12 or i==16 then shot("charged-"..i) end end
  log("PASS native pot release at full spirit");c:close();return
 end
 if mode=="v4UiProbe" or mode=="v4WarmProbe" then
  playing=true;c.h.ui:setPage("hud");hold(.3);c:openEstate("paper",30);hold(.8);shot("pre")
  fx:play("rally_horn",x,y,z);hold(.18);shot("during");hold(1.5);shot("post")
  log("PASS probe with paper");c:close();return
 end
 D.Director.ui.visible=false
 hold(1.4);shot("off")
 for _,id in ipairs(ids) do
  local handle=assert(fx:play(id,x,y,z),"play failed "..id)
  hold(.14);shot(id);hold(1.4)
  log(("effect %s handle=%d remaining=%d end_events=%d"):format(id,handle,fx.live,fx.ended))
  assert(fx.live==0,"effect failed to end "..id)
 end
 shot("after");if mode=="v4Probe" then c:close();return end
 D.Director.ui.visible=true
 local initial={};for id,value in pairs(fx.counts) do initial[id]=value end
 playing=true
 local function sceneShot(n)hold(.45);shot(n);hold(film and 1.1 or .1) end
 c.h.ui:setPage("hud")
 require("V3Cases")(c,frame,hold,sceneShot,log,mode,path)
 for _,id in ipairs(ids) do log("gameplay "..id.." plays="..((fx.counts[id] or 0)-(initial[id] or 0))) end
 if not film then
  c:selectChapter("chapter4");local story=c.g.story;story.step=29;story.day=8;c.calendarDay=8
  frame({skip=true});assert(story:act("uncle") and story:finishTalk());frame()
  local battle=story.battle;assert(c.tactics:command("start"))
  local n=fx.counts.perfect_dodge or 0;assert(require("CombatPeople").rewind(battle))
  assert(battle.phase=="部署" and battle.rewound==battle.wave and fx.counts.perfect_dodge==n+1)
  log("PASS wave rewind restored deployment and emitted native jade ring once")
  fx:clear();hold(.3);assert(fx.live==0)
  for n=1,10 do assert(fx:play("cook_golden",x,y,z)) end
  assert(not fx:play("oil_fire",x,y,z,true));assert(not fx:play("boss_break",x,y,z))
  fx:clear();hold(.3);assert(fx.live==0 and #fx.slots<=10)
  log("PASS ten slots, overflow rejected, explicit simultaneous stop drained all handles")
 end
 if film then D.Content:save(path.."/frames.csv",table.concat(frames,"\n")) end
 c:close()
end