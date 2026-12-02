local D=require("Dora")
local A=D.App
local function idle()return {dx=0,dy=0,right=0,forward=0,wheel=0} end
return function(mode,dir)
 local film=mode=="reviewFilm";local contactOnly=mode:match("^reviewContact");local width=mode:match("QHD$") and 2560 or film and 1280 or 1920
 A.fullScreen=width==2560;if not A.fullScreen then A.winSize=D.Size(width,width*9/16) end
 D.sleep(.8);assert(A.bufferSize.width==width and A.bufferSize.height==width*9/16,"framebuffer")
 local logs={};local function note(s)logs[#logs+1]=s;D.Content:save(dir.."/review.log",table.concat(logs,"\n")) end
 local c=require("CamCampaign").new(note,D.Path(dir,"isolated.sav"));local g=c.g
 local frames={"frame,wall_s"};local perf={"view,wall_ms,draw_calls,enemies,allies"};local due=0;local capture=true;local measuring;local lastWall=A.totalTime
 local function tick(q)
  D.sleep();local now=A.totalTime;local elapsed=now-lastWall;lastWall=now;g.uiState.auditRects={};g.uiState.auditActions={};c:tick(math.min(.10,A.deltaTime),q or idle(),true)
  if film and capture and now>=due then due=now+1/15;local n=#frames;frames[n+1]=("%d,%.6f"):format(n,now);A:saveScreenshot(("%s/f%05d.tga"):format(dir,n)) end
  if measuring then local b=c.tactics.b;local enemies=0;for _,e in ipairs(b.enemies) do if e.hp>0 then enemies=enemies+1 end end
   perf[#perf+1]=("%s,%.5f,%d,%d,%d"):format(measuring,elapsed*1000,D.Director.entry.stats.drawCalls,enemies,#b.allies)
  end
 end
 local function hold(t)local deadline=A.totalTime+t;repeat tick() until A.totalTime>=deadline end
 local function shot(id)if not film then A:saveScreenshot(dir.."/"..id..".tga") end;note("native "..id.." "..width.."x"..A.bufferSize.height);hold(.25) end
 local function key(k)local q=idle();q[k]=true;tick(q) end
 local function button(k)assert(g.uiState.auditActions[k],"missing "..k)() end
 local function launch(ch,step)
  c:selectChapter(ch);local s=g.story
  key("skip");s.step=step;s.day=require("story").nodes[step][1];c.calendarDay=s.day;c.calendarStory=s
  g.uiState.titleConfirm=nil;return s
 end
 local function movie(ch,step)
  local s=launch(ch,step);assert(s:act(require("story").nodes[step][2]));assert(s:finishTalk());tick();assert(s.page=="纪事");return s
 end
 local ok,err=xpcall(function()
  local s,t,b
  if not contactOnly then
  hold(.35);button("章节选择");hold(.4);shot("ui-chapter-select")
  s=launch("chapter4",29);assert(s:act("uncle"));assert(s:finishTalk());tick();t=c.tactics;b=t.b
  t:command("guideSkip");key("fold");hold(.45)
  local function pointer(o)
   local x=o.screenX*D.App.visualSize.width/D.View.size.width;local y=o.screenY*D.App.visualSize.height/D.View.size.height
   t:pointer({left=false,mx=x,my=y},true);t:pointer({left=true,mx=x,my=y},true);t:pointer({left=false,mx=x,my=y},true)
  end
  t:command("overview");hold(.55);pointer(t.field.squads[4]);assert(b.selected==4)
  local z=t.field.zones[1];pointer(z);assert(b.orders==1 and b.units[4].eta>0 and t.folded)
  local path=b.units[4].path.points;local a,n=path[1],path[2];t.tx,t.tz=(a[1]+n[1])*.5,(a[2]+n[2])*.5;t.tdist=24;t.tpitch=.96;t.tyaw=-1.0;hold(.8);assert(t.field.routes[4]);shot("battle-3d-direct-deploy")
  button("开始本波 [Enter]");tick();assert(b.phase=="交战");note("3D pointer selected squad + direct order while folded + real ETA + start PASS")
  -- These review cuts visit existing chapter entries. The uninterrupted playable path is tested separately.
  c:title();movie("chapter2",19);hold(4.7);shot("ch2-sacrifice");key("skip")
  movie("chapter3",21);hold(2);shot("ch3-fortress-building");key("skip")
  movie("chapter3",26);hold(1.1);shot("ch3-raised-wall");hold(2.4);shot("ch4-watergate-closure");key("skip")
  movie("chapter4",27);hold(.85);shot("ch4-fortress-panorama");key("skip")
  end
  s=launch("chapter4",29);assert(s:act("uncle"));assert(s:finishTalk());tick();t=c.tactics;b=t.b
  capture=false
  for w=1,2 do assert(t:command("start"));while b.phase=="交战" do c:tick(.08,idle(),false) end end
  assert(b.wave==3 and t:command("start"))
  while b.clock<5 do c:tick(.05,idle(),false) end
  capture=true
  -- Choose a living pair from the game state, so a depleted gate cannot become an empty hero shot.
  local best,defender,attacker=math.huge
  for _,e in ipairs(b.enemies) do if e.hp>0 then for _,a in ipairs(b.allies) do if a.hp>0 and b.units[a.squad].zone==e.zone then
   local cost=(a.x-e.x)^2+(a.z-e.z)^2+(e.zone==3 and 3 or 0)
   if cost<best then best,defender,attacker=cost,a,e end
  end end end end
  assert(attacker,"no live encounter")
  t:command("squad",defender.squad);t.tx,t.tz=(defender.x+attacker.x)/2,(defender.z+attacker.z)/2
  t.tdist=10;t.tpitch=.72;t.tyaw=math.atan(attacker.x-defender.x,attacker.z-defender.z)+.7
  note(("active contact zone=%d friendly=(%.2f,%.2f) hostile=(%.2f,%.2f)"):format(attacker.zone,defender.x,defender.z,attacker.x,attacker.z))
  hold(.75);shot("ch4-fortress-siege")
  if mode:match("FHD$") then
   for _,v in ipairs({"low","high"}) do
    t.tdist=v=="low" and 12 or 53;t.tpitch=v=="low" and .44 or .92;hold(.65);measuring=v;hold(4);measuring=nil
   end
  end
  if contactOnly then note("siege visual audit complete");return end
  c:title();movie("chapter4",31)
  while c.filmTime and c.filmTime<12.7 do tick() end
  shot("ch4-tanghe-folk-animation");while c.filmTime and c.filmTime<17.3 do tick() end;shot("ch4-folk-banquet");while g.story.film=="folk" do tick() end
  assert(g.story.optional.folk);note("folk native playback ended naturally and unlocked codex")
  if c.calendar.active then key("skip") end
  local limit=A.totalTime+10;while g.story.film~="modern" do tick();assert(A.totalTime<limit) end
  hold(3.5);shot("epilogue-modern");while g.story.page~="结尾" do tick() end
  hold(.4);shot("campaign-chronicle");hold(.7);capture=false
  button("翻阅致谢");hold(6.5);assert(g.story.page=="声明","credits did not return to cover");note("native review complete; credits -> title")
 end,debug.traceback)
 D.Content:save(dir.."/frames.csv",table.concat(frames,"\n"));D.Content:save(dir.."/frametimes.csv",table.concat(perf,"\n"))
 c:close();if not ok then error(err) end
end
