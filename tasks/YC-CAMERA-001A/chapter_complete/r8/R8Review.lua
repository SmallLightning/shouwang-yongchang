local D=require("Dora")
local A=D.App
local function neutral()return {dx=0,dy=0,wheel=0,right=0,forward=0} end
return function(mode,dir)
 local film=mode=="reviewFilm";local width=({reviewFHD=1920,reviewHD=1280,reviewQHD=2560,reviewFilm=1280})[mode]
 A.fullScreen=width==2560;if not A.fullScreen then A.winSize=D.Size(width,width*9/16) end;if film then A.winPosition=D.Vec2(80,80) end;D.sleep(.72)
 assert(A.bufferSize.width==width and A.bufferSize.height==width*9/16)
 local log={};local function note(v) log[#log+1]=v;D.Content:save(dir.."/chapter.log",table.concat(log,"\n")) end
 local c=require("CamCampaign").new(note,D.Path(dir,"test.sav"));local g=c.g;local s=g.story
 local frames={"frame,wall_s"};local due=0;local record=false
 local siegePerf={"shot,wall_ms,draw_calls"};local lastTime=A.totalTime
 local metrics={"screen,label,x,y,w,h,font_design,font_device,framebuffer"}
 local function tick(q)
  D.sleep();g.uiState.auditRects={};g.uiState.auditActions={};c:tick(math.min(.1,A.deltaTime),q or neutral(),true)
  local wall=A.totalTime;local ms=1000*(wall-lastTime);lastTime=wall
  if not film and c.h.dir.active and c.h.dir.i<=5 and c.h.dir.elapsed>.30 then
   siegePerf[#siegePerf+1]=("%d,%.4f,%d"):format(c.h.dir.i,ms,D.Director.entry.stats.drawCalls)
  end
  local b=c.tactics and c.tactics.b
  local impactBurst=b and b.hero.action=="Attack01" and b.hero.actionAge>.32 and b.hero.actionAge<.74 and b.clock<8
  if record and film and (A.totalTime>=due or impactBurst) then
   due=A.totalTime+1/24;local n=#frames;A:saveScreenshot(("%s/f%05d.tga"):format(dir,n));frames[n+1]=("%d,%.6f"):format(n,A.totalTime)
  end
 end
 local function hold(sec,q)local untilTime=A.totalTime+sec;repeat tick(q) until A.totalTime>=untilTime end
 local function shot(name)
  if not film then A:saveScreenshot(dir.."/"..(name=="prologue-battle" and "" or "ui-")..name..".tga") end
  for _,v in ipairs(g.uiState.buttonInk or {}) do
   local r=g.uiState.auditRects[v.id] or g.uiState.auditRects[v.label]
   if r then assert(math.abs(r[1]-v.x)<.02 and math.abs(r[3]-r[1]-v.w)<.02,"button mismatch "..v.label) end
   metrics[#metrics+1]=('%s,"%s",%.2f,%.2f,%.2f,%.2f,43,%.1f,%d'):format(name,v.label:gsub('"','""'):gsub("\n"," "),v.x,v.y,v.w,v.h,v.drawn and v.drawn.glyphH or 0,width)
  end
  for _,v in ipairs(g.uiState.inkText or {}) do
   metrics[#metrics+1]=('%s,"%s",%.1f,%.1f,%.1f,0,%.2f,%.2f,%d'):format(name,v.text:gsub('"','""'),v.x*width/1920,(1080-v.y)*width/1920,v.w*width/1920,v.px,v.px*width/1920,width)
  end
  note("capture "..name.." "..width.."x"..width*9/16)
 end
 local function key(k)local q=neutral();q[k]=true;tick(q) end
 local function button(label)
  assert(g.uiState.auditActions[label],"rendered action missing "..label)()
 end
 local ok,err=xpcall(function()
  record=true;s:advanceIntro()
  while not c.h.dir.active do tick() end
  while c.h.dir.i==1 and c.h.dir.elapsed<1.32 do tick() end
  local mem=assert(c.h.dir.memory);assert(#mem.men==18 and #mem.arrows==24)
  shot("prologue-battle");note("future memory 18 actors; 2 pooled volleys x 12")
  while c.h.dir.i<5 do tick() end
  hold(.45);local t0=mem.clock;hold(.42);assert(mem.clock<t0,"rewind clock");note("reverse verified "..mem.clock.." < "..t0)
  key("skip");hold(.25);assert(not mem.root.visible)
  if s.page=="命名" then s:advanceIntro("顾溯川") end
  hold(.6);if c.calendar.active then key("skip");hold(.2) end
  assert(s.page=="探索",s.page)
  local q=neutral();q.right=.8;local x0=g.miniX;hold(.55,q);hold(.22);note(("compass %.2f -> %.2f"):format(x0,g.miniX))
  shot("hud-bagua-icons")
  local farm=g:target("farmer").point;g.map.x,g.map.y=farm[1]+.5,farm[2];g.map.z=g.map:elevation(g.map.x,g.map.y)
  s.step=3;key("interact");repeat tick() until not c.h.dir.active and c.played["交谈3"]
  key("interact");hold(.53);assert(s.carrying and g.itemToast>0 and g.toastItem.name=="粮袋" and g.toastItem.qty==1);shot("toast-redesign")
  c.h.ui:setPage("inventory");hold(.69);shot("inventory-carry");c.h.ui:setPage("hud");hold(.25)
  -- Reach the later inventory using the existing quest and AP effects.
  assert(s:act("keeper"));s:finishTalk();assert(not s.carrying and s.grain>0)
  s.step=11;s.day=2;c.calendarDay=2;assert(s:side("smith"))
  c.h.ui:setPage("inventory");hold(.6);shot("inventory-icons");c.h.ui:setPage("hud");hold(.25)
  s.step=13;s.day=3;c.calendarDay=3;s.page="演练";s.battle=require("battle").new(3);tick();hold(.45)
  local t=c.tactics;local b=t.b;assert(t.tutorial==1);shot("battle-tutorial")
  button("下一步");hold(.75);assert(t.tutorial==2);shot("battle-tutorial-02");button("下一步");hold(.75);assert(t.tutorial==3);shot("battle-tutorial-03")
  button("了解 · 收起");hold(.25);local persisted=assert(require("story").decode(s:encode(g.map.x,g.map.y)));assert(persisted.optional.r8Guide);assert(not t.tutorial and s.optional.r8Guide and g:save()==nil)
  assert(t:command("squad",4));assert(t:command("zone",1));assert(t:command("move"));local eta=b.units[4].eta;assert(eta>0)
  hold(.42);shot("battle-board-icons");key("fold");hold(.65);assert(t.folded and t.foldAmount==1)
  t:command("overview");hold(.85);shot("battle-3d-toggle")
  local squad=t.field.squads[4];local route=t.field.routes[4];assert(route and #route.arrows==4);local old=route.arrows[1].position
  local label
  for k in pairs(g.uiState.auditActions) do if k:find("##s4",1,true) then label=k end end
  button(label);hold(.72);assert(math.abs(t.x-squad.x)<1);shot("battle-squad-focus")
  local moved=route.arrows[1].position;assert(math.abs(moved.x-old.x)+math.abs(moved.z-old.z)>.02)
  button("查看主角  [Home]");hold(.65);assert(math.abs(t.x-b.hero.x)<1)
  key("fold");hold(.36);assert(not t.folded and t.foldAmount==0)
  button("开始本波 [Enter]");hold(1.2);assert(b.phase=="交战");key("home");hold(.85)
  t:command("squad",1);hold(2.2)
  local injured
  while b.clock<15 and not injured do
   tick()
   for _,e in ipairs(b.enemies) do if e.hp<e.maxhp then injured=e;break end end
  end
  assert(injured,"live contact not observed");local unit
  for j,u in ipairs(b.units) do if u.zone==injured.zone and u.eta<=0 then unit=j;break end end
  if unit then t:command("squad",unit) end
  hold(2.9);shot("battle-live");hold(.48);record=false;hold(.12)
  note(("live contact zone=%d HP=%s/%s wave_time=%.2f"):format(injured.zone,injured.hp,injured.maxhp,b.clock))
  note("passed native icon, tutorial, map fold, animated route, flight, Home and live wave")
 end,debug.traceback)
 D.Content:save(dir.."/frames.csv",table.concat(frames,"\n"));D.Content:save(dir.."/viewport.csv",table.concat(metrics,"\n"))
 D.Content:save(dir.."/prologue-frames.csv",table.concat(siegePerf,"\n"))
 c:close();if not ok then error(err) end
end
