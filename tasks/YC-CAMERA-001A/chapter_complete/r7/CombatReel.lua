local D=require("Dora")
local A=D.App
local Battle=require("battle")
local function idle()return {dx=0,dy=0,right=0,forward=0,wheel=0} end
return function(mode,dir,root)
 local film=mode=="combatFilm"
 A.fullScreen=false;A.winSize=film and D.Size(960,540) or D.Size(1920,1080);D.sleep(.5)
 assert(A.bufferSize.width==(film and 960 or 1920) and A.bufferSize.height==(film and 540 or 1080))
 local lines={};local function note(s) lines[#lines+1]=s;D.Content:save(dir.."/chapter.log",table.concat(lines,"\n")) end
 local c=require("CamCampaign").new(note,D.Path(root,mode.."-test.sav"))
 local t=c.tactics;local perf={"view,frame,wall_ms,draw_calls,triangles,enemies,allies,wave,sim_s,engine_delta_ms"}
 local frames={"frame,wall_s,step,category,shot,clip,clip_s,x,z"};local events={"time,wave,phase,kills,wounded,escaped,arrows,impacts,blocks,hero_hits,hero_hp,mode"}
 local start=A.totalTime;D.Content:save(dir.."/epoch.txt",tostring(start));c.audioTrace={"engine_s,op,id,gain"}
 local due=0;local j=0;local prev=-10;local b
 local lastWall=A.totalTime
 local function frame(i,view)
  D.sleep();local wall=A.totalTime;local wallMs=(wall-lastWall)*1000;lastWall=wall;local dt=math.min(.1,A.deltaTime)
  if not film and b and b.phase=="交战" and not view then
   for n=1,12 do if b.phase=="交战" then c:tick(.075,i or idle(),false) end end
  end
  c:tick(dt,i or idle(),true)
  if view then
   local stats=D.Director.entry.stats;local live,allies=0,0
   for _,e in ipairs(b.enemies) do if e.hp>0 then live=live+1 end end
   for _,u in ipairs(b.units) do allies=allies+u.count end
   perf[#perf+1]=("%s,%d,%.4f,%d,%d,%d,%d,%d,%.4f,%.4f"):format(view,#perf,wallMs,stats.drawCalls,stats.triangles,live,allies,b.wave,b.clock,A.deltaTime*1000)
  end
  local now=A.totalTime-start
  if film and now>=due then
   due=now+.115;j=j+1
   A:saveScreenshot(("%s/f%05d.tga"):format(dir,j))
   frames[#frames+1]=("%d,%.5f,13,combat,-,%s,%.4f,%.3f,%.3f"):format(j,now,c.avatar.clip,c.avatar.node.elapsed,b.hero.x,b.hero.z)
  end
  if now-prev>.35 then
   prev=now;events[#events+1]=("%.4f,%d,%s,%d,%d,%d,%d,%d,%d,%d,%.2f,%s"):format(now,b.wave,b.phase,b.kills,b.wounded,b.escaped,b.shots,b.impacts,b.blocks,b.heroHits,b.hero.hp,b.heroMode and "hero" or "tactical")
  end
 end
 local function save()
  for name,data in pairs({["frames.csv"]=frames,["mix.csv"]=c.audioTrace,["combat.csv"]=events,["frametimes.csv"]=perf}) do D.Content:save(dir.."/"..name,table.concat(data,"\n")) end
 end
 local ok,err=xpcall(function()
 for _,view in ipairs(film and {"reel"} or {"low","high"}) do
  local g=c.g;local story=g.story;story.step=13;story.day=3;story.page="演练";b=Battle.new(3);story.battle=b;frame()
  assert(t:command("squad",1));assert(t:command("zone",2));assert(t:command("move"))
  assert(b.units[1].eta>0);local rewound=false
  while not t.report do
   if b.phase~="交战" then
    if film then local stop=A.totalTime+.85;repeat frame() until A.totalTime>=stop end
    assert(t:command("start"))
    if b.wave==3 and not film then
     local p=t.field.pads[(4-b.wave)%3+1]
     t.tx,t.tz,t.tdist,t.tpitch=p[1],p[2],9,.43
     if view=="high" then t:command("overview") end
     t.x,t.z,t.dist,t.pitch=t.tx,t.tz,t.tdist,t.tpitch
    end
   end
   local i=idle()
   if film and b.wave==1 then
    if not b.heroMode then i.toggle=true end
    -- Face the main approach using camera-relative movement input; then receive the charge.
    if b.clock<.45 then i.right=.88;i.forward=.47 end
    i.guard=b.clock<4.6
    if b.clock>4.6 and b.hero.cool<=0 then i.strike=true end
    if b.clock>7.5 and b.hero.cool<=0 and not b.didRoll then i.strike=false;i.roll=true;b.didRoll=true end
   elseif b.wave==2 and film and not rewound then
    if not b.heroMode then i.toggle=true end
    if b.clock>.2 and b.hero.cool<=0 and not b.didSecondRoll then i.roll=true;b.didSecondRoll=true end
    if b.clock>2.2 then i.jade=true;rewound=true end
   elseif b.heroMode then i.toggle=true end
   if b.wave==3 and b.cooldown==0 and b.pressure[t.zone]>0 then i.aid=true end
   local measured=not film and b.wave==3 and b.clock<5
   frame(i,measured and view or nil)
   if not film and b.wave==3 and b.clock>=5 and not b.viewCaptured then
    b.viewCaptured=true;A:saveScreenshot(dir.."/third-wave-"..view..".tga")
   end
   if A.totalTime-start>220 then error("encounter timeout "..b.wave.." "..b.phase) end
  end
  assert(b.shots>0 and b.impacts>0 and b.kills+b.escaped==b.spawnedTotal,"enemy ledger")
  assert(story.wounded>=b.wounded and story.suppliesLost>=b.escaped and story.step==13 and story.reviewPending)
  note(("settled %s wave=3 kills=%d breaches=%d wounded=%d arrows=%d impacts=%d blocks=%d heroHits=%d"):format(view,b.kills,b.escaped,b.wounded,b.shots,b.impacts,b.blocks,b.heroHits))
  if film then assert(b.heroHits>0 and b.blocks>0 and b.didSecondRoll,"hero contacts/roll");local stop=A.totalTime+1.4;repeat frame() until A.totalTime>=stop
   assert(rewound and b.rewound==2,"wave rewind");note("hero input evidence blocks="..b.blocks.." hits="..b.heroHits)
  end
  assert(t:command("exit") and story.step==14);g:restart()
 end
 end,debug.traceback)
 save();c:close();if not ok then error(err) end
end