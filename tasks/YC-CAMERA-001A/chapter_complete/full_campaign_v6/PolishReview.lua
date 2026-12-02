local D=require("Dora")
local A=D.App
return function(dir)
 A.fullScreen=true;D.sleep(.45)
 assert(A.bufferSize.width==2560 and A.bufferSize.height==1440)
 local log={}
 local function note(s) log[#log+1]=s;D.Content:save(dir.."/polish.log",table.concat(log,"\n")) end
 local c=require("CamCampaign").new(function()end,dir.."/review.sav")
 local g,t=c.g,c.tactics
 local function frame(over,draw)
  local i={right=0,forward=0,dx=0,dy=0,wheel=0}
  for k,v in pairs(over or {}) do i[k]=v end
  D.sleep();g.uiState.auditActions={};g.uiState.auditRects={};c:tick(1/60,i,draw~=false)
 end
 local function shot(id)
  D.sleep();D.sleep();A:saveScreenshot(dir.."/"..id..".tga");D.sleep(.15)
 end
 local function settle()
  if c.h.dir.active then c.h.dir:finish("review");c:finishScene() end
  c.calendar.active=false;c.calendar.root.visible=false;c.calendarDay=g.story.day;c.calendarStory=g.story
 end
 local function fight(ch,step,day,who)
  c:selectChapter(ch);settle();local s=g.story;s.step=step;s.day=day;settle()
  c.h.ui:setPage("hud");s.optional.spotSkip=true
  assert(s:act(who) and s:finishTalk())
  for j=1,35 do settle();frame() end
  if t.tutorial then t:command("guideSkip") end
  assert(t.b and t.b==s.battle)
  return t.b
 end
 local ok,err=xpcall(function()
  local geom=require("FortSurface");local m=g.map
  for _,f in ipairs({{"chapter3",23,6,"keeper","works"},{"chapter3",25,7,"uncle","raised"},{"chapter4",29,8,"uncle","fort"}}) do
   local b=fight(f[1],f[2],f[3],f[4]);assert(b.fortStage==f[5],tostring(b.fortStage))
   local p=require("CombatPeople")
   local tested=0
   for zone=1,3 do
    for _,a in ipairs(b.allies) do
     local u=b.units[a.squad];local orig=u.zone;u.zone=zone
     local pos=p.home(u,a.slot);local y=m:fortDeck(pos.x,pos.z) or 0
     assert(y>0 or (not m:waterAt(pos.x,pos.z) and not m:reason(pos.x,pos.z,.26)),"station water/obstacle "..f[5].." "..zone.." "..a.slot);local shell=m:fortDeck(pos.x,pos.z,.23) or 0
     assert(y>=shell-.001,("edge intersection %s %d %d %.2f/%.2f"):format(f[5],zone,a.slot,y,shell))
     u.zone=orig;tested=tested+1
    end
   end
   for _,l in ipairs(c.v6Lamps) do if l.tags=="wall" then assert(l.mounted and math.abs(l.mount.y-.26-(m:fortDeck(l.n.x,l.n.z) or -9))<.02,"torch "..f[5]) end end
   for _,n in ipairs(t.field.ladderMarkers) do assert(math.abs(n.y-.025-(m:fortDeck(n.x,n.z) or -9))<.02,"ladder marker") end
   note("PASS "..f[5].." "..tested.." formation slots; all mounted torches and ladder warnings on measured surfaces")
   if f[5]=="raised" then
    local pad=t.field.pads[3];local a=b.allies[b.units[3].first];t.reviewPose={a.x-4,8.5,a.z-4,a.x,.6,a.z}
    t.folded=true;t.foldAmount=1;for j=1,10 do frame() end;shot("riverside")
    local l;for _,o in ipairs(c.v6Lamps) do if o.tags=="wall" and o.mount.visible then l=o.mount;break end end
    assert(l,"mounted torch");t.reviewPose={l.x+2.8,l.y+1.4,l.z+3.4,l.x,l.y+.15,l.z};frame();shot("torch")
    local a=t.field.ladderMarkers[2];assert(a);t.reviewPose={a.x+3,a.y+2,a.z+4,a.x,a.y,a.z};frame();shot("warning")
   end
   if f[5]=="fort" then
   local lamp
   for _,o in ipairs(c.v6Lamps) do if o.tags=="wall" and o.n.visible then lamp=o end end
   if lamp then
    t.folded=true;t.foldAmount=1;for j=1,10 do frame() end
    local v=geom.nearest(lamp.n.x,lamp.n.z,f[5]);local a=math.rad(v[3])
    local x,z=math.cos(a),-math.sin(a)
    t.reviewPose={v[1]+x*3.5,lamp.n.y+2.7,v[2]+z*3.5,v[1],lamp.n.y-.05,v[2]}
    frame();shot("lit");t.reviewPose=nil;t.folded=false;t.foldAmount=0
   end
  end
  if f[5]~="fort" then c:title() end
  end
  local b=t.b;local h=b.hero
  for z=1,3 do frame({zone=z});assert(t.zone==z,"zone hotkey "..z) end
  t:observe(3);t.intelUntil=A.totalTime+5;frame();shot("intel")
  g.story.optional.spotSkip=nil;g.story.optional.spotdeploy=nil
  frame({squad=1});frame();frame({fold=true});frame();frame();shot("guide");g.story.optional.spotSkip=true
  assert(t:command("start"));frame({toggle=true});assert(b.heroMode)
  local mouse=require("ActionMouse");local locked=mouse.update(c,false);D.sleep()
  note(("lock=%s native=%s focus=%s dir=%s day=%s home=%s menu=%s build=%s modal=%s road=%s overlay=%s pending=%s phase=%s"):format(tostring(locked),tostring(D.Mouse.relativeMode),tostring(c.h.ui:ownsWorld()),tostring(c.h.dir.active),tostring(c.calendar.active),tostring(c.homeMenu),tostring(c.menu),tostring(c.buildMode),tostring(g.uiState.modal),tostring(g.uiState.roadText),tostring(g.uiState.overlay),tostring(g.uiState.settings.pending),b.phase))
  assert(locked and D.Mouse.relativeMode,"engine relative-mode gate")
  local yaw=t.tyaw;frame({lockedLook=true,drag=true,dx=26,dy=8});assert(t.tyaw~=yaw)
  assert(not mouse.update(c,true) and not D.Mouse.relativeMode)
  c.h.ui:setPage("inventory");assert(not mouse.update(c,false));c.h.ui:setPage("hud");assert(mouse.update(c,false))
  frame({strike=true});assert((h.swingSerial or 0)>0)
  frame({guard=true});assert(h.guard)
  local incoming=b.enemies[1];local ox,oz=incoming.x,incoming.z
  incoming.x,incoming.z=h.x+.8*math.sin(h.yaw),h.z+.8*math.cos(h.yaw)
  local hp,blocks=h.hp,b.blocks
  require("CombatPeople").deviceHit(b,incoming,h,5,true)
  assert(h.hp==hp and b.blocks==blocks+1 and incoming.stun>=.44,"front parry")
  incoming.x,incoming.z=ox,oz
  note("PASS timed frontal RMB guard parried the combat damage callback, stopped damage and staggered the attacker")
  note("PASS relative-mode lock, delta rotates, Alt releases, open panel releases, LMB strike/J and RMB guard/K intents")
  g.story.optional.spotSkip=nil;g.story.optional.spotlive=nil
  for j=1,8 do
   frame()
   if c.spotKey=="live6" then break end
   assert(g.uiState.auditActions["下一步##spot"])()
  end
  assert(c.spotKey=="live6");shot("alt");mouse.update(c,true);frame({freeCursor=true});frame();g.story.optional.spotSkip=true
  local startX,startZ=t.field.pads[1][1]-7,t.field.pads[1][2]+9
  for dx=0,18,3 do
   local candidate=startX-dx
   local clear=true
   for xx=-3,3 do for zz=-2,9 do
    if m:reason(candidate+xx,startZ+zz,.27) or m:fortDeck(candidate+xx,startZ+zz,.3) then clear=false end
   end end
   if clear then startX=candidate;break end
  end
  h.x,h.z,h.yaw=startX,startZ,0
  local e=b.enemies[1];e.transit=nil;e.x,e.z=startX,startZ+1;e.hp=40;e.maxhp=40
  local sx,sz=h.x,h.z;local old=e.hp
  for j=1,13 do frame({skillDash=j==1}) end
  local distance=((h.x-sx)^2+(h.z-sz)^2)^.5
  assert(distance>4.88 and distance<=5.05 and e.hp<old,"dash distance="..distance.." hp="..e.hp)
  local cd=h.dashArtReady;frame({skillDash=true});assert(h.dashArtReady==cd)
  note(("PASS E travel %.2fH; damaged real soldier; recast rejected until 6s"):format(distance))
  e.x,e.z=h.x+.8,h.z;e.hp=40;e.boss=true;e.posture=15;e.guardOpening=true;b.boss=e
  t.reviewPose={h.x+2.4,2.1,h.z+3.8,h.x,.65,h.z}
  frame({skillWhirl=true});for j=1,10 do frame() end
  assert(e.posture<=6 and e.hp<40 and h.whirlReady>b.clock+9 and h.armorUntil>b.clock and (c.fx.counts.combo_heavy or 0)>0)
  shot("skills");note("PASS R 360 strike, stun armor, 10s cooldown, boss posture "..e.posture..", native Effekseer handles")
  mouse.update(c,true);t.reviewPose=nil
  -- Choose a real wall section with a clear lower landing. Drive the same jump and movement input as the player.
  local cell,nx,nz
  for _,v in ipairs(require("WallCells")) do
   local a=math.rad(v[3]);local x,z=math.cos(a),-math.sin(a)
   if v[6]>8 and v[6]%6==4 and not m:reason(v[1]+x*2.8,v[2]+z*2.8,.25) and (m:fortDeck(v[1],v[2]) or 0)>1.5 and not m:fortDeck(v[1]+x*2.8,v[2]+z*2.8) then cell,nx,nz=v,x,z;break end
  end
  assert(cell,"clear ground beyond actual wall");h.x,h.z=cell[1]+nx*1.2,cell[2]+nz*1.2
  local top=m:elevation(h.x,h.z);assert(top>1.5)
  local yaw=math.atan(-nx,-nz);t.yaw,t.tyaw=yaw,yaw
  t.reviewPose={h.x-nz*3+nx*4,3.9,h.z+nx*3+nz*4,h.x+nx,1.2,h.z+nz}
  local airborne=false
  local function ledgePose()
   -- Look back from the landing side to keep the parapet behind the actor.
   local y=h.footY or m:elevation(h.x,h.z)
   t.reviewPose={h.x+nx*4+nz*2,y+2.8,h.z+nz*4-nx*2,h.x,y+.55,h.z}
   c.h.r:look(t.reviewPose)
  end
  frame();ledgePose();shot("edge")
  for j=1,88 do
   frame({jump=j==1,forward=1,run=true})
   if not airborne and m:elevation(h.x,h.z)<.2 and (c.air or 0)>.8 then airborne=true;ledgePose();shot("air") end
  end
  assert(airborne and not c.airAge and m:elevation(h.x,h.z)<.2,"ledge did not land")
  ledgePose();shot("land");note(("PASS active battle Space crossed %.2fH drop; water=%s, landed at %.2f %.2f"):format(top,tostring(m:waterAt(h.x,h.z)),h.x,h.z))
  -- Test a real shore crossing separately from the fortress drop.
  c:title();c:selectChapter("chapter3");settle();c.h.ui:setPage("hud");g.story.optional.spotSkip=true
  local bankX,bankZ,dx,dz
  for _,p in ipairs(require("village_data").riverLine) do
   if bankX then break end
   for j=0,15 do
    local a=j*math.pi/8;local vx,vz=math.cos(a),math.sin(a)
    for r=1,12,.25 do
     local x,z=p[1]+r*vx,p[2]+r*vz
     if not m:waterAt(x,z) and not m:reason(x,z,.27) and m:waterAt(x-1.4*vx,z-1.4*vz) and not m:fortDeck(x,z,.3) and m:bridgeHeight(x,z)<.01 then
      bankX,bankZ,dx,dz=x,z,-vx,-vz;break
     end
    end
    if bankX then break end
   end
  end
  assert(bankX);m.x,m.y=bankX,bankZ
  local cam=c.h.r
  local syaw=math.atan(-dx,-dz);cam.yaw=syaw;cam.goal.yaw=syaw
  local jumped,wet=false,false
  for j=1,90 do
   frame({jump=j==1,right=0,forward=1,run=true})
   jumped=jumped or (c.air or 0)>.3
   if jumped and not c.airAge and m:waterAt(m.x,m.y) and m:bridgeHeight(m.x,m.y)<.01 then
    for k=1,12 do frame({forward=1,run=true}) end;assert(m:waterAt(m.x,m.y));c.h.r:look({m.x+2.8,2.2,m.y+3.4,m.x,.45,m.y});shot("water");wet=true;break
   end
  end
  assert(wet,("shore jump start %.2f %.2f end %.2f %.2f jumped %s"):format(bankX,bankZ,m.x,m.y,tostring(jumped)))
  note("PASS exploration Space + sprint from dry bank into actual river, landed in water-walk zone")
 end,debug.traceback)
 D.Mouse.relativeMode=false;c:close();assert(ok,err)
end