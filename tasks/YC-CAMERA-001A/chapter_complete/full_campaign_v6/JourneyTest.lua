local D=require("Dora")
local Story=require("story")
return function(mode,dir,root)
 if mode=="film" then root=dir end
 local rows={};local function note(s)rows[#rows+1]=s;D.Content:save(dir.."/journey.log",table.concat(rows,"\n")) end
 local c=require("CamCampaign").new(note,D.Path(root,"journey-test.sav"));local g=c.g;local s=g.story
 local film=mode=="film";local clock,nextFrame=0,0
 local frames={"frame,simulation_s,step,day,page,battle,phase,wave"}
 if film then D.App.fullScreen=false;D.App.winSize=D.Size(960,540);D.sleep(.45) end
 local neutral={dx=0,dy=0,wheel=0,right=0,forward=0};local ticks=0
 local function tick(dt)
  if c.homeMenu=="paper" then c.homeMenu=nil;note("read dispatch at "..g.story.step) end
  if c.tactics.orderPrompt and c.tactics.orderPrompt.failure then c.tactics:command("cancel") end
  dt=dt or .05;clock=clock+dt
  local draw=film and clock>=nextFrame
  if draw then D.sleep();g.uiState.auditActions={};g.uiState.auditRects={} end
  c:tick(dt,neutral,draw);ticks=ticks+1
  if draw then
   D.sleep()
   local n=#frames
   local b=c.tactics.b
   frames[n+1]=("%d,%.3f,%d,%d,%s,%d,%s,%d"):format(n,clock,g.story.step,g.story.day,g.story.page,b and 1 or 0,b and b.phase or "-",b and b.wave or 0)
   D.App:saveScreenshot(("%s/f%05d.tga"):format(dir,n))
   nextFrame=nextFrame+.50
   if n%80==0 then D.Content:save(dir.."/frames.csv",table.concat(frames,"\n")) end
  elseif ticks%160==0 then D.sleep() end
 end
 local ok,err=xpcall(function()
  if mode=="reload" then
   local original=g.savePath
   for _,prev in ipairs({14,20,26,31}) do
    g.savePath=D.Path(root,"check-"..prev..".sav");assert(g:restore());assert(g.story.step==prev+1)
    note("fresh process restored boundary "..prev.." -> "..g.story.step)
   end
   g.savePath=D.Path(root,"check-ending.sav");assert(g:restore());s=g.story;assert(s.step==33 and s.page=="结尾" and s.optional.folk and s.optional.completedFort and s.kills>0);note("fresh process ending OK: kills="..s.kills)
   local kills=s.kills
   g.savePath=original;assert(g:restore() and g.story.optional.atHome and g.story.kills==kills);note("fresh process continued earned homestead from the same campaign slot");return end
  s:advanceIntro();tick();assert(c.h.dir.active)
  if film then
   for j=1,490 do if not c.h.dir.active then break end;neutral.interact=true;tick(.08) end;neutral.interact=false
  end
  neutral.skip=true;tick();neutral.skip=false
  s:advanceIntro("顾溯川");assert(s.page=="探索")
  if film then
   for _=1,18 do tick(.08) end
   s.optional.spotSkip=true
   c:openEstate("formation");for _=1,20 do tick(.08) end
   require("Estate").state(s).split2=1;c.homeMenu=nil
   for j=1,5 do assert(require("SaveSlots").use(g,j,true)) end
   c.h.ui:setPage("pause");for _=1,10 do tick(.08) end
   g.uiState.screen.slotCards=require("SaveSlots").cards(g);g.uiState.screen.slotMode="load"
   for _=1,22 do tick(.08) end;g.uiState.screen.slotMode=nil;c.h.ui:setPage("hud")
  end
  local waves=0
  for step,n in ipairs(Story.nodes) do
   assert(s.step==step,"entry step "..s.step.." expected "..step)
   tick()
   if c.calendar.active then
    if step==15 or step==18 or step==21 or step==24 or step==27 then
     while c.calendar.active do tick() end
    else
     neutral.skip=true;tick();neutral.skip=false
    end
   end
   if step==32 and s.page=="探索" then tick() end
   if s.page=="探索" then
    assert(g:guide(),"guide unavailable "..step);local target=g:target(n[2]).point;local count=0
    while g.route and (g.map.x-target[1])^2+(g.map.y-target[2])^2>1.32^2 and count<6500 do tick(.028);count=count+1 end
    g.route=nil;assert((g.map.x-target[1])^2+(g.map.y-target[2])^2<1.66^2,"approach "..step.." foot "..g.map.x..","..g.map.y)
    assert(require("FieldActions").useSelected(c),"interact "..step);tick()
    if film and c.h.dir.active then for j=1,85 do if not c.h.dir.active then break end;neutral.interact=true;tick(.1) end;neutral.interact=false end
    if c.h.dir.active then neutral.skip=true;tick();neutral.skip=false end
    assert(g:interact(),"talk "..step)
   end
   if s.battle then
    local b=s.battle;tick();local t=c.tactics;assert(t:command("fold"));assert(t:command("squad",4));assert(t:deployHere(1));assert(b.orders==2);assert(t:command("confirm"));assert(b.orders==1 and b.units[4].eta==0 and b.units[4].zone==1)
    while s.battle do
     if b.phase~="交战" then assert(t:command("start"));waves=waves+1 end
     if film and step==29 and b.wave==3 and b.boss and b.boss.hp>0 then
      local boss=b.boss;local hero=b.hero
      if not b.heroMode and not c.filmChallenged then
       if not c.filmRouted then
        t:command("dispatchHero");t:deployHere(boss.zone);t:command("confirm");c.filmRouted=true
       elseif not t.pathQuery and not t.heroRoute or ((hero.x-boss.x)^2+(hero.z-boss.z)^2)<75 then neutral.toggle=true;c.filmChallenged=true end
      elseif b.heroMode and hero.hp>0 then
       local dx,dz=boss.x-hero.x,boss.z-hero.z;local dist=math.max(.01,(dx*dx+dz*dz)^.5)
       neutral.run=dist>2;local speed=dist<1 and .05 or 1
       neutral.right=speed*(dx*math.cos(t.yaw)-dz*math.sin(t.yaw))/dist
       neutral.forward=speed*(-dx*math.sin(t.yaw)-dz*math.cos(t.yaw))/dist
       neutral.strike=dist<2.6;neutral.roll=boss.tellUntil and boss.tellUntil-b.clock<=.30
       if boss.duel and not c.filmDuel then c.filmDuel=true;note("continuous play entered boss duel") end
      end
     end
     b:intent(b:threat());tick(.08)
     neutral.toggle=false;neutral.strike=false;neutral.roll=false;neutral.forward=0;neutral.right=0;neutral.run=false
    end
    if film then for _=1,14 do tick(.15) end end
    assert(t.report and s.step==step);assert(t:acceptReport())
   end
   if s.page=="纪事" then
    if s.film=="folk" then for _=1,70 do tick(.05) end;neutral.skip=true;tick();neutral.skip=false;assert(s.optional.folk)
    else while s.page=="纪事" do tick(.1) end end
   end
   if s.step==step and step==32 then tick();while s.page=="纪事" do tick(.1) end end
   assert(s.step==step+1,"not advanced "..step.." page "..s.page)
   g:save();if step==14 or step==20 or step==26 or step==31 then D.Content:save(D.Path(root,"check-"..step..".sav"),D.Content:load(g.savePath)) end;local decoded,x,z=Story.decode(s:encode(g.map.x,g.map.y));assert(decoded and decoded.step==s.step and decoded.kills==s.kills)
   note(("node=%d day=%d stage=%s cumulative_waves=%d kills=%d rescued=%d"):format(step,s.day,c.worldStage,waves,s.kills,s.rescued))
  end
  assert(waves==18 and s.optional.folk and s.optional.completedFort and s.page=="结尾");note("PASS 32 nodes 18 waves; report acknowledged before each advance")
  D.Content:save(D.Path(root,"check-ending.sav"),D.Content:load(g.savePath))
  for _=1,4 do
   D.sleep();g.uiState.auditActions={};g.uiState.auditRects={};c:tick(.02,neutral,true)
  end
  local credits=assert(g.uiState.auditActions["继续留在永昌堡"]);credits()
  for _=1,70 do tick(.1) end
  assert(g.story.optional.atHome and g.story.optional.folk and g.story.kills==s.kills)
  assert(g:save()~=false)
  note("PASS uninterrupted prologue through final credits into earned homestead on the campaign slot")
 end,debug.traceback)
 if film then D.Content:save(dir.."/frames.csv",table.concat(frames,"\n")) end
 c:close();if not ok then error(err) end
end
