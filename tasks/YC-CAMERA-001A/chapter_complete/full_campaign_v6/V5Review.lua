local D=require("Dora")
local A=D.App
return function(mode,dir,root)
 if mode=="v5Dense" then return require("DenseReview")(dir) end
 if mode=="v5Second" or mode=="v5BeforeModal" then return require("SecondReview")(mode,dir) end
 if mode=="v5ArchiveCheck" then
  A.fullScreen=false;A.winSize=D.Size(960,540);D.sleep(.5)
  for j=1,24 do A:saveScreenshot(("%s/f%05d.tga"):format(dir,j));D.sleep();D.sleep() end
  D.sleep(.2);return
 end
 if mode=="v5Perf" then return require("SiegeBenchmark")(dir) end
 if mode=="v5Film" then return require("JourneyTest")("film",dir,root) end
 local q={right=0,forward=0,dx=0,dy=0,wheel=0}
 local lines={}
 local function log(s)lines[#lines+1]=s;D.Content:save(dir.."/run.log",table.concat(lines,"\n"))end
 A.fullScreen=mode=="v5QHD" or mode=="v5Geometry";if not A.fullScreen then A.winSize=D.Size(1280,720) end
 D.sleep(.45)
 local testdir=D.Path(root,"evidence/slots-fixture");if not D.Content:exist(testdir) then D.Content:mkdir(testdir) end
 local c=require("CamCampaign").new(log,D.Path(testdir,"manual.sav"));local g=c.g
 local function render(n)
  for j=1,n do D.sleep();g.uiState.auditActions={};g.uiState.auditRects={};c:tick(.016,q,true) end
 end
 local function shot(name)render(3);A:saveScreenshot(dir.."/"..name..".tga");D.sleep(.15)end
 local function takeClip(name,length,action)
  if mode~="v5Details" then return end
  for j=1,length do
   if action then action(j) end
   render(2);A:saveScreenshot(("%s/detail-%s-%03d.tga"):format(dir,name,j));D.sleep()
  end
 end
 local function press(label)local fn=assert(g.uiState.auditActions[label],label);fn();render(3)end
 local slots=require("SaveSlots")
 local ok,err=xpcall(function()
  if mode=="v5Geometry" then
   local function setup(chapter)
    c:selectChapter(chapter);local s=g.story;s.optional.spotSkip=true
    c.h.ui:setPage("hud");c.calendar.active=false;c.calendar.root.visible=false;c.calendarDay=s.day;c.calendarStory=s
    render(44);return s
   end
   local function fixed(name,pose)
    c.h.r:look(pose);D.sleep();D.sleep();A:saveScreenshot(dir.."/"..name..".tga");D.sleep(.16)
   end
   local s=setup("chapter3")
   fixed("quarry",{30.4,3.4,80,28.7,.55,85.3})
   s=setup("chapter4")
   fixed("gate-peace",{149,2.7,32,148,.9,25.4})
   s.step=29;s.day=8;c.calendarDay=8
   assert(s:act("uncle") and s:finishTalk());render(5)
   local t,b=c.tactics,s.battle;t:command("guideSkip");t:command("fold");render(25);assert(t:command("start"))
   for j=1,48 do c:tick(.08,q,false) end
   render(4);local ladder=assert(b.siege.ladders[2])
   for _,l in ipairs(b.siege.ladders) do
    assert((l.x-l.cx)*l.nx+(l.z-l.cz)*l.nz>=1.45)
   end
   local x,z=ladder.x,ladder.z
   fixed("ladder-exterior",{x+ladder.nx*6+ladder.nz*3,3.9,z+ladder.nz*6-ladder.nx*3,x,1.1,z})
   fixed("gate-war",{149,2.7,32,148,.9,25.4})
   if c.tactics.b then c.tactics:finish() end
   s=setup("chapter4");s.step=31;s.day=9;s.page="纪事";s.film="folk";c.calendarDay=9
   for j=1,202 do c:tick(.08,q,false) end
   fixed("folk-tables",{73.8,7.4,81.65,73,.65,78.5})
   log("PASS quarry, open and wartime gate, three exterior ladder normals, native banquet stage")
   return
  end
  if mode=="v5Dispatch" then
   c:selectChapter("chapter3");local s=g.story;s.step=23;s.day=6;s.optional.spotSkip=true
   c.calendar.active=false;c.calendar.root.visible=false;c.calendarDay=6;c.calendarStory=s;c.h.ui:setPage("hud")
   render(35);assert(s:act("keeper") and s:finishTalk());render(3)
   local t=c.tactics;assert(t:command("dispatchHero") and t:deployHere(2) and t:command("confirm"))
   local frames=0;local longest=0
   while t.pathQuery and frames<6500 do
    D.sleep();c:tick(.016,q,true);longest=math.max(longest,A.deltaTime*1000);frames=frames+1
   end
   assert(t.heroRoute and not t.pathQuery,"route to construction flank unreachable")
   log(("construction dispatch: %d search slices, peak %.2f ms elapsed, largest observed frame %.2f ms"):format(t.pathSlices,t.pathPeak,longest))
   local dest=t.field.pads[2];for j=1,4000 do if not t.heroRoute then break end;c:tick(.04,q,false) end
   assert((t.b.hero.x-dest[1])^2+(t.b.hero.z-dest[2])^2<1)
   log("PASS bounded route search and continuous hero arrival at chapter 3 flank");return
  end
  if mode=="v5Load" then
   for i=1,5 do
    assert(slots.use(g,i,false) and g.story.name=="留影"..i)
    assert(g.story.day==({1,4,6,8,10})[i] and g.story.step==({1,15,21,27,32})[i] and g.story.grain==7+i)
   end
   log("PASS fresh PID decoded all five independent names and checkpoints");return
  end
  if mode=="v5Details" then
   g.story:advanceIntro();q.interact=true
   for j=1,1200 do
    render(1)
    if (c.fx.counts.jade_converge or 0)>0 then takeClip("prologue",18);break end
   end
   q.interact=false;assert((c.fx.counts.jade_converge or 0)>0,"prologue particle trigger missing")
   log("PASS prologue shot entered native converging jade effect");if c.h.dir.active then c.h.dir:finish("专项采样结束") end;c:title()
  end
  c:selectChapter("chapter4");local s=g.story
  c.calendar.active=false;c.calendar.root.visible=false;c.calendarDay=s.day;c.calendarStory=s
  c.h.ui:setPage("hud");render(6)
  shot("spotlight");takeClip("spotlight",18)
  local function frame(name,pose)
   c.h.r:look(pose);D.sleep();D.sleep();A:saveScreenshot(dir.."/"..name..".tga");D.sleep(.10)
  end
  for i=1,5 do press("下一步##spot") end
  assert(s.optional.spotexplore);log("PASS five spotlight exploration steps advanced through real button callbacks")
  s.optional.spotSkip=true;render(3)
  frame("dock-berth",{54.8,2.3,57.7,50.8,.35,54.4})
  if mode=="v5Checks" then
   local settings=g.uiState.settings
   for idx,wh in ipairs({{1280,720},{1600,900},{1920,1080}}) do
    assert(settings:request(idx));D.sleep(.3);assert(A.bufferSize.width==wh[1] and A.bufferSize.height==wh[2])
    assert(settings:finish(true));log("PASS standard viewport "..wh[1].."x"..wh[2])
   end
   assert(settings:request(1));D.sleep(.3);assert(settings:finish(true))
   local map=g.map;local oldX,oldZ=map.x,map.y
   for i,gate in ipairs(c.gatesV5) do
    map.x,map.y=gate.x,gate.z;local commands={}
    require("V5Site").offer(c,commands);local offer=assert(commands[1])
    offer.perform();render(32);assert(gate.fraction<.1 and not map:clear(gate.x,gate.z))
    offer.perform();render(34);assert(gate.fraction>.9)
   end
   map.x,map.y=oldX,oldZ;log("PASS all three gate pairs closed, blocked center then reopened")
  end
  frame("watergate",{159,7,70,162,1.5,53})
  local jade=c.echoProps[1].root.position
  frame("jade-lotus",{jade.x+1.1,jade.y+1.06,jade.z+1.25,jade.x,jade.y+.53,jade.z})
  frame("field-edge",{163,6,9,183,1,-2})
  frame("horizon",{144,13,29,180,8,39})

  local savedDay,savedStep,savedGrain=s.day,s.step,s.grain
  for i=1,5 do
   s.name="留影"..i;s.day=({1,4,6,8,10})[i];s.step=({1,15,21,27,32})[i];s.grain=7+i
   assert(slots.use(g,i,true))
  end
  s.day,s.step,s.grain=savedDay,savedStep,savedGrain
  log(table.concat(slots.cards(g),"\n"));s.name="浮风"
  local map=g.map
  local river=require("RiverTrack");local centre={60,48};log(("river probe %s clear %s collision %s"):format(tostring(map:waterAt(60,48)),tostring(map:clear(60,48)),tostring(map:reason(60,48,.27))))
  assert(map:waterAt(centre[1],centre[2]) and map:clear(centre[1],centre[2]),"water stride")
  map.x,map.y=centre[1],centre[2];map.z=map:elevation(map.x,map.y)
  q.forward=1;render(12);q.forward=0
  assert(c.avatar.swordRig and c.avatar.swordPose=="water_walk","rig water animation")
  local startX,startZ=map.x,map.y
  q.forward=1;q.run=true;q.jump=true;q.roll=true;render(1);q.jump=false;q.roll=false
  local apex,clip=0,false
  for j=1,50 do render(1);apex=math.max(apex,c.air or 0);clip=clip or c.avatar.clip=="Jump" end
  assert(apex>.95 and ((map.x-startX)^2+(map.y-startZ)^2)^.5>2.5 and clip,"sprint jump root and native clip")
  q.run=false;q.forward=0;render(4)
  log(("PASS moving sprint jump: %.2f H apex, %.2f H horizontal"):format(apex,((map.x-startX)^2+(map.y-startZ)^2)^.5))
  local wx,wz=map.x,map.y
  q.forward=1;takeClip("water",24);q.forward=0
  map.x,map.y=wx,wz
  local ax,az=map.x,map.y
  c.h.r:look({ax+1.4,1.28,az+2.65,ax,.45,az});D.sleep();A:saveScreenshot(dir.."/waterwalk.tga");D.sleep(.15);log("PASS native rig socket + water_walk")
  c.h.ui:setPage("map");render(4);g.uiState.mapDest="market";render(4)
  press("  沿路前往当前目标 [H]  ");local target=require("Atlas").point(g,"market");local age=0
  while g.route and age<65 do c:tick(.04,q,false);age=age+.04 end
  local dist=((map.x-target[1])^2+(map.y-target[2])^2)^.5
  log(("market approach %.2fs remaining %.2fH"):format(age,dist));assert(dist<1.7)
  local e=require("Estate").state(s)
  local stories=require("VillageStories")
  for j,p in ipairs({{50.81284,66.96721},g:target("smith").point,g:target("merchant").point}) do
   e["job"..j]=1;map.x,map.y=p[1],p[2]
   local offers={};stories.offers(c,offers);local chosen
   for _,o in ipairs(offers) do if o.key=="errand"..j then chosen=o end end
   assert(chosen and chosen.perform() and not chosen.perform())
   local found=false
   for _,item in ipairs(require("BagItems").list(s)) do if item.name==({"河畔家书","试刀记录","托付的王氏族谱"})[j] and item.qty==1 then found=true end end
   assert(found)
  end
  log("PASS all three errand pickups entered classified bag; duplicate pickup rejected")
  c:openEstate("formation");render(4)
  local roster=require("Battalions")
  local fixture=require("story").new()
  local fe=roster.init(fixture)
  local removed=assert(roster.add(fixture));assert(roster.remove(fixture,removed))
  assert(roster.assign(fixture,1,1,0));local supply=roster.pool(fixture)
  assert(supply[1]>0 and roster.assign(fixture,2,9,1))
  assert(roster.assign(fixture,2,1,3,true));assert(not roster.assign(fixture,2,2,3,true))
  local h=require("battle").new(1,fixture);local fighter=h.allies[h.units[2].first]
  fighter.hp=8;assert(h:start());assert(fighter.hp==13,"medic recovery at wave boundary")
  local beforeHP=fighter.hp;require("CombatPeople").deviceHit(h,{team="device",x=fighter.x+1,z=fighter.z},fighter,2,false)
  assert(math.abs(beforeHP-fighter.hp-1.72)<.01)
  log("PASS battalion add, disband, manpower refund, mixed deployment and field medic effects")

  local function conserved()
   local p=roster.pool(s)
   for kind=1,4 do local sum=p[kind]
    for id=1,6 do if e["active"..id]==1 then for j=1,9 do local k,n=roster.slot(e,id,j);if k==kind then sum=sum+n end end end end
    assert(sum==roster.capacity(s,kind))
   end
  end
  local k,n=roster.slot(e,1,1);assert(n>0)
  press("清空此格 · 返还兵力");conserved();press("新增乡勇营")
  press(roster.roles[k].." 余"..n.."##assign"..k);conserved()
  press("待配属##support1");press("急行鼓手 余2##assign1")
  assert(roster.stats(s,5).drummer and roster.stats(s,5).speed>=4.75)
  assert(roster.rename(s,5,"第五试编营"));local restored=require("story").decode(s:encode(map.x,map.y));assert(restored and roster.name(restored.estate,5)=="第五试编营")
  press(roster.name(e,1).."##camp1");press("待配属##support1");press("火油工兵 余2##assign2")
  press("待配属##support2");press("战地医护 余2##assign3")
  shot("formation");takeClip("formation",18);c.homeMenu=nil
  log("PASS template five camps, conserved manpower, services and saved custom name")
  c.h.ui:setPage("codex");render(4);g.uiState.screen.codexTab="图鉴";shot("codex")
  c.h.ui:setPage("pause");render(3);press("选择槽位读取");shot("saves");takeClip("saves",18);g.uiState.screen.slotMode=nil
  c.h.ui:setPage("hud");s.step=29;s.day=8;c.calendarDay=8
  assert(s:act("uncle") and s:finishTalk());render(3)
  local b,t=s.battle,c.tactics
  local function spot(group,count)
   if mode~="v5Checks" then return end
   s.optional.spotSkip=nil;render(3)
   for i=1,count do press("下一步##spot") end
   assert(s.optional["spot"..group]);log("PASS native spotlight "..group)
  end
  spot("deploy",3);t:command("guideSkip")
  assert(#b.units==5 and b.units[1].engineer and b.units[1].medical and b.units[5].drummer)
  local kinds={};for _,a in ipairs(b.allies) do if a.squad==1 then kinds[a.kind]=true end end
  assert(kinds[1] and kinds[2] and kinds[3])
  assert(b.units[1].name==roster.name(e,1) and b.units[5].name=="第五试编营")
  assert(t:command("fold"));assert(t:command("squad",4));assert(t:observe(1) and not t.orderPrompt)
  assert(t:observe(1) and t.orderPrompt and t:command("confirm"))
  assert(b.units[4].eta==0 and b.units[4].zone==1)
  assert(b.units[1].lane~=b.units[4].lane);t:command("zone",1);render(80);shot("folded-multistack")
  assert(t:command("dispatchHero") and not t.unitChosen)
  if mode=="v5Checks" then
   t:command("zone",2);render(90)
   local marker=t.field.zones[2];local v,win=D.View.size,A.visualSize
   local pointer={mx=marker.groundX*win.width/v.width,my=marker.groundY*win.height/v.height,drag=true}
   t:pointer(pointer,true);assert(not t.orderPrompt)
   pointer.drag=false;t:pointer(pointer,true);assert(t.orderPrompt and t.orderPrompt.hero and t.orderPrompt.zone==2)
   log("PASS right-button release picked projected ground beacon")
  else assert(t:deployHere(2) and t.orderPrompt.hero) end
  assert(t:command("confirm"));render(20);t:command("overview");render(75);shot("arrows");takeClip("arrows",18);t:command("zone",1);render(80);shot("zone-signals");t:command("fold");render(35);shot("war-map");t:command("fold");render(30)
  log("PASS single-select, two clicks, hero confirmation, initial zero ETA, split conservation")
  assert(t:command("start"));spot("live",4);b.spirit=100
  for _,u in ipairs(b.units) do if u.zone==3 then u.eta=5;u.path=require("march")[3][1];u.to=1;u.duration=5 end end
  assert(t:command("rally"));assert(b.units[#b.units].militia and b.units[#b.units].zone==3)
  render(6);c:tick(.016,{right=0,forward=0,dx=0,dy=0,wheel=0,jade=true},false)
  assert(t.orderPrompt and t.orderPrompt.jade,"Y did not open confirmation")
  assert(t:command("confirm"));assert(b.phase=="部署" and c.fx.counts.jade_converge)
  assert(t:command("start"));b.rewound=b.wave;b.breaches={7,0,0}
  c:tick(.016,q,false);assert(t.orderPrompt and t.orderPrompt.refill and t:command("confirm"))
  assert(b.phase=="部署" and b.offeredLoss==nil);log("PASS depleted jade compassion branch restored deployment")
  t.folded=true
  c.h.r:look({b.hero.x+1.2,1.7,b.hero.z+2.8,b.hero.x,.65,b.hero.z})
  assert(c.fx:play("jade_converge",b.hero.x,.85,b.hero.z));for _=1,10 do D.sleep() end
  A:saveScreenshot(dir.."/jade.tga");D.sleep(.12)
  if mode=="v5Details" then
   assert(c.fx:play("jade_converge",b.hero.x,.85,b.hero.z))
   for j=1,24 do D.sleep();D.sleep();A:saveScreenshot(("%s/detail-jade-%03d.tga"):format(dir,j));D.sleep() end
  end
  log("PASS in-transit vacant-zone militia, confirmed wave rewind, native jade play")
  for w=1,3 do
   assert(t:command("start"))
   assert(#b.siege.ladders==3)
   for _,boat in ipairs(b.siege.boats) do assert(boat.seats<=6);for _,p in ipairs(boat.path) do assert(map:waterAt(p[1],p[2])) end end
   local timer=0;local trackedBoats=0
   repeat
    c:tick(.08,q,false);timer=timer+.08
    for _,ship in ipairs(b.siege.boats) do if ship.active then
     assert(map:waterAt(ship.x,ship.z),"boat center left water while underway");trackedBoats=trackedBoats+1
    end end
    if t.orderPrompt and t.orderPrompt.failure then t:command("cancel") end
    if w==3 and b.boss and b.boss.hp>0 and not b.boss.transit then
     if not b.boss.duelAt then
      local boss=b.boss;b.heroMode=true;b.hero.x,b.hero.z=boss.x,boss.z+.8;b.hero.hp=b.hero.maxhp
      q.strike=true
     elseif not c.duelShot then
      t.dist=4.5;t.tdist=4.5;t.tpitch=.34;render(12);shot("duel");c.duelShot=true
      if mode=="v5Details" then q.strike=false
       takeClip("duel",44,function(j)
        local e=b.boss;q.strike=j>21;q.roll=e.tellUntil and e.tellUntil-b.clock<=.32
       end);q.roll=false;q.strike=true
      end
     end
    end
   until b.phase~="交战" or timer>250
   if w==1 then spot("interval",1) end
   assert(timer<250);log(("wave %d: %d active ship positions checked on water"):format(w,trackedBoats))
  end
  assert(t.report and c.duelShot);spot("result",1);render(45);shot("settlement");takeClip("settlement",18)
  log(("framebuffer %dx%d"):format(A.bufferSize.width,A.bufferSize.height))
 end,debug.traceback)
 c:close();if not ok then error(err) end
end