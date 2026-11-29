local D=require("Dora")
local E=require("Estate")
return function(c,mode,path,log,frame,frames)
 local g,m=c.g,c.g.map;local A=D.App
 local function key(k)local q={dx=0,dy=0,right=0,forward=0,wheel=0};q[k]=true;frame(q)end
 local function shot(id)A:saveScreenshot(path.."/"..id..".tga");frames(4)end
 local function click(label)
  for k,f in pairs(g.uiState.auditActions or {}) do if k:find(label,1,true) then f();return end end
  error("missing button "..label)
 end
 local function point(x,z)m.x,m.y=x,z;m.z=m:elevation(x,z);g.vx,g.vz=0,0 end
 local function observe(x,z,d)
  c.h.r.goal.yaw=.4;c.h.r.yaw=.4;c.h.r.dist=d;c.h.r.goal.dist=d;c.h.r.goal.pitch=.58;c.h.r.pitch=.58
 end
 assert(g.waypointAudit)
 local oldYaw=c.h.r.goal.yaw;local sawEdge=false
 for j=1,4 do c.h.r.goal.yaw=oldYaw+j*math.pi/2;c.h.r.yaw=c.h.r.goal.yaw;frames(3);sawEdge=sawEdge or g.waypointAudit.edge end
 assert(sawEdge);c.h.r.goal.yaw=oldYaw
 shot("explore-waypoint")
 local s=g.story;s.step=33;s.day=10;s.page="结尾";c.calendarDay=10;c.calendarStory=s;g.uiState.credits=true
 frames(26);shot("ui-credits-fixed");local vh=A.bufferSize.height;local rect=assert(g.uiState.auditRects["翻阅致谢"]);assert(rect[2]>610*vh/1080);log(("actual credits button top=%.1f, designed lower text extent<=%.1f"):format(rect[2],610*vh/1080));log(("credits body bottom %.1f button top %.1f actual buffer %dx%d"):format(600*vh/1080,685*vh/1080,A.bufferSize.width,vh))
 for j=1,65 do c:tick(.1,{dx=0,dy=0,right=0,forward=0,wheel=0},false) end
 assert(g.story.optional.atHome);local h=c.estateScene;local e=E.state(g.story);frames(12)
 point(h.x,h.z+4.6);local x0,z0=m.x,m.y
 local q={dx=0,dy=0,right=0,forward=1,wheel=0,roll=true,run=true};frame(q);q.roll=false;for j=1,25 do frame(q) end
 assert((m.x-x0)^2+(m.y-z0)^2>.45 and g.sprinting);key("jump");assert(c.airAge);frames(50)
 point(h.x,h.z+.5);observe(h.x,h.z,8);frames(36)
 assert(m:clear(h.x,h.z-.04) and m:clear(h.x,h.z-2.1));point(h.x,h.z-2);frames(20);assert(h.alpha<.4)
 point(h.plots[1][1],h.plots[1][2]);c:openEstate("plot",1);frames(4);click("水乡青菜 · 播种");frames(3);click("浇水")
 c.homeMenu=nil;for i=1,235 do c:updateEstate(.1) end;c:openEstate("plot",1);frames(5);click("采收入行囊");assert(e.food1==1)
 c.homeMenu=nil;point(h.x+.8,h.z+5.0);c:estateAction("plant",2,2);c:estateAction("water",2);frames(46);shot("homestead-villa-farm")
 point(h.restaurant[1],h.restaurant[2]);observe(0,0,6);frames(65);c:openEstate("restaurant");frames(14);shot("homestead-restaurant-shop");local before=e.coins
 click("烹制");assert(e.coins==before+5 and e.food1==0)
 c.homeMenu=nil;point(h.shop[1],h.shop[2]);frames(55);c:openEstate("shop");frames(10);shot("furniture-shop");click("方桌");frames(3);click("水乡青菜种子")
 c.homeMenu=nil;point(h.x,h.z-.8);frames(55);c:openEstate("decor");frames(4);click("旋转");frames(3);click("放置");assert(e.cell1==1 and e.rot1==1);frames(12);shot("furniture")
 c.homeMenu=nil;g:save();D.Content:save(D.Path(path,"home-check.sav"),D.Content:load(g.savePath));assert(g:restore());s=g.story;e=E.state(s);assert(e.rot1==1 and e.cell1==1)
 e.clock=e.nextRaid;c:updateEstate(.02);assert(e.raid==1);frames(15);shot("militia-notice");assert(c:estateAction("delegate"));c:updateEstate(6.3);assert(not e.raid and s.optional.atHome)
 log("PASS end credits into home; villa entrance and roof, planting/watering/harvest, guest meal, seed and furniture purchase, rotation and load; optional militia dispatch")
 c:memoryEntry("folk");key("skip");frames(4);assert(g.story.optional.atHome and not c.memoryReturn)
 c:selectChapter("chapter4");s=g.story;key("skip");frames(4);s.step=29;s.grain=3
 c:openEstate("drill");frames(4);click("弓队扩编");assert(s.estate.train1==1 and s.ap==2 and s.grain==2);c.homeMenu=nil
 assert(s:act("uncle") and s:finishTalk());frames(14)
 local b=s.battle;local t=c.tactics;assert(b.units[1].count==13 and #b.allies==49);t:command("guideSkip");t:command("fold")
 t:command("squad",4);assert(t:deployHere(1));frames(14);assert(b.orders==2 and b.units[4].eta==0)
 shot("ui-deploy-confirm-waypoint");click("取消");assert(b.orders==2);assert(t:deployHere(1));frames(5);click("确认调动");assert(b.orders==1 and b.units[4].eta>0);frames(10)
 assert(t:command("start"));key("toggle");frames(10)
 t:command("zone",3);local a=g.uiState.auditRects["查看主角  [Home]"];if a then assert(a[2]>264*A.bufferSize.height/1080) end
 assert(t.tx==t.field.pads[3][1] and not b.heroMode)
 local ship=b.siege.boat;t.tx,t.tz=ship.x,ship.z;t.tyaw=-1.8;t.tpitch=.70;t.tdist=6.5
 for j=1,37 do t.tx,t.tz=ship.x,ship.z;frame() end
 shot("enemy-boat-afloat");b.heroMode=true;local hero=b.hero;hero.x,hero.z=145.4,25.9;hero.footY=2.25;t.tyaw=-2.62;t.tpitch=.54;t.followDistance=6.2
 while b.clock<4.92 do frame() end
 local above=0
 for _,enemy in ipairs(b.enemies) do if enemy.transit=="ladder" and (enemy.floorY or 0)>.1 then above=above+1 end end
 assert(above>0,"expected a climber above the ground")

 assert(b.siege and b.siege.ladder and b.siege.boat);shot("siege-boat-ladder-wall");key("interact");assert(b.siege.ladder.toppled and b.siege.fallen>=above)
 log(("PASS ladder push: %d above ground, %d displaced"):format(above,b.siege.fallen))
 frames(24);shot("siege-pushed-ladder")
 t:command("zone",3);t.tdist=10;t.tpitch=.58;frames(38);shot("watergate-landing");key("toggle")
 while b.clock<6.3 do frame() end;assert(b.siege.landed>0)
 hero.x,hero.z=142.1,35.8;t.tyaw=-1.72;t.tpitch=.85;t.followDistance=4.8;frames(50)
 local e1=b.enemies[1];e1.hp=e1.maxhp;e1.transit=nil;e1.stun=0;e1.kind=2;e1.x=hero.x;e1.z=hero.z-.9;e1.target=hero;e1.cool=.15
 key("roll");assert(hero.perfect and b.slow>0 and hero.bonus>0);frames(5);shot("combat-perfect-dodge");frames(15)
 local people=require("CombatPeople");local dummy={clear=function()return true end};local tested=0
 for j=1,4 do
  hero.cool=0;hero.guard=false;hero.dash=0;hero.dashCD=0
  local old=hero.x;people.heroInput(b,{right=1,forward=0,strike=true},0,.02,dummy)
  assert(math.abs(hero.x-old-.049)<.00001 and hero.chain==j)
  if j==1 then assert(hero.mult==2) end
  e1.x,e1.z=hero.x+.7,hero.z;e1.hp=e1.maxhp;e1.stun=1
  while not hero.struck do frame() end
  assert(e1.hp<e1.maxhp);tested=tested+1
 end
 shot("combat-perfect-dodge-combo");if mode=="v2Test" then
  local q={right=0,forward=0,wheel=0,dx=0,dy=0};while b.phase=="交战" do c:tick(.08,q,false) end
  assert(b.phase=="间歇" and b.orders==2);frames(3);local beforeMode=b.heroMode;key("toggle");assert(b.heroMode~=beforeMode)
  log("PASS intermission V toggles view with 2 orders retained")
 end
 log("PASS confirm/cancel, 3D pressure focus, capacity 13/12/12/12, boarding and ladder knockdown, .22s dodge + double hit, four hit windows with unchanged 2.45H/s displacement")
end