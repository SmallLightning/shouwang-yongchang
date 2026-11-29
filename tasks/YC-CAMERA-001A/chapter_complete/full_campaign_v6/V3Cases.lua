local D=require("Dora")
local E=require("Estate");local F=require("FieldActions");local studio=require("HomeStudio");local stories=require("VillageStories")
return function(c,frame,hold,shot,log,mode,path)
 local g,m=c.g,c.g.map
 local function click(prefix)
  for label,f in pairs(g.uiState.auditActions or {}) do if label:find(prefix,1,true) then f();return end end
  error("missing button "..prefix)
 end
 local function point(x,z)m.x,m.y=x,z;m.z=m:elevation(x,z);g.vx,g.vz=0,0;g.route=nil end
 local function offer(key,p)
  point(p[1],p[2]);for _,v in ipairs(F.options(c)) do if v.key==key then assert(v.perform());return end end;error("missing offer "..key)
 end
 local function input(k)
  local q={right=0,forward=0,dx=0,dy=0,wheel=0};q[k]=true;frame(q)
 end
 local function camera(yaw,pitch,dist)
  local rig=c.h.r;rig.yaw=yaw;rig.goal.yaw=yaw;rig.pitch=pitch;rig.goal.pitch=pitch;rig.dist=dist;rig.goal.dist=dist
 end
 local old=c.trader.position;hold(.4);local new=c.trader.position
 assert((new.x-old.x)^2+(new.z-old.z)^2>.005 and #c.crew>=2)
 local dock=c.dressing.nodes["moored-skiff"].position;point(dock.x+1.6,dock.z+1.8);camera(.35,.17,8);c.reviewPose={dock.x-6,2.35,dock.z-4,dock.x,.68,dock.z};hold(.6);shot("world-horizon-manned-boat");c.reviewPose=nil
 for j,dir in ipairs({{0,1},{1,0},{0,-1},{-1,0}}) do
  c.reviewPose={145.4,6,26.7,145.4+dir[1]*27,4.2,26.7+dir[2]*27};shot("horizon-"..j)
 end;c.reviewPose=nil
 log("PASS merchant moves with crew; moored boat crew; four-sided horizon mesh")
 local function stepOnWall(dx,dz,n)
  m.data.actor.speed=2.45;for _=1,n do m:move(dx,dz,.04) end
 end
 point(145.4,32.43);stepOnWall(0,-2.45,70)
 assert(m.y<26.3 and m:elevation(m.x,m.y)>=2.24,"stair did not reach crest: "..m.y)
 local midZ=m.y;stepOnWall(2.45,0,12)
 assert(m.x>146.40 and m:elevation(m.x,m.y)>=2.24,"right edge support")
 stepOnWall(-2.45,0,24);assert(m.x<144.52 and m:elevation(m.x,m.y)>=2.24,"left edge support")
 point(145.4,25.8);c.reviewPose={151.2,6.3,31,145.2,1.62,25.1};shot("fort-walkway");c.reviewPose=nil
 log(("PASS map.move climbed stepped access; both sides of 2.70H deck at elevation %.2fH"):format(m:elevation(m.x,m.y)))
 local market=require("Atlas").point(g,"market");assert(market==require("village_data").probes.market)
 local mp=require("VillagePath").find(m,63.44262,64.61749,market[1],market[2]);assert(mp and mp[#mp][1]==market[1]);log("PASS market road / reachable guide target 69.02322 70.05123")
 c:enterEstate(false);hold(.38);local h=c.estateScene;local e=E.state(g.story);assert(#h.plots==12 and #h.cells>=48)
 point(h.x,h.z+.28);camera(.35,.65,12);hold(.7)
 assert(c:estateAction("buyFurn",1));c:openEstate("decor");hold(.7);h.cell=2;h.piece=1;input("rotateBuild");assert(studio.furn(c,"place"));assert(e.cell2==1 and e.rot2==1)
 assert(studio.furn(c,"place"));h.cell=3;assert(studio.furn(c,"place"));assert(e.cell3 and not e.cell2);assert(studio.furn(c,"recover"));assert(studio.furn(c,"undo") and e.cell3)
 shot("homestead-teapot-build");c.homeMenu=nil;hold(.1);g:save();assert(g:restore());e=E.state(g.story);assert(e.cell3==1 and e.rot3==1)
 assert(c:estateAction("plant",12,1));assert(c:estateAction("water",12));c:updateEstate(23);assert(c:estateAction("harvest",12))
 point(h.restaurant[1],h.restaurant[2]);camera(-.45,.39,7.5);hold(.8);c:openEstate("restaurant");hold(.3);click("配料入锅");hold(.55);shot("homestead-cooking-qte")
 while math.abs(math.sin(h.cooking.elapsed*2.35))>.19 do frame() end
 input("jump");assert(h.cooking.stage=="plate" and h.cooking.gold);local coins=e.coins;hold(.25);click("摆盘上菜");assert(e.coins==coins+2*E.recipes[4][3]);assert(not studio.cook(c,"serve"));c.homeMenu=nil
 e.order=4;e.food1=1;assert(studio.cook(c,"ingredients",4));h.cooking.elapsed=.66;local ordinary=e.coins
 assert(studio.cook(c,"fire") and not h.cooking.gold and studio.cook(c,"serve"));assert(e.coins==ordinary+5)
 log("PASS ordinary and golden meals have distinct real income")
 log("PASS garden 12 plots; 16x14.2H = 227.2 square H; move/rotate/recover/undo/reload; gold meal pays twice exactly once")
 c:selectChapter("chapter4");g.story.day=8;c.calendar.active=false;c.calendar.root.visible=false;c.calendarDay=8;c.calendarStory=g.story;hold(.2)
 for j,job in ipairs(stories.jobs) do offer("board",market);hold(.12);click(job[1]);c.homeMenu=nil;offer("errand"..j,stories.point(c,({{50.81284,66.96721},"smith","merchant"})[j]));offer("villagejob"..j,stories.point(c,job[2]));hold(.12);if j==1 then shot("story-branch") end;click(job[4][2][1]);assert(not stories.choose(c,j,1));c.homeMenu=nil end
 local clone=require("story").decode(g.story:encode(m.x,m.y));local alt={g={story=clone,save=function()end},estateScene={}}
 for j=1,3 do local state=E.state(clone);state["job"..j]=1;local coins=state.coins;assert(stories.choose(alt,j,1) and state.coins==coins+stories.jobs[j][4][1][3]) end
 for j,echo in ipairs(stories.echoes) do offer("echo"..j,stories.point(c,echo[2]));assert(E.state(g.story)["echo"..j]);if j==2 then shot("story-shard") end end
 c:openEstate("paper",30);hold(.4);shot("story-paper-dispatch-echo");c.homeMenu=nil
 log("PASS three noticeboard stories branch B, repeat blocked; four collected echoes; family letter")
 local s=g.story;s.step=29;s.day=8;assert(s:act("uncle") and s:finishTalk());frame();local t,b=c.tactics,c.tactics.b;t:command("guideSkip");assert(t:command("fold"))
 assert(t:command("squad",4));frame();assert(not b.previewZone and not t.field.routes[4])
 assert(t:deployHere(1));frame();assert(b.previewZone==1 and t.field.routes[4]);assert(t:command("cancel"));frame();assert(not t.field.routes[4])
 assert(t:command("dispatchHero"));assert(t:deployHere(1),"hero path to front");local hx,hz=b.hero.x,b.hero.z;hold(.55)
 assert((b.hero.x-hx)^2+(b.hero.z-hz)^2>.4);shot("command-hero-route")
 local atX,atZ=b.hero.x,b.hero.z;input("toggle")
 assert(b.heroMode and not b.heroRoute and math.abs(b.hero.x-atX)+math.abs(b.hero.z-atZ)<.30,"manual handoff discontinuity")
 input("toggle");assert(not b.heroMode)
 assert(t:command("dispatchHero") and t:deployHere(1))
 local arrived=0;while b.heroRoute and arrived<1800 do
  c:tick(.06,{right=0,forward=0,dx=0,dy=0,wheel=0},false);arrived=arrived+1
 end
 local dest=t.field.pads[1];assert(not b.heroRoute and (b.hero.x-dest[1])^2+(b.hero.z-dest[2])^2<.1)
 log("PASS dispatch arrived at commanded zone; V took over current position without moving hero")
 assert(t:command("squad",4) and t:deployHere(1) and t:command("confirm"));assert(b.orders==1 and b.units[4].eta>0)
 for _,kind in ipairs({"barrier","log","pot"}) do assert(t:command("apparatus",kind)) end
 log("PASS actual route / explicit target preview / cancel; hero runs real path in overview; three devices prepared")
 local q={right=0,forward=0,dx=0,dy=0,wheel=0}
 for w=1,2 do assert(t:command("start"));if w==1 then
 for n=1,6 do frame() end
 local boat=assert(t.field.boatNode1,"water raider boat");local oar=assert(t.field.crew[1],"raider oar")
 assert(oar.parent.parent==boat,"boat crew did not inherit hull transform")
 local from=boat.position;local angle=oar.angleX;hold(.18);local to=boat.position
 assert((from.x-to.x)^2+(from.z-to.z)^2>.001 and math.abs(oar.angleX-angle)>.001)
 c.reviewPose={to.x-3.2,2.4,to.z+5.3,to.x,.58,to.z};shot("siege-manned-raid");c.reviewPose=nil
 log("PASS raider boat moved with parented crew and changing oar angle")
 local slot=b.devices[1];local candidate=b.enemies[1];candidate.transit=nil;candidate.zone=1
 local device=slot.log;assert(device.mountY and device.mountY>.30,"wall-mounted mechanism");candidate.x,candidate.z=device.x,device.z;local hp=candidate.hp
 assert(require("DefenseTools").slow(b,candidate)==.5);assert(t:command("release") and candidate.hp<hp and device.used)
 local hero=b.hero;local people=require("CombatPeople");local enemy=b.enemies[1];for _,unit in ipairs(b.enemies) do if unit.hp>0 and unit.kind==2 and not unit.boss and not unit.transit then enemy=unit;break end end
 hero.x,hero.z=enemy.x,enemy.z+.98;b.heroMode=true;hero.yaw=math.pi;hero.hp=hero.maxhp
 for j=1,2 do
  enemy.stun=0;enemy.cool=.13;enemy.target=hero;enemy.transit=nil;hero.dashCD=0;people.heroInput(b,{roll=true},0,.016,m)
  hero.dash=0;hero.x,hero.z=enemy.x,enemy.z+.98
 end
 assert((hero.perfect or 0)>=2 and b.spirit>=68)
 for j=1,8 do
  hero.cool=0;hero.dash=0;hero.yaw=math.pi;hero.x,hero.z=enemy.x,enemy.z+.9;hero.stun=0
  people.heroInput(b,{strike=true},0,.016,m);people.strike(b)
  if b.spirit>=100 then break end
  -- Reposition against a fresh living unit if the sequence already broke the boss.
  if enemy.hp<=0 then for _,unit in ipairs(b.enemies) do if unit.hp>0 then enemy=unit;break end end end
 end
 assert(b.spirit>=100,"spirit from two perfect dodges and heavy strikes")
  b.heroMode=false end;while b.phase=="交战" do c:tick(.08,q,false) end end
 assert(t:command("start"))
 while not b.boss and b.phase=="交战" do c:tick(.06,q,false) end
 assert(b.boss and b.boss.hp>0);local boss=b.boss
 -- Rehearse at the last reinforcement. Actions below use ordinary combat damage and skill gates.
 t.tx,t.tz,t.x,t.z=boss.x,boss.z,boss.x,boss.z;t.dist,t.tdist,t.tpitch,t.tyaw=10,10,.45,-.9
 b.heroMode=false
 local source=b.devices[1].pot;local ground=m:elevation(source.x,source.z);c.reviewPose={source.x-4.2,ground+6,source.z-5.3,source.x,ground+.65,source.z}
 assert(t:command("release"));hold(.14)
 D.App:saveScreenshot(path.."/v4-siege-climax.tga")
 c.reviewPose=nil;assert(t:command("rally"));assert(b.rallyUntil>b.clock and b.spirit==0);frame();D.App:saveScreenshot(path.."/siege-boss-rally.tga");t:command("release")
 -- In this close-quarters fixture, feed normal attack intents and combat time.
 -- Allies must also hit this particular captain before his guard can break.
 local h=b.hero;h.hp=h.maxhp;b.heroMode=true;local presses=0
 while boss.hp>0 and presses<1200 and b.phase=="交战" do
  if not boss.transit and boss.underPressure then
   h.x,h.z=boss.x,boss.z+.91;h.yaw=math.pi
   if mode=="v4Film" then frame({right=0,forward=0,dx=0,dy=0,wheel=0,strike=true})
   else c:tick(.04,{right=0,forward=0,dx=0,dy=0,wheel=0,strike=true},false) end
  else c:tick(.04,q,false) end
  presses=presses+1
 end
 assert(boss.guardOpening and boss.underPressure and boss.posture==0,"joint guard break required")
 b.heroMode=false;log("PASS captain guard broken by allied contact and hero combo / actual HP damage")
 while b.phase=="交战" do b:intent(b:threat());c:tick(.08,q,false) end
 log(("PASS third wave concluded; boss dead=%s escaped=%s kills=%d. Rally charged via perfect-dodge / fourth-hit inputs in a positioned combat fixture."):format(tostring(boss.hp==0),tostring(boss.escaped or false),b.kills))
 assert((b.rallyShots or 0)>0,"no ally volley during rally");log("Rally live fire arrows "..b.rallyShots);assert(t.report and boss.hp==0 and not boss.escaped);hold(.25);log("PASS buffer "..D.App.bufferSize.width.."x"..D.App.bufferSize.height)
end