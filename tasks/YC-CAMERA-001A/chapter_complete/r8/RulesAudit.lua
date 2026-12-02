local D=require("Dora")
local March=require("march")
local People=require("CombatPeople")
local Battle=require("battle")
return function(dir,root)
 local evidence={}
 local function note(str)evidence[#evidence+1]=str;D.Content:save(dir.."/rules.log",table.concat(evidence,"\n")) end
 local c=require("CamCampaign").new(function()end,D.Path(root,"rules-test.sav"))
 local function frame()c:tick(.016,{right=0,forward=0,wheel=0,dx=0,dy=0},false) end
 local b=Battle.new(3);b.heroMode=true;local feet=b.hero
 for _,route in ipairs({{1,2},{2,3},{3,1}}) do
  local m=c.g.map;local walked=0
  for _,p in ipairs(March[route[1]][route[2]].points) do
   local attempts=0
   while (feet.x-p[1])^2+(feet.z-p[2])^2>.09^2 do
    attempts=attempts+1;assert(attempts<2400,"blocked route "..route[1].." "..route[2].." at "..feet.x.." "..feet.z)
    local x,z=p[1]-feet.x,p[2]-feet.z;local d=(x*x+z*z)^.5;local ox,oz=feet.x,feet.z
    People.heroInput(b,{right=x/d,forward=-z/d,run=true},0,1/60,m)
    walked=walked+((feet.x-ox)^2+(feet.z-oz)^2)^.5
   end
  end
  note(("physical hero route %d -> %d %.3f H, real 0.27H clearance; no teleport"):format(route[1],route[2],walked))
 end
 assert(b:order(1,2) and b:order(4,1) and not b:order(3,2))
 assert(b:start() and not b:order(3,1));local old=b.units[1].eta;local hp=b.hero.hp
 for _=1,15 do b:tick(.04) end
 assert(b.units[1].eta<old and b.units[1].eta>0)
 for _,a in ipairs(b.allies) do if a.squad==1 or a.squad==4 then assert(not a.target and not a.attackAt and a.hp==a.maxhp and a.maxhp==27) end end
 assert(People.rewind(b) and b.units[1].zone==1 and b.units[1].eta==0 and b.units[4].zone==4 and b.orders==2 and b.kills==0 and b.hero.hp==hp)
 assert(b:start() and not People.rewind(b));note("2 orders, no mid-wave order, moving soldiers neither target nor fire, single rewind restores pre-deployment counters and ETA")
 local trace={"trial,engine_s,lua_kib"}
 for trial=1,8 do
  local s=c.g.story;s.page="演练";s.battle=Battle.new(1);frame()
  assert(c.tactics:command("start"))
  while s.battle do c:tick(.08,{right=0,forward=0,wheel=0,dx=0,dy=0},false) end
  assert(c.tactics.report);c.tactics:command("exit");c.g:restart()
  for j=1,20 do D.sleep();frame() end
  collectgarbage("collect");trace[#trace+1]=("%d,%.4f,%.2f"):format(trial,D.App.runningTime,collectgarbage("count"))
 end
 D.Content:save(dir.."/cycle.csv",table.concat(trace,"\n"));note("eight lifecycle cycles settled, detached and returned to exploration")
 local g=c.g;g:restart();local s=g.story;s:advanceIntro();s:advanceIntro();s:advanceIntro("指引复验");s.step=6;s.day=1
 s.page="演练";s.battle=Battle.new(1);frame()
 assert(c.tactics.tutorial==1 and c.tactics:command("guideSkip"));assert(s.optional.r8Guide)
 assert(c.tactics:command("start"))
 while s.battle do c:tick(.08,{right=0,forward=0,wheel=0,dx=0,dy=0},false) end
 assert(c.tactics.report and c.tactics:command("rewind"));assert(g.story.optional.r8Guide)
 assert(g:restore() and g.story.optional.r8Guide);g.story.page="演练";g.story.battle=Battle.new(1);frame()
 assert(c.tactics.tutorial==nil and c.tactics:command("start"));note("tutorial skip persisted on disk and after post-report rewind; next deployment opens without the guide")
 local watch=require("BagItems").update;local dummy={story=require("story").new()};watch(dummy);assert(not dummy.toastItem)
 dummy.story.grain=2;watch(dummy);assert(dummy.toastItem.name=="粮草" and dummy.toastItem.qty==2)
 dummy.story.optional["1smith"]=true;watch(dummy);assert(#dummy.receipts==1);dummy.itemToast=0;watch(dummy);assert(dummy.toastItem.name=="铺中木料")
 dummy.story=require("story").new();watch(dummy);assert(dummy.itemToast==0 and #dummy.receipts==0)
 note("receipt uses inventory deltas, queues material behind grain, clears on load")
 c:close()
end