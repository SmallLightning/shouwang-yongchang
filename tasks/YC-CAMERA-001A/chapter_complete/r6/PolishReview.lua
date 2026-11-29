local D=require("Dora")
local A=D.App
local function neutral()return {dx=0,dy=0,wheel=0,right=0,forward=0} end
return function(mode,dir)
 local film=mode=="reviewFilm";local width=({reviewFHD=1920,reviewHD=1280,reviewQHD=2560,reviewFilm=1280})[mode]
 A.fullScreen=width==2560;if not A.fullScreen then A.winSize=D.Size(width,width*9/16) end;D.sleep(.72)
 assert(A.bufferSize.width==width and A.bufferSize.height==width*9/16)
 local log={};local function note(v) log[#log+1]=v;D.Content:save(dir.."/chapter.log",table.concat(log,"\n")) end
 local c=require("CamCampaign").new(note,D.Path(dir,"test.sav"));local g=c.g;local s=g.story
 local frames={"frame,wall_s"};local due=0;local record=false
 local metrics={"screen,label,x,y,w,h,font_design,font_device,framebuffer"}
 local function tick(q)
  D.sleep();g.uiState.auditRects={};c:tick(math.min(.1,A.deltaTime),q or neutral(),true)
  local b=c.tactics and c.tactics.b
  local impactBurst=b and b.hero.action=="Attack01" and b.hero.actionAge>.32 and b.hero.actionAge<.74 and b.clock<8
  if record and film and (A.totalTime>=due or impactBurst) then
   due=A.totalTime+.10;local n=#frames;A:saveScreenshot(("%s/f%05d.tga"):format(dir,n));frames[n+1]=("%d,%.6f"):format(n,A.totalTime)
  end
 end
 local function hold(sec,q)local untilTime=A.totalTime+sec;repeat tick(q) until A.totalTime>=untilTime end
 local function shot(name)
  if not film then A:saveScreenshot(dir.."/ui-"..name..".tga") end
  for _,v in ipairs(g.uiState.buttonInk or {}) do
   local r=g.uiState.auditRects[v.label]
   if r then assert(math.abs(r[1]-v.x)<.02 and math.abs(r[3]-r[1]-v.w)<.02,"button mismatch "..v.label) end
   metrics[#metrics+1]=('%s,"%s",%.2f,%.2f,%.2f,%.2f,43,%.1f,%d'):format(name,v.label:gsub('"','""'):gsub("\n"," "),v.x,v.y,v.w,v.h,43*width/1920,width)
  end
  for _,v in ipairs(g.uiState.inkText or {}) do
   metrics[#metrics+1]=('%s,"%s",%.1f,%.1f,%.1f,0,%.2f,%.2f,%d'):format(name,v.text:gsub('"','""'),v.x*width/1920,(1080-v.y)*width/1920,v.w*width/1920,v.px,v.px*width/1920,width)
  end
  note("capture "..name.." "..width.."x"..width*9/16)
 end
 local ok,err=xpcall(function()
  g.uiState.titleConfirm="intro";hold(.5);shot("declaration");g.uiState.titleConfirm=nil
  s:advanceIntro();s:advanceIntro();s:advanceIntro("")
  hold(.2);c.h.ui:setPage("pause");hold(.35);shot("pause");c.h.ui:setPage("hud");hold(.12)
  for _,page in ipairs({"inventory","settings"}) do c.h.ui:setPage(page);hold(.18);shot(page);c.h.ui:setPage("hud");hold(.12) end
  record=true
  local spin=neutral();spin.drag=true;spin.dx=9;hold(.30,spin);hold(.72)
  local ry=c.h.r.goal.yaw;local move=neutral();move.right=1
  local x,z=g.map.x,g.map.y;hold(3.1,move)
  assert(math.abs(c.h.r.goal.yaw-ry)<.00001,"movement rotated camera")
  for _,axis in ipairs({{1,0},{0,1},{-1,0},{0,-1}}) do
   local a,b=c.h.r:axis(axis[1],axis[2]);assert(math.abs(a*a+b*b-1)<.0001)
  end
  note(("orbit held %.5f while walking %.2f H; four unit axes"):format(ry,((g.map.x-x)^2+(g.map.y-z)^2)^.5))
  if film then
   local m=c.dressing.extras[2].base;local rig=c.h.r
   local px,pz=m[1]+2.1,m[2]+1.1
   if not g.map:clear(px,pz) then
    local found=false
    for ring=1,4 do for side=0,7 do
     local x,z=m[1]+ring*math.cos(side*math.pi/4),m[2]+ring*math.sin(side*math.pi/4)
     if g.map:clear(x,z) then px,pz=x,z;found=true;break end
    end;if found then break end end
    assert(found,"market observation foot")
   end
   g.map.x,g.map.y=px,pz;g.map.z=g.map:elevation(px,pz);g.vx,g.vz=0,0
   rig.yaw=.82;rig.goal.yaw=.82;rig.pitch=.30;rig.goal.pitch=.30;rig.safeDist=nil
   hold(.45);
   local head=c.dressing.extras[1].head.angleX
   hold(2.65);note(("market conversation head %.2f -> %.2f degrees"):format(head,c.dressing.extras[1].head.angleX))
   local worker=c.road.actors.porter;local route=assert(worker.track)
   local ok=false
   for i=0,7 do
    local a=i*math.pi/4;local x,z=route.x+3.4*math.sin(a),route.z+3.4*math.cos(a)
    if g.map:clear(x,z) then
     g.map.x,g.map.y=x,z;g.map.z=g.map:elevation(x,z);rig.goal.yaw=a;rig.yaw=a;ok=true;break
    end
   end
   assert(ok);hold(.32);local start=worker.root.position;local span=0;local untilTime=A.totalTime+2.6
   repeat tick();local p=worker.root.position;span=math.max(span,((p.x-start.x)^2+(p.z-start.z)^2)^.5) until A.totalTime>=untilTime
   assert(span>.15,"carrier stationary");note(("porter two-point travel %.3f H"):format(span))
  end
  hold(.25);local npc=c.dressing.actors.boatman;local y=npc.head.angleX
  local p=g:target("boat").point;g.map.x,g.map.y=p[1]+1,p[2];hold(1.1);note("boatman near yaw "..npc.root.angleY.." before head "..y)
  local function meet(step,id,name)
   s.step=step;s.page="探索";local p=g:target(id).point;g.map.x,g.map.y=p[1]+.5,p[2];g.map.z=g.map:elevation(g.map.x,g.map.y)
   hold(.15);assert(g:interact());local shown=false;local count=0;local start=A.totalTime
   repeat
    local q=neutral();q.interact=c.h.dir.waiting;tick(q)
    if g.uiState.talkVisible then
     if not shown then note("first talk frame "..step.." shot "..c.h.dir.i);shown=true end
     count=count+1
     if count==18 then shot("dialogue-"..name);note("region "..require("R6Presentation").place(g)) end
    else assert(not shown,"dialogue blink after reveal") end
    assert(A.totalTime-start<38,"director did not finish")
   until not c.h.dir.active and c.played["交谈"..step] and count>25
   assert(shown);note("talk contiguous frames "..count.." until contact ended "..step);assert(g:interact())
  end
  meet(1,"boat","boatman");meet(5,"pei","wang-pei")
  s.day=2;tick();assert(c.calendar.active)
  while c.calendar.age<.63 do tick() end;shot("day-transition-01")
  while c.calendar.age<1.92 do tick() end;shot("day-transition-02")
  while c.calendar.active do tick() end
  s.day=3;tick();local skip=neutral();skip.skip=true;tick(skip);assert(not c.calendar.active)
  s.step=13;s.page="演练";local b=require("battle").new(3);s.battle=b;tick()
  local t=c.tactics;assert(t:command("squad",4));assert(t:command("zone",1));assert(t:command("move"));hold(.8);shot("battle-deploy")
  assert(t:command("start"));local toggle=neutral();toggle.toggle=true;tick(toggle)
  local seen=false;local start=A.totalTime
  repeat
   local h=b.hero;local nearest,dist
   for _,e in ipairs(b.enemies) do local d=((e.x-h.x)^2+(e.z-h.z)^2)^.5;if e.hp>0 and (not dist or d<dist) then nearest,dist=e,d end end
   local q=neutral()
   if nearest then
    local dx,dz=(nearest.x-h.x)/math.max(.001,dist),(nearest.z-h.z)/math.max(.001,dist)
    local gain=dist>1.35 and 1 or .08
    q.right=(dx*math.cos(t.yaw)-dz*math.sin(t.yaw))*gain;q.forward=(-dx*math.sin(t.yaw)-dz*math.cos(t.yaw))*gain
    q.strike=dist<1.88 and h.cool<=0
   end
   tick(q)
   if not seen and b.heroHits>0 then
    seen=true;note("confirmed melee hit: "..b.heroHits.." stop "..tostring(b.hitStop).." clipSpeed "..c.avatar.node.speed)
    assert(b.hitStop==.04 and c.avatar.node.speed==0)
    tick();shot("battle-live")
    local lit=false
    for _,z in ipairs(t.field.zones) do for j in pairs(z.flash or {}) do
     if z.hostile[j].visible and z.health[j] and z.health[j].visible then lit=true end
    end end
    assert(lit,"no rendered wound bar and hit flash");note("native material flash and health bar visible at actual hit")
   end
   assert(A.totalTime-start<24,"no player hit")
  until seen
  if film then
   local arrivals=b.column
   while b.wave==1 and b.phase=="交战" do
    local q=neutral();q.guard=b.clock%4<1.2;q.strike=not q.guard and b.hero.cool<=0
    tick(q)
   end
   note("showcase complete first wave; arrival groups "..arrivals.."->"..b.column)
   hold(1)
  else hold(.35) end
 end,debug.traceback)
 D.Content:save(dir.."/frames.csv",table.concat(frames,"\n"));D.Content:save(dir.."/viewport.csv",table.concat(metrics,"\n"))
 c:close();if not ok then error(err) end
end
