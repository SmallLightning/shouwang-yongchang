local D=require("Dora")
local A=D.App
local People=require("CombatPeople")
local Gates=require("GateDefense")
local Walls=require("FortWallPhysics")
return function(dir)
 A.fullScreen=true;D.sleep(.55)
 assert(A.bufferSize.width==2560 and A.bufferSize.height==1440)
 local c=require("CamCampaign").new(function()end,dir.."/b1.sav")
 local g,t=c.g,c.tactics
 local logs={}
 local function note(s)
  logs[#logs+1]=s;D.Content:save(dir.."/b1.log",table.concat(logs,"\n"))
 end
 local function frame(args)
  D.sleep()
  local q={right=0,forward=0,dx=0,dy=0,wheel=0}
  for k,v in pairs(args or {}) do q[k]=v end
  c:tick(1/60,q,true)
 end
 local function shot(id)
  D.sleep();D.sleep();A:saveScreenshot(dir.."/"..id..".tga");D.sleep(.15)
 end
 local function skip()
  if c.h.dir.active then c.h.dir:finish("review");c:finishScene() end
  c.calendar.active=false;c.calendar.root.visible=false;c.calendarDay=g.story.day;c.calendarStory=g.story
 end
 local function fight(beforeStart)
  c:title();c:selectChapter("chapter4");skip()
  local s=g.story;s.step=29;s.day=8;skip()
  c.h.ui:setPage("hud");s.optional.spotSkip=true
  assert(s:act("uncle") and s:finishTalk())
  for i=1,34 do skip();frame() end
  assert(t.b and t.b.fortStage=="fort" and t.b.gates[1])
  t.foldAmount=1;t.folded=true
  if beforeStart then beforeStart(t) end
  assert(t:command("start"));t.b.column=9
  return t.b
 end
 local function enemy(x,z,y,zone)
  return {id=101,team="enemy",zone=zone or 1,kind=2,x=x,z=z,yaw=0,hp=25,maxhp=25,stun=0,cool=0,floorY=y or 0}
 end
 local ok,err=xpcall(function()
  for _,id in ipairs({"SFX_WALL_RUN","SFX_SWORD_PARRY","SFX_WATER_STEP"}) do
   local file=require("AudioBindings")[id];assert(D.Content:exist(file),file)
  end
  local b=fight()
  local m=g.map
  local cell,nx,nz
  for _,v in ipairs(require("WallCells")) do
   local a=math.rad(v[3]);local x,z=math.cos(a),-math.sin(a)
   if v[6]>8 and v[6]%6==4 and Walls.ascent("fort",v[1]+x*1.72,v[2]+z*1.72,0) and not m:waterAt(v[1]+x*1.75,v[2]+z*1.75) and not m:reason(v[1]+x*1.75,v[2]+z*1.75,.25) then cell,nx,nz=v,x,z;break end
  end
  assert(cell,"wall sample")
  local trapped=enemy(cell[1],cell[2])
  b.enemies={trapped}
  local ally=b.allies[#b.allies]
  ally.x,ally.z,ally.floorY=cell[1],cell[2],0
  ally.groundX,ally.groundZ=nil,nil
  local tower=enemy(52.13456,19.5321,2.25)
  b.enemies[2]=tower
  People.ground(b)
  assert(not Walls.solid("fort",tower.x,tower.z),"tower intersection")
  assert(not m:fortDeck(trapped.x,trapped.z) and not m:fortDeck(ally.x,ally.z))
  for _,unit in ipairs(b.allies) do unit.hp=0 end
  local gate=b.gates[1]
  local raider=enemy(gate.x+gate.nx*.8,gate.z+gate.nz*.8)
  b.enemies={raider}
  local inner=enemy(gate.inside[1],gate.inside[2])
  b.enemies[2]=inner
  b.hero.x,b.hero.z=gate.x-gate.nx*12,gate.z-gate.nz*12
  require("ZoneCapture").step(b,18)
  assert(b.capture[1]==0 and b.breaches[1]==0)
  inner.scaledWall=true;require("ZoneCapture").step(b,.5)
  assert(b.capture[1]>.04);b.enemies[2]=nil
  for i=1,60 do People.tick(b,1/60) end
  assert(gate.hp<gate.maxhp and gate.hp>0 and Gates.side(gate,raider.x,raider.z)>0)
  assert(Gates.blocked(b,gate.x+gate.nx,gate.z+gate.nz,gate.x-gate.nx,gate.z-gate.nz,0))
  t.reviewPose={gate.x-gate.nz*4+gate.nx*6,4.8,gate.z+gate.nx*4+gate.nz*6,gate.x,1.4,gate.z}
  for i=1,8 do frame() end
  shot("gate")
  for i=1,1500 do People.tick(b,.04) end
  assert(gate.hp==0 and (c.fx.counts.gate_splinter or 0)>0 and b.breaches[1]>0,("gate %f capture %f breached %d raider %.2f %.2f"):format(gate.hp,b.capture[1],b.breaches[1],raider.x,raider.z))
  assert(b.wallCorrections>=2 and b.phase~="交战","no trapped alive actor at wave end")
  note("PASS two displaced units ejected from solid masonry; closed gate held land capture; ladder bypass, durability attacks, splinters, breach and wave finish")

  b=fight()
  local u=b.units[1];local a=b.allies[u.first]
  for _,actor in ipairs(b.allies) do if actor~=a then actor.hp=0 end end
  u.zone=1;a.floorY=0
  local route=require("march")[1][2]
  local p=route.points[2];a.x,a.z=p[1],p[2];a.groundX,a.groundZ=nil,nil
  local e=enemy(p[1]+.9,p[2],0,2);b.enemies={e}
  assert(b:order(1,2));local eta=u.eta
  for i=1,18 do People.tick(b,.025) end
  assert(u.intercepting and u.eta==eta and (a.attackAt or e.attackAt))
  t.reviewPose={p[1]-3.8,3.3,p[2]+4.1,p[1],.65,p[2]}
  for i=1,8 do frame() end
  shot("intercept")
  e.hp=0;b.column=8
  People.tick(b,.025)
  assert(not u.intercepting and u.eta<eta)
  note("PASS real cross-zone contact pauses battalion ETA, attacks in transit, resumes after threat")

  b=fight()
  local h=b.hero
  b.enemies={enemy(cell[1]+nx*9,cell[2]+nz*9,0,2)}
  b.heroMode=true
  h.x,h.z=cell[1]+nx*1.72,cell[2]+nz*1.72
  t.reviewPose={h.x+nx*4+nz*2,4.2,h.z+nz*4-nx*2,cell[1],1.55,cell[2]}
  frame({jump=true,forward=1,run=true})
  assert(c.wallAscent and c.audio.seen.SFX_WALL_RUN=="playing")
  for i=1,28 do frame({forward=1,run=true}) end
  shot("wallrun")
  for i=1,12 do frame() end
  assert(not c.wallAscent and m:fortDeck(h.x,h.z)==2.25 and math.abs(h.footY-2.25)<.01)
  note("PASS battle sprint + Space wall running preserves feet and lands on existing 2.25H walkable deck")
  local y=t.yaw
  local e=enemy(h.x+.8*math.sin(h.yaw),h.z+.8*math.cos(h.yaw),2.25,2)
  local hp=h.hp
  frame({guard=true})
  assert(c.avatar.clip=="Block" and c.avatar.node.visible and c.avatar.guardBlade and c.avatar.guardBlade.visible and h.guard)
  People.deviceHit(b,e,h,9,false)
  assert(h.hp==hp and e.stun>.4 and b.blocks>0)
  assert(c.audio.seen.SFX_SWORD_PARRY=="playing")
  t.reviewPose={h.x+2.3,3.9,h.z+2.4,h.x,2.85,h.z}
  for j=1,20 do frame({guard=true}) end
  assert(c.avatar.node.elapsed>.12)
  shot("guard")
  note("PASS actual Block animation with HandR weapon; perfect parry prevented damage and stunned enemy")
  local swings=h.swingSerial or 0
  frame({strike=true});assert((h.swingSerial or 0)>swings)
  h.hp=22;b.spirit=100
  t.reviewPose={h.x+3.3,4.3,h.z+3,h.x,h.footY+.55,h.z}
  frame();shot("rally-before")
  frame({rally=true});assert(h.hp==40 and b.spirit<100 and b.rallyUntil>b.clock)
  local visible=false
  for _,effect in ipairs(c.fx.vfx3d.active) do
   if effect.id=="rally_horn" and effect.node.visible then visible=true end
  end
  assert(visible and c.audio.seen.SFX_V3_RALLY=="playing")
  for j=1,19 do frame() end
  shot("rally-flame")
  note("PASS hero swing and Q input, +18 health, native audio and visible 3D rally effect")

  b=fight(function(tactics)
   assert(tactics:command("apparatus","barrier"))
   assert(tactics:command("apparatus","log"))
  end)
  local log=assert(b.devices[1].log)
  frame({interact=true});assert(log.used)
  frame({toggle=true});assert(b.heroMode)
  local climber
  for _,e in ipairs(b.enemies) do if e.transit=="ladder" then climber=e;break end end
  assert(climber)
  local ladder=climber.site
  b.clock=math.max(b.clock,2.5)
  b.hero.x,b.hero.z,b.hero.footY=ladder.cx,ladder.cz,ladder.h
  assert(require("SiegePlay").canPush(b)==ladder)
  frame({interact=true})
  assert(ladder.toppled and b.siege.fallen>0 and not climber.transit)
  note("PASS deploy barrier and rolling log, release with F, switch views with V, and use F to topple a live ladder")
  c:title();c:selectChapter("chapter4");skip();c.h.ui:setPage("hud");g.story.optional.spotSkip=true
  for i=1,5 do frame() end
  g.map.x,g.map.y=cell[1]+nx*1.72,cell[2]+nz*1.72;g.map.z=m:elevation(g.map.x,g.map.y)
  frame({jump=true,run=true});assert(c.wallAscent)
  for i=1,41 do frame() end
  assert(m:fortDeck(m.x,m.y)==2.25 and (c.wallRuns or 0)>=2)
  note("PASS same sprint + Space on ground in exploration climbs to the deck")
  local armory=require("Battalions")
  armory.init(g.story)
  for i=1,3 do assert(armory.assign(g.story,1,i,i,true)) end
  c:openEstate("formation")
  for i=1,6 do frame() end
  local count=0
  for _,item in ipairs(g.uiState.buttonInk) do
   if item.meta and item.meta.icon and item.drawn and (item.id:find("##cell") or item.id:find("##support")) then
    assert(D.Content:exist("icon_"..item.meta.icon..".png"))
    count=count+1
   end
  end
  assert(count>=3,"live battalion icon count "..count)
  shot("battalions")
  assert(require("ChapterAudioRouter").dispatch(c,"SFX_WATER_STEP")=="playing")
  note("PASS three new WAV cues accepted by native AudioSource routes")
  note(("PASS native battalion grid drew %d filled role and support icons"):format(count))
 end,debug.traceback)
 D.Mouse.relativeMode=false;c:close();assert(ok,err)
end
