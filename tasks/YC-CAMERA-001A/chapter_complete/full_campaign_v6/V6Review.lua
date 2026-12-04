local D=require("Dora")
local A=D.App
return function(mode,dir)
 local film=mode=="v6Film" or mode=="v6WaterFilm"
 A.fullScreen=not film
 if film then A.winSize=D.Size(1920,1080) end
 D.sleep(.6)
 assert(A.bufferSize.width==(film and 1920 or 2560) and A.bufferSize.height==(film and 1080 or 1440),"unexpected framebuffer")
 local logs,clips={},{};local number=0
 local function note(s) logs[#logs+1]=s;D.Content:save(dir.."/review.log",table.concat(logs,"\n")) end
 local c=require("CamCampaign").new(function()end,dir.."/review.sav")
 local g=c.g;local map=g.map
 local input={right=0,forward=0,dx=0,dy=0,wheel=0}
 local function tick()
  D.sleep();g.uiState.auditActions={};g.uiState.auditRects={};c:tick(1/30,input,true);if c.reviewPose and not c.tactics.b then c.h.r:look(c.reviewPose) end
 end
 local function scene(id,n,fn)
  note("scene "..id);local begin=number+1
  for j=1,n do
   if fn then fn(j,n) end;tick()
   if film then number=number+1;A:saveScreenshot(("%s/f%05d.tga"):format(dir,number)) end
   if j==math.ceil(n*.55) and id~="execution" or id=="execution" and j==8 then A:saveScreenshot(dir.."/"..id..".tga") end
  end
  clips[#clips+1]=("%s,%d,%d"):format(id,begin,number)
  D.Content:save(dir.."/clips.csv","scene,first,last\n"..table.concat(clips,"\n"))
 end
 local function skipCalendar()
  c.calendar.active=false;c.calendar.root.visible=false;c.calendarDay=g.story.day;c.calendarStory=g.story
 end
 local function chapter(key)
  c.reviewPose=nil;c:selectChapter(key);skipCalendar();g.story.optional.spotSkip=true;c.h.ui:setPage("hud")
 end
 local function finish()
  if c.h.dir.active then c.h.dir:finish("复验镜头收尾");c:finishScene() end
 end
 local function place(x,z)map.x,map.y=x,z;map.z=map:elevation(x,z);g.vx,g.vz=0,0;g.route=nil end
 local function look(x,y,z,tx,ty,tz)c.reviewPose={x,y,z,tx,ty,tz} end
 local ok,err=xpcall(function()
  if mode=="v6Water" or mode=="v6WaterFilm" then
   chapter("chapter2");finish();skipCalendar();g.story.page="探索"
   local river=require("village_data").riverLine
   local k=math.floor(#river*.38);local start=river[k]
   place(start[1],start[2])
   local shot,contacts,sides=false,0,{}
   for i=1,300 do
    local goal=river[k+1]
    local dx,dz=goal[1]-map.x,goal[2]-map.y
    local distance=math.sqrt(dx*dx+dz*dz)
    if distance<.30 then
     k=k+1;goal=river[k+1];dx,dz=goal[1]-map.x,goal[2]-map.y
     distance=math.sqrt(dx*dx+dz*dz)
    end
    local yaw=c.h.r.yaw;local co,si=math.cos(yaw),math.sin(yaw)
    input.right,input.forward=(dx*co-dz*si)/distance,(-dx*si-dz*co)/distance
    look(map.x+1.75,1.22,map.y+2.6,map.x,.32,map.y);tick()
    if film then A:saveScreenshot(("%s/f%05d.tga"):format(dir,i)) end
    if c.waterTapCount>contacts then
     contacts=c.waterTapCount;sides[c.lastWaterTap]=true
     assert(map:waterAt(map.x,map.y) and map:bridgeHeight(map.x,map.y)<=0)
     note(("%s speed %.3f"):format(c.lastWaterTap,g.motion.speed))
    end
    if not shot and contacts>=3 then
     for _,n in ipairs(c.waterWakeNodes) do if n.visible and n.scaleX>.37 and n.scaleX<.68 then
      shot=true
      D.sleep();A:saveScreenshot(dir.."/water.tga");D.sleep(.12)
      if not film then
       local visible={};for j,w in ipairs(c.waterWakeNodes) do visible[j]=w.visible;w.visible=false end
       D.sleep();D.sleep();A:saveScreenshot(dir.."/water-off.tga");D.sleep()
       for j,w in ipairs(c.waterWakeNodes) do w.visible=visible[j] end
      end
      break
     end end
    end
    if shot and contacts>=4 then break end
    assert(k<#river-1,"water reach ended")
   end
   assert(shot and contacts>=4 and sides.WATER_TAP_L and sides.WATER_TAP_R,"insufficient actual water clip contacts")
   note("PASS continuous input water ring births "..contacts)
   return
  end
  if mode=="v6Probe" then
   chapter("chapter2");local p=g:target("merchant").point
   for j=1,40 do tick() end
   for j=1,5 do
    if j==2 then c.hazeNode.visible=false elseif j==3 then c.weatherRoot.visible=false elseif j==4 then g.root.visible=true elseif j==5 then c.weatherRoot.visible=true end
    note("world "..tostring(g.root.visible).." haze "..tostring(c.hazeNode.visible).." pose "..table.concat(c.h.r.pose,","))
    c.h.r:look({p[1]+5,4,p[2]+5,p[1],.5,p[2]});D.sleep();D.sleep();A:saveScreenshot(dir.."/probe"..j..".tga");D.sleep(.10)
   end
   return
  end
  g.story:advanceIntro();input.interact=true
  for j=1,950 do tick();if (c.fx.counts.jade_converge or 0)>0 then break end end
  input.interact=false;assert((c.fx.counts.jade_converge or 0)>0,"prologue missing")
  scene("jade",100);finish();c:title()
  chapter("chapter1");local s=g.story
  while s.page=="声明" or s.page=="序章" or s.page=="命名" do s:advanceIntro("") end
  finish();skipCalendar();s.step=1;s.day=1;s.optional.spotSkip=nil
  local dock=g:target("boat").point;place(dock[1],dock[2]);scene("guide",149)
  s.optional.spotSkip=true;c:openEstate("formation");scene("formation",120);c.homeMenu=nil
  chapter("chapter2");s=g.story;finish();skipCalendar()
  look(54,4.8,70,79,2,88);scene("sunset",175,function(j)look(54+j*.018,4.8+j*.003,70,79,2,88)end)
  assert(c.atmosphere=="sunset",tostring(c.atmosphere))
  chapter("chapter1");s=g.story;while s.page=="声明" or s.page=="序章" or s.page=="命名" do s:advanceIntro("") end
  finish();skipCalendar();s.day=2;s.step=5;s.optional.spotSkip=true
  local target=g:target("de").point;place(target[1],target[2]);c.reviewPose=nil
  local nodes=require("story").nodes;for j,node in ipairs(nodes) do if node[2]=="de" and node[1]==2 then s.step=j;break end end
  assert(s:act("de"));for j=1,90 do tick() end;finish();scene("wangde",96)
  if s.page=="交谈" then s:finishTalk() end;finish()
  local river=require("village_data").riverLine;local p=river[math.floor(#river*.39)]
  s.page="探索";place(p[1],p[2]);scene("water",162,function(j)
   local x,z=p[1]+j*.025,p[2];place(x,z);look(x+1.65,1.35,z+2.65,x,.35,z)
  end)
  assert(c.lastWaterTap and c.avatar.swordRig,"rig water contact absent");note("PASS water_walk L/R actual clip: "..c.lastWaterTap)
  chapter("chapter4");s=g.story;finish();skipCalendar();s.step=29;s.day=8;c.calendarDay=8;c.reviewPose=nil
  local roster=require("Battalions");roster.init(s)
  assert(roster.assign(s,1,1,1,true));assert(roster.assign(s,1,2,2,true));assert(roster.assign(s,1,3,3,true))
  assert(s:act("uncle") and s:finishTalk());for j=1,8 do finish();tick() end
  local t,b=c.tactics,s.battle;t:command("guideSkip")
  for w=1,2 do
   assert(t:command("start"));local n=0
   while b.phase=="交战" and n<8000 do if t.orderPrompt then t:command("cancel") end;c:tick(.08,input,false);n=n+1 end
   assert(b.wave==w+1)
  end
  t:observe(2);scene("affinity",90,function()t.intelUntil=A.totalTime+.4 end)
  assert(t:command("start"));local u=b.units[1];local a=b.allies[u.first]
  a.hp=math.max(2,a.maxhp-8);b.spirit=100
  local pp=t.field.pads[u.zone];t.reviewPose={pp[1]+6,4.4,pp[2]+7.3,pp[1],.58,pp[2]}
  scene("support",185,function(j)
   if j==51 then t:command("rally") end
   local center=a.target or a
   t.reviewPose={center.x+2.35,(center.floorY or 0)+2.15,center.z+3.8,center.x,(center.floorY or 0)+.68,center.z}
  end)
  assert(u.drummer and u.medical and u.engineer and u.healAt)
  assert(t.field.supportParts["beat1"] and t.field.supportParts["heal1"] and t.field.supportParts["oil1"])
  note(("PASS field-created support nodes; last actual healing %.3f; arrows launched %d"):format(u.healAt,b.shots))
  t.reviewPose=nil;t:command("fold");t:observe(2);scene("orders",90,function()t.intelUntil=A.totalTime+.4 end)
  if t.liveMap then t:command("fold") end
  local cap=require("ZoneCapture");local zp=t.field.pads[3];local raider
  for _,soldier in ipairs(b.enemies) do if soldier.hp>0 and soldier.zone==3 then raider=soldier;break end end
  if raider then
   for _,soldier in ipairs(b.allies) do if b.units[soldier.squad].zone==3 then soldier.x=zp[1]+9;soldier.z=zp[2]+9 end end
   raider.transit=nil;raider.x=zp[1];raider.z=zp[2]
   for j=1,21 do cap.step(b,.1) end
   t.reviewPose={zp[1]+7,7,zp[2]+9,zp[1],.1,zp[2]};scene("alarm",68)
  end
  t.reviewPose=nil
  local steps=0
  while not b.boss and b.phase=="交战" and steps<5000 do if t.orderPrompt then t:command("cancel") end;c:tick(.08,input,false);steps=steps+1 end
  local boss=assert(b.boss);boss.transit=nil;b.heroMode=true
  local h=b.hero;h.x,h.z=boss.x,boss.z+1.04;h.yaw=math.pi;h.hp=h.maxhp;boss.cool=.08
  t.x,t.z=h.x,h.z;t.yaw=.65;t.tyaw=.65;t.tpitch=.35;t.dist=3.8;t.followDistance=3.8
  scene("sabre",90,function(j)if j==46 then boss.cool=0 end end)
  boss.x,boss.z=h.x,h.z-1.1;boss.hp=math.max(35,boss.hp);boss.posture=5;boss.duel=true;h.yaw=math.pi
  h.chain=4;h.struck=false;h.action="Attack01";h.actionAge=.21;h.cool=.4;h.chainWindow=900
  require("CombatPeople").strike(b);assert(b.execution and b.hitStop==.035 and b.spirit==100)
  scene("execution",60)
  c:title();c:enterEstate(true);finish();skipCalendar();c.h.ui:setPage("hud")
  local home=c.estateScene;local E=require("Estate");local e=E.state(g.story);e.sky=4
  local x,z=home.x,home.z;place(x,z+3);look(x+8,4.4,z+9,x,.6,z);scene("night",175,function(j)look(x+8-j*.022,4.4,z+9,x,.6,z)end)
  assert(c.atmosphere=="night")
  e.coins=40
  for id=1,3 do assert(E.act(g.story,"buyFurn",id));assert(E.act(g.story,"place",id,{id=id,rot=0})) end
  assert(e.rank==2 and E.elegance(e)==9);assert(E.act(g.story,"buyFurn",13))
  assert(E.act(g.story,"plant",1,1));assert(E.act(g.story,"water",1));e.clock=e.clock+23;assert(E.act(g.story,"harvest",1))
  assert(c:estateAction("crab"));e.order=6;local p=home.restaurant;place(p[1],p[2]);look(p[1]+4,2.8,p[2]+4,p[1],.8,p[2]-1)
  c:openEstate("restaurant");scene("kitchen",149)
  local studio=require("HomeStudio");assert(studio.cook(c,"ingredients",6));home.cooking.elapsed=math.pi/2.35;assert(studio.cook(c,"fire") and home.cooking.gold)
  local before=e.coins;assert(studio.cook(c,"serve"));assert(e.coins-before==28 and e.favor==2);scene("serve",72)
  c.homeMenu=nil
  local cell=home.cells[4];assert(E.act(g.story,"place",4,{id=13,rot=0}))
  look(cell[1]+2.8,2.1,cell[2]+3.8,cell[1],.55,cell[2]);scene("court",140)
  local restored={};assert(E.unpack(restored,E.pack(g.story)) and restored.estate.rank==2 and restored.estate.favor==2 and restored.estate.cell4==13)
  note("PASS staged native chapter, dialogue, support roster, break, water contacts, estate purchase/harvest/premium sale/persistence")
 end,debug.traceback)
 c:close();assert(ok,err)
end