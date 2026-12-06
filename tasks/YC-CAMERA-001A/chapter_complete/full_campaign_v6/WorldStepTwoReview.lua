local D=require("Dora")
local A=D.App
local Arch=require("StoneArch")
local Dock=require("DockBerth")
local Book=require("CampaignBook")
local River=require("RiverTrack")
return function(dir)
 A.winSize=D.Size(2560,1440);D.sleep(.60)
 if A.bufferSize.width~=2560 or A.bufferSize.height~=1440 then A.fullScreen=true;D.sleep(.45) end
 assert(A.bufferSize.width==2560 and A.bufferSize.height==1440)
 local c=require("CamCampaign").new(function()end,dir.."/b2.sav")
 local g,m,h=c.g,c.g.map,c.h
 local logs={}
 local function note(t) logs[#logs+1]=t;D.Content:save(dir.."/b2.log",table.concat(logs,"\n")) end
 local function frame(input,dt,draw)
  local q={right=0,forward=0,dx=0,dy=0,wheel=0}
  for k,v in pairs(input or {}) do q[k]=v end
  if draw~=false then D.sleep() end
  c:tick(dt or 1/60,q,draw~=false)
 end
 local function shot(id,pose)
  if pose then h.r:look(pose) end
  D.sleep();D.sleep();A:saveScreenshot(dir.."/"..id..".tga");D.sleep(.15)
 end
 local function settle()
  if h.dir.active then h.dir:finish("review");c:finishScene() end
  c.calendar.active=false;c.calendar.root.visible=false;c.calendarDay=g.story.day;c.calendarStory=g.story
  if c.homeMenu then c.homeMenu=nil end
  h.ui:setPage("hud");g.story.optional.spotSkip=true
 end
 local function point(x,z)
  m.x,m.y,m.z=x,z,m:elevation(x,z);g.vx,g.vz=0,0;g.route=nil
 end
 local function clearPass(mesh,minimum,seen)
  local lo,hi=mesh:getWorldBoundsMin(),mesh:getWorldBoundsMax()
  local s0,s1,t0,t1=math.huge,-math.huge,math.huge,-math.huge
  for _,x in ipairs({lo.x,hi.x}) do for _,z in ipairs({lo.z,hi.z}) do
   local s,t=Arch.localPoint(x,z);s0,s1=math.min(s0,s),math.max(s1,s);t0,t1=math.min(t0,t),math.max(t1,t)
  end end
  if t0<Arch.width*.5 and t1>-Arch.width*.5 and s0<Arch.half and s1>-Arch.half then
   local span=math.max(math.abs(s0),math.abs(s1))
   assert(span<Arch.opening,"boat intersects abutment")
   minimum=math.min(minimum,Arch.soffit(span)-hi.y)
   seen=seen+1
   assert(minimum>.20,("boat clearance %.3f H"):format(minimum))
  end
  return minimum,seen
 end
 local function bridgeCamera()
  local x,z=Arch.world(3.9,-7.9)
  return {x,3.85,z,Arch.x,1.36,Arch.z}
 end
 local ok,err=xpcall(function()
  c:selectChapter("chapter1");settle()
  g.uiState.titleConfirm=nil;g.story.step=2;g.story.day=1;g.story.page="探索";g.story.name="顾溯川"
  for i=1,10 do frame() end
  assert(c.stoneArch.visible and not g.registry.items.main_bridge.node.visible and not c.dressing.nodes["main_bridge-rail"].visible)
  local startX,startZ=Arch.world(-Arch.half-.35,0)
  point(startX,startZ)
  local highest=0
  m.data.actor.speed=5
  for i=1,320 do
   m:move(Arch.ux,Arch.uz,1/60)
   highest=math.max(highest,m.z)
  end
  local arrived=Arch.localPoint(m.x,m.y)
  assert(highest>2.83 and arrived>Arch.half+.20,("bridge crossed %.3f / %.3f"):format(highest,arrived))
  point(Arch.world(-3,0));h.r.yaw=math.atan(-Arch.ux,-Arch.uz);h.r.goal.yaw=h.r.yaw
  local airborne=false
  for i=1,72 do frame({run=true,forward=1,jump=i==1},1/60,false);airborne=airborne or (c.air or 0)>.25 end
  assert(airborne and not c.airAge and Arch.localPoint(m.x,m.y)>1.0,"running jump across bridge")
  local x,z=Arch.world(1,0)
  local ally={hp=12,x=x,z=z}
  require("CombatPeople").ground({surfaceMap=m,allies={ally},enemies={},units={}})
  assert(math.abs(ally.floorY-Arch.deck(1))<.002)
  note(("PASS runnable 22.62H main bridge. Crest %.3fH; native sprint-jump and troop deck support"):format(highest))
  local min,seen,shotBoat=math.huge,0,false
  local before,after=false,false
  for i=1,680 do
   frame(nil,1/60,false)
   local _,t=Arch.localPoint(c.trader.x,c.trader.z)
   before=before or t<-.5;after=after or t>.5
   min,seen=clearPass(c.trader,min,seen)
   min,seen=clearPass(c.crew[1].body,min,seen)
   min,seen=clearPass(c.crew[1].oar,min,seen)
   if not shotBoat and math.abs(t)<.6 then shot("civil-under-arch",bridgeCamera());shotBoat=true end
   if seen>0 and t>4.8 then break end
  end
  assert(before and after and seen>12 and shotBoat,("civil crossing before=%s after=%s samples=%s shot=%s"):format(tostring(before),tostring(after),seen,tostring(shotBoat)))
  note(("PASS living civil boat and moving oar crossed the surveyed river axis. Conservative minimum %.3fH"):format(min))
  local path={length=0}
  for index=113,128 do
   local p=River[index];local prev=path[#path]
   if prev then path.length=path.length+((p[1]-prev[1])^2+(p[2]-prev[2])^2)^.5 end
   path[#path+1]={p[1],p[2],distance=path.length}
  end
  local enemyRoot=D.Node3D();g.root:addChild(enemyRoot)
  local field={root=enemyRoot}
  local b={clock=0,phase="交战",siege={boats={{path=path,depart=0}},ladders={}},enemies={}}
  local siege=require("SiegePlay")
  local enemyHeadroom,samples,show=math.huge,0,false
  c.trader.visible=false
  for j=0,120 do
   b.clock=j*.05;siege.step(b,.05);siege.draw(field,b)
   local boat=assert(field.boatNode1)
   enemyHeadroom,samples=clearPass(boat,enemyHeadroom,samples)
   enemyHeadroom,samples=clearPass(field.crew[1].body,enemyHeadroom,samples)
   enemyHeadroom,samples=clearPass(field.crew[1].oar,enemyHeadroom,samples)
   local _,t=Arch.localPoint(boat.x,boat.z)
   -- The source 2D collision polygon cuts out the entire walkable bridge deck.
   assert(m:waterAt(boat.x,boat.z) or m:bridgeHeight(boat.x,boat.z)>0,"ship left the river crossing")
   if not show and math.abs(t)<.65 then shot("raider-under-arch",bridgeCamera());show=true end
  end
  assert(show and samples>15)
  note(("PASS native raider boat, oarsman and moving oar on a continuous crossing exercise. Minimum %.3fH"):format(enemyHeadroom))
  enemyRoot:removeFromParent();c.trader.visible=true

  point(53.58,54.08)
  for i=1,20 do frame() end
  local sailor=c.dressing.actors.boatman.root
  assert((sailor.x-Dock.station[1])^2+(sailor.z-Dock.station[2])^2<.02)
  assert(c.dressing.nodes["moored-skiff"].z==Dock.skiff[3] or math.abs(c.dressing.nodes["moored-skiff"].z-Dock.skiff[3])<.0001)
  assert(not c.dressing.lineRoot and not h.dir.workRope and m:clear(sailor.x,sailor.z))
  local sx,sz=table.unpack(g:target("boat").point)
  assert(math.abs(sx-sailor.x)+math.abs(sz-sailor.z)<.001)
  shot("secure-berth",{57.0,3.05,55.5,51.1,.48,52.03})
  shot("dock-road",{49.4,3.65,67.4,49.8,.3,57.5})
  note("PASS boatman target points to the real boatman at the timber berth and the old inland rope/post nodes are absent")

  local spawn=require("registry_data").spawn
  point(spawn[1],spawn[2])
  assert(g:guide("boat"),"berth route from arrival")
  for j=1,500 do
   local p=g:target("boat").point
   if (m.x-p[1])^2+(m.y-p[2])^2<1.6^2 then break end
   frame(nil,.025,false)
  end
  assert((m.x-sx)^2+(m.y-sz)^2<1.65^2,"relocated boatman unreachable by guide")
  note("PASS existing arrival-to-boatman guidance reaches the relocated interaction radius")
  local npcs=c.dressing.extras
  local ran=false
  for _,actor in ipairs(npcs) do
   local n=actor.root
   for k=0,7 do
    local a=k*math.pi/4;local vx,vz=math.cos(a),math.sin(a)
    local good=true
    for j=-4,4 do if not m:clear(n.x+vx*j*.52,n.z+vz*j*.52) then good=false;break end end
    if good then
     point(n.x-2.08*vx,n.z-2.08*vz);m.data.actor.speed=5
     local closest=9
     for j=1,70 do
      m:move(vx,vz,1/60)
      closest=math.min(closest,((m.x-n.x)^2+(m.y-n.z)^2)^.5)
     end
     if (m.x-n.x)*vx+(m.y-n.z)*vz>.8 then
      assert(closest>=.688 and closest<.89,("civilian clearance %.3f"):format(closest))
      note(("PASS player steered around a visible civilian. Closest center distance %.3fH"):format(closest))
      ran=true;break
     end
    end
   end
   if ran then break end
  end
  assert(ran,"civilian tangent bypass")

  c:selectChapter("chapter2");settle()
  local s=g.story;s.step=19;s.day=5;s.page="探索";settle()
  local target=g:target("uncle").point
  point(target[1]-.94,target[2]+.45)
  for i=1,8 do frame() end
  assert(Book.wangFallen(s) and not c.dressing.actors.pei.root.visible and not c.dressing.actors.de.root.visible)
  assert(s:act("uncle") and s:finishTalk() and s.film=="sacrifice")
  for i=1,26 do frame(nil,.065,false) end
  shot("remember-date")
  for i=27,100 do frame(nil,.065,false) end
  assert(c.wangMemorial.visible and (c.filmTime or 0)>5)
  shot("remember-together")
  for i=1,90 do frame(nil,.068,false) end
  assert((c.filmTime or 0)>11.3 and not c.wangMemorial.visible)
  shot("oath-at-ancestral")
  for i=1,65 do if s.film then frame(nil,.08,false) end end
  assert(s.step==20 and s.optional.remembrance)
  local function fallen()
   for _,id in ipairs({"pei","de"}) do
    assert(not c.dressing.actors[id].root.visible and not h.s.actors[id].root.visible
       and not g.registry.items[id].node.visible,id.." became visible")
   end
   assert(not c.wangMemorial.visible)
  end
  fallen()
  assert(g:restore() and g.story.optional.remembrance);settle();frame();fallen()
  for _,mode in ipairs({"chapter3","chapter4","epilogue","homestead"}) do
   c:selectChapter(mode);settle()
   for i=1,43 do frame() end
   fallen()
   if mode=="chapter3" then
    local uncle=c.dressing.actors.uncle.root
    local kin=c.templeKin.root
    assert(g:nearest()=="uncle","missing actual story contact at ancestral hall")
    assert(uncle.visible and kin.visible and (uncle.x-kin.x)^2+(uncle.z-kin.z)^2>=1.2^2)
    note(("PASS temple speakers %.3fH apart, no ghost interaction"):format(((uncle.x-kin.x)^2+(uncle.z-kin.z)^2)^.5))
    shot("ancestral-spaced",{uncle.x-3.6,2.75,uncle.z+5.8,uncle.x+.8,.62,uncle.z+.1})
   end
  end
  note("PASS sacrifice film and oath actually displayed; later direct entries and homestead leave both original roles and memorial doubles hidden")
 end,debug.traceback)
 D.Mouse.relativeMode=false;c:close();assert(ok,err)
end
