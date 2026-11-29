local D=require("Dora")
return function(mode,dir)
 local A=D.App;A.fullScreen=true;D.sleep(.5)
 local function note(s)D.Content:save(dir.."/last.txt",s)end
 local c=require("CamCampaign").new(note,dir.."/isolated.sav")
 local g=c.g;local st=g.uiState;local q={right=0,forward=0,dx=0,dy=0,wheel=0}
 local function frame(i)D.sleep();st.auditActions={};st.auditRects={};c:tick(.016,i or q,true)end
 local log={}
 local function pass(msg)log[#log+1]="PASS "..msg;D.Content:save(dir.."/run.log",table.concat(log,"\n"))end
 local function key(action,value)
  local input={right=0,forward=0,dx=0,dy=0,wheel=0};input[action]=value==nil or value;frame(input)
 end
 local function frames(n)for j=1,n do frame() end end
 local function shot(name)frames(3);A:saveScreenshot(dir.."/"..name..".tga");D.sleep(.15)end
 local ok,err=xpcall(function()
  c:selectChapter("chapter1");c.calendar.active=false;c.calendar.root.visible=false;g.story.optional.spotSkip=true
  c.h.ui:setPage("pause");frames(4);assert(st.auditActions["返回主菜单 / 声明页"])();frames(2)
  c.h.ui:setPage("hud");frames(4)
  if mode=="v5BeforeModal" then
   assert(st.modal and not st.auditActions["确认执行"]);shot("orphan-before");D.Content:save(dir.."/run.log","Reproduced modal=true on HUD with no confirm action");return
  end
  assert(not st.modal and not st.screen.confirm and not st.auditActions["确认执行"]);pass("closing pause clears foreground and backdrop")
  c.h.ui:setPage("settings");frames(3);assert(st.settings:request(1));c.h.ui:setPage("hud");frames(3)
  assert(st.modal=="resolution" and st.auditActions["立即恢复"]);key("back");frames(3);assert(not st.modal and not st.settings.pending)
  A.fullScreen=true;D.sleep(.45);pass("resolution survives overlay close with both buttons; Esc reverts")
  local function noGuide()g.story.optional.spotSkip=true end
  c:selectChapter("chapter1");local s=g.story
  while s.page=="声明" or s.page=="序章" or s.page=="命名" do s:advanceIntro("") end
  s.step=1;s.day=1;s.optional.spotSkip=nil
  local dock=g:target("boat").point;g.map.x,g.map.y=dock[1],dock[2]
  if c.h.dir.active then c.h.dir:finish("载入码头") end
  c.calendar.active=false;c.calendar.root.visible=false;c.calendarDay=s.day;c.calendarStory=s
  c.h.ui:setPage("hud");frames(3)
  assert(c.spotKey=="explore1",tostring(c.spotKey));frames(38);shot("key-prompt")
  key("interact");frames(3);assert(s.page=="交谈" or c.h.dir.active,"F did not interact")
  if c.h.dir.active then c.h.dir:finish("结束对话建立镜头") end
  if s.page=="交谈" then assert(s:finishTalk()) end
  for j=1,8 do if c.h.dir.active then c.h.dir:finish("退出对话镜头") end;frame() end
  assert(c.spotKey=="explore2","F / "..tostring(c.spotKey));pass("F on a nearby speaker started actual dialogue and advanced the key guide")
  key("bag");frame();assert(c.h.ui.page=="inventory");c.h.ui:setPage("hud");frames(2);assert(c.spotKey=="explore3")
  key("atlas");frame();assert(c.h.ui.page=="map");c.h.ui:setPage("hud");frames(2);pass("B and M opened real inventory and atlas and progressed tutorial")
  c:selectChapter("chapter4");s=g.story;c.calendar.active=false;c.calendar.root.visible=false;c.calendarStory=s;c.h.ui:setPage("hud");s.step=29;s.day=8;c.calendarDay=8
  assert(s:act("uncle"));frames(2);assert(not st.modal);assert(s:finishTalk());for j=1,8 do if c.h.dir.active then c.h.dir:finish("演出退出回归") end;frame() end
  local t,b=c.tactics,s.battle;assert(t.b==b and c.spotKey=="deploy1",table.concat({tostring(c.spotKey),tostring(t.b==b),tostring(c.h.dir.active),tostring(c.calendar.active),s.page,tostring(s.optional.spotSkip),c.h.ui.page},"|"))
  key("squad",2);frames(2);assert(c.spotKey=="deploy2")
  key("fold");frames(2);assert(t.folded and c.spotKey=="deploy3")
  local dest=b.units[2].zone==1 and 2 or 1
  key("zone",dest);key("order");frames(2);assert(t.orderPrompt and not s.optional.spotdeploy)
  assert(t:command("cancel"));frames(2);assert(c.spotKey=="deploy3");key("order");frames(2)
  assert(t:command("confirm"));frames(2);assert(s.optional.spotdeploy and b.units[2].zone==dest);pass("squad key, M and G guide observed selection, folding, confirmed actual deployment")
  assert(t:command("start"));frames(2);assert(c.spotKey=="live1");key("toggle");frames(2);assert(b.heroMode and c.spotKey=="live2",tostring(c.spotKey))
  key("strike");frames(2);assert((b.hero.swingSerial or 0)>0 and c.spotKey=="live3",tostring(c.spotKey))
  key("roll");frames(2);assert(c.spotKey=="live4",tostring(c.spotKey));b.spirit=0;key("rally");frames(2);assert(c.spotKey=="live4")
  b.spirit=100;key("rally");frames(2);assert(c.spotKey=="live5" and b.rallyUntil>b.clock);frames(45);key("guard");frames(2);assert(c.spotKey=="live6");key("freeCursor");frames(2);assert(s.optional.spotlive);pass("V J Shift Q observed actual camera, swing, dash, charged rally; uncharged Q did not advance")
  noGuide();key("fold");frames(45);assert(t.liveMap and math.abs(t.simScale-.35)<.001)
  local u=b.units[1];dest=u.zone==2 and 3 or 2
  t:command("squad",1);t:observe(dest);key("order");assert(t.orderPrompt)
  local clock=b.clock;frames(20);assert(b.clock>clock and t.orderPrompt,"clock stopped in confirmation")
  local expected=require("march")[u.zone][dest].length/b:marchSpeed(u);local allowances=b.orders
  assert(t:command("confirm"));frames(8);assert(u.to==dest and u.eta>0 and u.eta<expected and b.orders==allowances)
  shot("live-redeploy-slowmo");pass(("live march ETA %.2f game s; scale %.4f, combat runs behind order; intermission allowance preserved"):format(u.eta,t.simScale))
  key("fold");frames(2);assert(not t.liveMap and t.simScale==1)
  t:command("squad",2);frames(35);assert(t.liveDispatch and t.simScale<.352)
  local other=b.units[2];local destination=other.zone==3 and 1 or 3;t:observe(destination);assert(t:observe(destination) and t.orderPrompt)
  assert(t:command("confirm") and other.eta>0 and other.to==destination);pass("folded 3D live dispatch committed via double selection; returning to hero restores realtime")
  t:command("squad",3);local pending=b.units[3];local from=pending.zone
  t:command("zone",from==1 and 2 or 1);assert(t:command("move") and t.orderPrompt)
  key("toggle");frames(2);assert(b.heroMode and t.simScale==1 and not t.orderPrompt and pending.eta==0 and pending.zone==from,"V must cancel unconfirmed live orders")
  pass("V dismisses an unconfirmed order, preserves garrison and returns control at 1x")
  local zone=3;local p=t.field.pads[zone];local e=b.enemies[1]
  for _,enemy in ipairs(b.enemies) do enemy.zone=1 end
  for _,ally in ipairs(b.allies) do local squad=b.units[ally.squad];squad.zone=1;squad.eta=0 end
  e.zone=zone;e.x,e.z=p[1],p[2];e.transit=nil;e.escaped=nil;e.hp=e.maxhp
  b.hero.x,b.hero.z=p[1]+13,p[2]+12;b.heroMode=false;t:command("zone",zone)
  local capture=require("ZoneCapture");capture.reset(b)
  local expectedCore=require("march")[zone][zone].points[1]
  assert(p==expectedCore,"field and simulation must share the current era core")
  local found=0;for _,a in ipairs(b.allies) do if a.hp>0 and b.units[a.squad].zone==zone then found=found+1 end end
  pass(("occupation fixture enemy %s HP %s at %.2f %.2f; core %.2f %.2f; garrison %d; hero %.2f %.2f"):format(e.zone,e.hp,e.x,e.z,expectedCore[1],expectedCore[2],found,b.hero.x,b.hero.z))
  local breaches=b.breaches[zone];for j=1,40 do capture.step(b,.1) end
  assert(math.abs(b.capture[zone]-.4)<.001 and b.breaches[zone]==breaches,("capture=%.4f breaches %d/%d actor %s core %.2f/%.2f"):format(b.capture[zone],b.breaches[zone],breaches,tostring(e.escaped),p[1],p[2]))
  frames(32);assert(t.field.captureRings[zone] and t.field.captureRings[zone].visible,"ring hidden: "..tostring(b.capture[zone]))
  local alert;for id,fn in pairs(st.auditActions) do if id:find("##pressure3") then alert=fn end end
  assert(alert)();assert(t.tx==p[1] and t.tz==p[2])
  shot("zone-capture-alert");local before=b.capture[zone];b.hero.x,b.hero.z=p[1],p[2];capture.step(b,.25);assert(b.capture[zone]<before)
  b.hero.x,b.hero.z=p[1]+13,p[2]+12
  local ally=b.allies[1];local group=b.units[ally.squad];group.zone=zone;group.eta=0;ally.x,ally.z=p[1],p[2];before=b.capture[zone];capture.step(b,.25);assert(b.capture[zone]<before)
  group.zone=1;before=b.capture[zone];capture.step(b,.25);assert(b.capture[zone]>before)
  b.spirit=100;assert(t:command("rally"));local militia=b.units[#b.units];assert(militia.militia and militia.zone==zone)
  before=b.capture[zone];capture.step(b,.25);assert(b.capture[zone]<before,"militia failed to contest");militia.zone=1
  capture.reset(b);for j=1,99 do capture.step(b,.1) end
  assert(b.breaches[zone]==breaches and b.capture[zone]>.98);capture.step(b,.1);assert(b.breaches[zone]==breaches+1 and b.capture[zone]==0)
  for j=1,5 do local a=b.enemies[j];a.x,a.z=p[1],p[2];a.zone=zone;a.hp=10;a.escaped=nil;a.transit=nil end
  for j=1,49 do capture.step(b,.1) end;assert(b.breaches[zone]==breaches+1);capture.step(b,.1);assert(b.breaches[zone]==breaches+2)
  pass("1 attacker = 10s; 5 attackers = 5s; hero, garrison and Q militia reverse capture; alert flies camera; 100% counts only once")
  assert(not st.modal);pass(("native framebuffer %dx%d"):format(A.bufferSize.width,A.bufferSize.height))
 end,debug.traceback)
 c:close();assert(ok,err)
end