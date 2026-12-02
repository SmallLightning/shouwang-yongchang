local D=require("Dora")
local A=D.App
return function(dir)
 A.fullScreen=false;A.winSize=D.Size(1920,1080);D.sleep(.75);assert(A.bufferSize.width==1920 and A.bufferSize.height==1080)
 local q={dx=0,dy=0,right=0,forward=0,wheel=0};local rows={"view,wall_ms,draw_calls,enemies,allies,clock,inside_camera_frustum"}
 local logs={};local lastFlush=-1
 local function flush()
  if dir then D.Content:save(dir.."/benchmark.log",table.concat(logs,"\n")) end
  lastFlush=D.App.runningTime
 end
 local function note(s)
  logs[#logs+1]=s
  if D.App.runningTime-lastFlush>=2 then flush() end
 end
 local c=require("CamCampaign").new(note,D.Path(dir,"isolated.sav"))
 local function render()
  if c.tactics.orderPrompt and c.tactics.orderPrompt.failure then c.tactics:command("cancel") end
  D.sleep();c.g.uiState.auditRects={};c.g.uiState.auditActions={};c:tick(math.min(.1,A.deltaTime),q,true)
 end
 local ok,err=xpcall(function()
  for i=1,38 do render() end
  for _,view in ipairs({"low","high"}) do
   c:selectChapter("chapter4");local s=c.g.story;s.step=29;s.day=8;s.optional.spotSkip=true;c.calendarDay=8
   q.skip=true;render();q.skip=false;local roster=require("Battalions");roster.init(s)
   for id=1,3 do assert(roster.assign(s,1,id,id,true)) end
   assert(s:act("uncle") and s:finishTalk());render()
   local b,t=s.battle,c.tactics
   for w=1,2 do assert(t:command("start"));while b.phase=="交战" do c:tick(.08,q,false) end end
   assert(b.wave==3 and b.phase=="间歇")
   t:command("squad",3);t.tyaw=-1.0;t.tdist=view=="low" and 11 or 51;t.tpitch=view=="low" and .5 or .94
   for n=1,42 do render() end
   t.zone=1;t:command("apparatus","pot")
   b.spirit=100 -- fixed pre-wave benchmark fixture
   local openingRally=false;local fired=false;local measurementPose;local before={};local peakLive=0
   for id,value in pairs(c.fx.counts) do before[id]=value end
   q.strike=false
   assert(t:command("start"))
   if view=="high" then
    local x0,z0,x1,z1=1e6,1e6,-1e6,-1e6
    for _,p in ipairs(t.field.pads) do x0=math.min(x0,p[1]);z0=math.min(z0,p[2]);x1=math.max(x1,p[1]);z1=math.max(z1,p[2]) end
    local x,z=(x0+x1)/2,(z0+z1)/2;local dist=math.max(64,((x1-x0)^2+(z1-z0)^2)^.5*1.15)
    measurementPose={x,dist*.82,z+dist*.57,x,.4,z}
   end
   local last=A.totalTime;local n=0
   local projected=0
   local function countInView(pose)
    local x,y,z,tx,ty,tz=table.unpack(pose)
    local fx,fy,fz=tx-x,ty-y,tz-z;local len=(fx*fx+fy*fy+fz*fz)^.5
    fx,fy,fz=fx/len,fy/len,fz/len;local horiz=(fx*fx+fz*fz)^.5
    local half=math.tan(math.rad(D.View.fieldOfView*.5));local count=0
    for _,people in ipairs({b.allies,b.enemies}) do for _,a in ipairs(people) do if a.hp>0 then
     local dx,dy,dz=a.x-x,(a.floorY or 0)+.5-y,a.z-z;local dep=dx*fx+dy*fy+dz*fz
     if dep>0 and math.abs(-dx*fz+dz*fx)/horiz<dep*half*16/9 and math.abs(dy*horiz-fy*(dx*fx+dz*fz)/horiz)<dep*half then count=count+1 end
    end end end
    return count
   end
   repeat
    assert(n<18000,"third-wave fixture stalled; inspect guide/modal state")
    if not openingRally then
     for _,a in ipairs(b.allies) do
      if a.kind==1 and a.hp>0 and a.target and a.target.hp>0 then openingRally=t:command("rally");break end
     end
    end
    if b.boss and not b.boss.transit and not fired then
     -- Reproducible contact fixture. Preserve all HP, posture, attack and damage clocks.
     -- Place the captain at a surviving defender in his own zone; if none remains,
     -- provide a reserve squad in that sector for this effects stress measurement.
     local boss=b.boss;local guard
     for _,a in ipairs(b.allies) do
      if a.hp>0 and b.units[a.squad].zone==boss.zone and a.kind~=1 then guard=a;break end
     end
     if not guard then
      for _,a in ipairs(b.allies) do if a.hp>0 and a.kind~=1 then guard=a;break end end
      assert(guard);b.units[guard.squad].zone=boss.zone;b.units[guard.squad].eta=0
     end
     boss.x,boss.z=guard.x,guard.z+1.02
     local x,z=boss.x,boss.z;local distance=view=="low" and 11 or 51;local pitch=view=="low" and .5 or .94
     local y=c.g.map:elevation(x,z)+.7
     if view=="low" then measurementPose={x-distance*.68*math.cos(pitch),y+distance*math.sin(pitch),z+distance*.733*math.cos(pitch),x,y,z} end
     b.hero.hp=b.hero.maxhp
     if (b.spirit or 0)>=100 then t:command("rally") end;assert(t:command("release"));fired=true
    end
    if fired and b.boss.hp>0 and not b.boss.transit and b.boss.underPressure then
     b.heroMode=true;b.hero.x=b.boss.x;b.hero.z=b.boss.z+.88;b.hero.yaw=math.pi;q.strike=true
    end
    t.reviewPose=measurementPose;render();peakLive=math.max(peakLive,c.fx.live);if measurementPose then c.h.r:look(measurementPose) end;local now=A.totalTime;local ms=1000*(now-last);last=now
    local ne,na=0,0;for _,u in ipairs(b.enemies) do if u.hp>0 then ne=ne+1 end end
    for _,u in ipairs(b.allies) do if u.hp>0 then na=na+1 end end
    if n%12==0 then projected=countInView(measurementPose or c.h.r.pose) end
    rows[#rows+1]=("%s,%.5f,%d,%d,%d,%.3f,%d"):format(view,ms,D.Director.entry.stats.drawCalls,ne,na,b.clock,projected);n=n+1
   until b.phase~="交战"
   assert(t.report and fired)
   local function count(id)return (c.fx.counts[id] or 0)-(before[id] or 0) end
   note(("native effects %s: rally=%d oil=%d break=%d heavy=%d"):format(view,count("rally_horn"),count("oil_fire"),count("boss_break"),count("combo_heavy")))
   note(("native particles peak=%d ally_fire_arrows=%d pool=%d"):format(peakLive,b.rallyShots or 0,#c.fx.slots))
   assert(count("rally_horn")>0 and count("oil_fire")>1 and count("boss_break")>0 and count("combo_heavy")>0,"missing performance workload")
   note(("%s complete wave samples=%d clock=%.2f"):format(view,n,b.clock))
   assert(t:acceptReport());c:title()
  end
 end,debug.traceback)
 c:close();flush();D.Content:save(dir.."/frametimes.csv",table.concat(rows,"\n"));if not ok then error(err) end
end
