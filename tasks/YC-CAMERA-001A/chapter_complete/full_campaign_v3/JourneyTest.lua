local D=require("Dora")
local Story=require("story")
return function(mode,dir,root)
 local rows={};local function note(s)rows[#rows+1]=s;D.Content:save(dir.."/journey.log",table.concat(rows,"\n")) end
 local c=require("CamCampaign").new(note,D.Path(root,"journey-test.sav"));local g=c.g;local s=g.story
 local neutral={dx=0,dy=0,wheel=0,right=0,forward=0};local ticks=0
 local function tick(dt)
  if c.homeMenu=="paper" then c.homeMenu=nil;note("read dispatch at "..g.story.step) end
  c:tick(dt or .05,neutral,false);ticks=ticks+1;if ticks%160==0 then D.sleep() end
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
  s:advanceIntro();tick();assert(c.h.dir.active);neutral.skip=true;tick();neutral.skip=false
  s:advanceIntro("顾溯川");assert(s.page=="探索")
  local waves=0
  for step,n in ipairs(Story.nodes) do
   assert(s.step==step,"entry step "..s.step.." expected "..step)
   tick()
   if c.calendar.active then neutral.skip=true;tick();neutral.skip=false end
   if step==32 and s.page=="探索" then tick() end
   if s.page=="探索" then
    assert(g:guide(),"guide unavailable "..step);local target=g:target(n[2]).point;local count=0
    while g.route and (g.map.x-target[1])^2+(g.map.y-target[2])^2>1.32^2 and count<6500 do tick(.028);count=count+1 end
    g.route=nil;assert((g.map.x-target[1])^2+(g.map.y-target[2])^2<1.66^2,"approach "..step.." foot "..g.map.x..","..g.map.y)
    assert(require("FieldActions").useSelected(c),"interact "..step);tick()
    if c.h.dir.active then neutral.skip=true;tick();neutral.skip=false end
    assert(g:interact(),"talk "..step)
   end
   if s.battle then
    local b=s.battle;tick();local t=c.tactics;assert(t:command("fold"));assert(t:command("squad",4));assert(t:deployHere(1));assert(b.orders==2);assert(t:command("confirm"));assert(b.orders==1 and b.units[4].eta>0)
    while s.battle do
     if b.phase~="交战" then assert(t:command("start"));waves=waves+1 end
     b:intent(b:threat());tick(.08)
    end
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
  local credits=assert(g.uiState.auditActions["翻阅致谢"]);credits()
  for _=1,70 do tick(.1) end
  assert(g.story.optional.atHome and g.story.optional.folk and g.story.kills==s.kills)
  assert(g:save()~=false)
  note("PASS uninterrupted prologue through final credits into earned homestead on the campaign slot")
 end,debug.traceback)
 c:close();if not ok then error(err) end
end
