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
 local metrics={"screen,label,x,y,w,h,font_design,font_device,framebuffer"}
 local function tick(q)
  D.sleep();g.uiState.auditRects={};g.uiState.auditActions={};c:tick(math.min(.1,A.deltaTime),q or neutral(),true)
  local b=c.tactics and c.tactics.b
  local impactBurst=b and b.hero.action=="Attack01" and b.hero.actionAge>.32 and b.hero.actionAge<.74 and b.clock<8
  if record and film and (A.totalTime>=due or impactBurst) then
   due=A.totalTime+1/24;local n=#frames;A:saveScreenshot(("%s/f%05d.tga"):format(dir,n));frames[n+1]=("%d,%.6f"):format(n,A.totalTime)
  end
 end
 local function hold(sec,q)local untilTime=A.totalTime+sec;repeat tick(q) until A.totalTime>=untilTime end
 local function shot(name)
  if not film then A:saveScreenshot(dir.."/ui-"..name..".tga") end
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
 local function click(id,name,done)
  hold(.18)
  assert(g.uiState.auditRects[name],name)
  assert(g.uiState.auditActions[name],"missing rendered control action "..name)()
  assert(done(),"rendered button action "..name)
  note("rendered button callback verified; physical mouse unverified: "..name)
 end
 local ok,err=xpcall(function()
  record=true
  s:advanceIntro();s:advanceIntro();hold(.65);assert(s.page=="命名" and g.uiState.nameRect)
  local nr=g.uiState.nameRect;note(("name input size %.1fx%.1f px"):format(nr[3]-nr[1],nr[4]-nr[2]));shot("naming")
  g.nameEditor.node:emit("TextEditing","su",0,2);tick();assert(g.uiState.nameValue=="su")
  g.nameEditor.node:emit("TextInput","溯川");tick();assert(g.uiState.nameValue=="溯川")
  -- Exercise the same submit callback that the live confirmation button uses.
  assert(g.uiState.confirmName)
  if film then click(1,"应声上岸",function() return s.page=="探索" end)
  else g.uiState.confirmName() end
  hold(.2);assert(s.name=="溯川" and not g.nameEditor.active)
  note("Dora IME composition and Unicode commit reached name field; editor detached after naming")
  local rig=c.h.r
  local function stage(x,z,yaw)
   g.map.x,g.map.y=x,z;g.map.z=g.map:elevation(x,z);g.vx,g.vz=0,0
   rig.followX=nil;rig.followZ=nil;rig.safeDist=nil;rig.goal.yaw=yaw;rig.yaw=yaw
  end
  local function key(name)
   local q=neutral();q[name]=true;tick(q)
  end
  local event=require("RoadData")[1];local npc=c.road.actors[event[1]].root
  stage(npc.x+.28,npc.z+1.65,.08);hold(.6)
  assert(g.roadOffer and g.uiState.bubbleId,"no world-anchored bubble")
  local mx,my=g.miniX,g.miniY;shot("hud-icons-minimap-before")
  local q=neutral();q.right=1;hold(.7,q);hold(.18);shot("hud-icons-minimap")
  note(("minimap point %.3f,%.3f -> %.3f,%.3f"):format(mx,my,g.miniX,g.miniY))
  assert(math.abs(mx-g.miniX)+math.abs(my-g.miniY)>.05,"minimap stayed fixed")
  stage(npc.x+.28,npc.z+1.65,.08);hold(.18);c.choiceKey=event[1];key("interact")
  assert(s.optional["help_"..event[1]],"unified interaction");hold(.4);key("interact");hold(.2)
  stage(77.24727,70.05123,0);q=neutral();q.right=-1;hold(.82,q)
  note(("native walk speed %.2f, clip %s rate %.3f"):format((g.vx^2+g.vz^2)^.5,c.avatar.clip,c.avatar.node.speed))
  q.run=true;hold(.72,q);note(("native run speed %.2f, FOV %.1f"):format((g.vx^2+g.vz^2)^.5,D.View.fieldOfView))
  key("jump");hold(.28);assert(c.air>.60 and c.avatar.clip=="Jump" and math.abs(g:foot().y-g.map.z-c.air)<.001);note(("exploration jump height %.3f"):format(c.air));hold(.59);assert(c.air==0)
  local function visit(step,id)
   s.step=step;s.page="探索";local p=g:target(id).point;stage(p[1]+.5,p[2],.56);hold(.18)
   key("interact");assert(s.page=="交谈","failed contact "..id)
   local seen=false
   repeat
    tick()
    if c.h.dir.active and c.h.dir.i==16 and c.h.dir.elapsed>.6 and not seen then shot("dialogue-wang-pei-refined");seen=true end
   until not c.h.dir.active and c.played["交谈"..step]
   key("interact")
  end
  visit(3,"farmer");hold(.45);assert(s.carrying and g.itemToast>0 and not g.bundle);shot("toast-item")
  c.h.ui:setPage("inventory");hold(.38);c.h.ui:setPage("hud");hold(.15)
  visit(5,"pei")
  -- Prepare the last second of the day-one rehearsal using the actual simulation.
  -- The ensuing report, acknowledgement and calendar play at native wall time.
  s.step=6;s.page="演练";s.battle=require("battle").new(1);tick()
  local t=c.tactics;assert(t:command("start"))
  local b=t.b
  while b.clock<34 and s.battle do c:tick(.05,neutral(),false) end
  repeat tick() until t.report
  assert(s.day==1 and s.reviewPending and not c.calendar.active);hold(1.0);shot("settle-before-day")
  key("interact");assert(s.day==2 and not t.report);tick();assert(c.calendar.active)
  while c.calendar.age<1.90 do tick() end;shot("day-transition-grand")
  while c.calendar.active do tick() end
  s.step=13;s.day=3;c.calendarDay=3;s.page="演练";s.battle=require("battle").new(3);tick();b=t.b
  local pad=t.field.pads[1];local gap=((b.hero.x-pad[1])^2+(b.hero.z-pad[2])^2)^.5
  assert(gap>3 and g.map:clear(b.hero.x,b.hero.z),"safe rally "..gap)
  q=neutral();q.squad=4;tick(q);hold(.48)
  assert(math.abs(t.x-t.field.squads[4].x)<1)
  key("home");hold(.48);assert(math.abs(t.x-b.hero.x)<1)
  t:command("zone",1);t:command("move");hold(.5);shot("battle-deploy-clean")
  t:command("start")
  if film then
   click(2,"2",function() return b.selected==2 end);hold(.80)
   click(3,"查看主角  [Home]",function()return math.abs(t.tx-b.hero.x)<.1 and t.tdist==12 end)
   hold(.8)
  end
  key("toggle");q=neutral();q.drag=true;q.dy=-280;tick(q);hold(.52)
  assert(t.pitch<.12,"low pitch");note(("low pitch %.3f"):format(t.pitch))
  q.dy=510;tick(q);hold(.65)
  note(("safe spawn %.3f H behind front; camera pitch %.3f HP %.0f"):format(gap,t.pitch,b.hero.hp))
  assert(t.pitch>1.36 and b.hero.hp==48);shot("battle-live-safe-pitch")
  key("jump");hold(.29);assert(c.avatar.clip=="Jump" and c.air>.63);hold(.55)
  key("roll");assert(b.hero.action=="Roll");hold(.90)
  note("passed focused R7 input, cameras, settlement and inventory")
 end,debug.traceback)
 D.Content:save(dir.."/frames.csv",table.concat(frames,"\n"));D.Content:save(dir.."/viewport.csv",table.concat(metrics,"\n"))
 c:close();if not ok then error(err) end
end
