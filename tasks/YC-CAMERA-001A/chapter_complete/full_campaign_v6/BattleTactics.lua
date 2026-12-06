local D=require("Dora")
local UI=require("ImGui")
local Field=require("BattleField")
local March=require("march")
local T={};T.__index=T
local function clamp(v,lo,hi)return math.max(lo,math.min(hi,v))end
local function mix(a,b,k)return a+(b-a)*k end
function T.new(c)
 return setmetatable({c=c,zone=1,waveRows={},session=0},T)
end
function T:overview()
 local forts=self.b and (self.b.fortHeight or 0)>0
 if forts then
  -- The gates are spread across opposite banks. Frame their diagonal along screen width.
  self.tx,self.tz,self.tdist,self.tpitch,self.tyaw=91,57,110,1.02,.48
 else self.tx,self.tz,self.tdist,self.tpitch,self.tyaw=95,65,78,.93,.05 end
end
function T:begin(b,stream,updatingFrame)
 -- The chapter fade may still be rendering the previous era on direct entry.
 local stage=self.c:prepareBattleRoutes()
 b.fortStage=stage;b.surfaceMap=self.c.g.map
 require("GateDefense").bind(b,self.c.gatesV5)
 for j,u in ipairs(b.units) do u.fortStage=stage;u.fortIndex=j;require("FortSurface").bind(u,b.surfaceMap) end
 if b.phase=="部署" then
  local people=require("CombatPeople")
  for _,a in ipairs(b.allies) do local unit=b.units[a.squad]
   if unit.eta<=0 then local p=people.home(unit,a.slot);a.x,a.z=p.x,p.z;a.floorY=self.c.g.map:elevation(p.x,p.z) end
  end
 end
 b.nativeFX=function(id,a,minor)
  self.c.fx:play(id,a.x,(a.floorY or a.footY or self.c.g.map:elevation(a.x,a.z))+.65,a.z,minor,a.yaw,a.chain)
 end
 b.sound=function(id) require("ChapterAudioRouter").dispatch(self.c,id) end
 self.liveMap=false;self.liveDispatch=false;self.simScale=1;self.issuedOrders=0;self.rosterPage=1
 self.unitChosen=true;b.unitChosen=true;b.heroSelected=false;self.dispatchHero=false;self.heroRoute=nil;self.orderPrompt=nil;self.folded=false;self.foldAmount=0;self.tutorial=nil
 if not self.c.g.story.optional.r8Guide and not self.c.g.story.optional.spotSkip then self.tutorial=1 end
 self.followDistance=4.5;self.c.airAge=nil;self.c.air=0;D.View.fieldOfView=52
 local march=require("march");local front=march[1][1].points[1]
 local bearing=require("CombatPeople").bearing
 local v=bearing[1]
 local candidates={}
 for _,depth in ipairs({7,8,9}) do for lateral=-5,5 do
  local dx,dz=-v[1]*depth+v[2]*lateral,-v[2]*depth-v[1]*lateral
  local x,z=front[1]+dx,front[2]+dz
  local safety=100
  for n=1,3 do local p=march[n][n].points[1];local d=bearing[n]
   safety=math.min(safety,((x-p[1]-5*d[1])^2+(z-p[2]-5*d[2])^2)^.5)
  end
  candidates[#candidates+1]={dx=dx,dz=dz,score=safety-.14*math.abs(lateral),order=#candidates+1}
 end end
 -- Ranking is independent of the route test. Keep the old scan order for ties.
 table.sort(candidates,function(a,b)
  if a.score==b.score then return a.order<b.order end
  return a.score>b.score
 end)
 local map=self.c.g.map
 local function dryClear(px,pz)
  return map:clear(px,pz) and (not map:waterAt(px,pz) or map:bridgeHeight(px,pz)>0)
 end
 local best
 for _,point in ipairs(candidates) do
  local clear=true
  for j=1,24 do
   if not dryClear(front[1]+point.dx*j/24,front[2]+point.dz*j/24) then clear=false;break end
  end
  if clear then best={front[1]+point.dx,front[2]+point.dz};break end
 end
 if best then b.hero.x,b.hero.z=best[1],best[2] else
  local p=march[4][4].points[1];b.hero.x,b.hero.z=p[1],p[2]
 end
 self.c.log(("rally foot %.2f %.2f | rear offset %.2fH"):format(b.hero.x,b.hero.z,-(b.hero.x-front[1])*v[1]-(b.hero.z-front[2])*v[2]))
 b.day=self.c.g.story.day
 self.b=b;self.before=self.c.g.story:encode(self.c.g.map.x,self.c.g.map.y);self.beforeXY={self.c.g.map.x,self.c.g.map.y};self.report=false;self.leavePrompt=false;self.pendingExit=false;self.aidPulse=0;self.zone=1;self.waveRows={};self.notice=b:forecast();self.session=self.session+1
 local h=self.c.h;self.saved=h.r:snapshot();self.oldpose=h.r.pose
 self.x,self.z,self.yaw,self.pitch,self.dist=96,65,.05,.90,82
 self.tx,self.tz,self.tyaw,self.tpitch,self.tdist=self.x,self.z,self.yaw,self.pitch,self.dist
 if self.c.avatar then self.c.avatar.anchor:removeFromParent(false);self.c.g.root:addChild(self.c.avatar.anchor) end
 b.fortHeight=stage=="fort" and 2.25 or stage=="raised" and 1.55 or stage=="works" and .65 or 0
 self:overview();self.pathQuery=nil;self.lastZone=nil;self.c.dressing:battleMode(true,stream);self.field=Field.new(self.c.g.root);self.field.map=self.c.g.map;self.lod=require("OverviewLOD").new(self.c,self.field)
 -- An entry tick draws once after establishing its camera. Only seed the data its input needs.
 if updatingFrame then self.field:prepareInput(b) else self.field:update(b,1,0) end
 self.blockUntilUp=true;self.pressOwned=false;self.prevLeft=false;self.blend=0
 h.r.mode="battle";h.ui:flush();h.caption.node.visible=false
 self.c.log("tactical enter wave count="..b.waves.." original map and encounter retained")
end
function T:finish()
 if not self.field then self.b=nil;return end
 if self.c.fx then self.c.fx:clear() end
 if self.c.avatar then self.c.avatar.anchor:removeFromParent(false);self.c.actorRoot:addChild(self.c.avatar.anchor) end
 self.reviewPose=nil;if self.lod then self.lod:close();self.lod=nil end;self.c.dressing:battleMode(false);local h=self.c.h;self.field:close();self.field=nil;self.b=nil;self.report=false
 h.r:restore(self.saved);h.ui:flush();self.c.log("tactical exit to chapter step "..self.c.g.story.step)
end
function T:acceptReport()
 if not self.report then return false end
 local g=self.c.g;self:finish()
 if g.story.reviewPending then
  g.story.reviewPending=nil;g.story:advance();g:save();self.c.log("report accepted -> chapter day "..g.story.day)
 end
 if self.c.returnAfterBattle then self.c:resumeEstate() end
 return true
end
function T:canEditFormation()
 local b=self.b
 return b and b.wave==1 and b.phase=="部署" and not b.formationLocked and not self.report and not self.orderPrompt
end
function T:refreshFormation()
 if not self:canEditFormation() then return false end
 local b=self.b
 local formations=require("Battalions")
 local previous={}
 local selected=b.units[b.selected] and b.units[b.selected].id
 for _,u in ipairs(b.units) do previous[u.id]=u end
 b.units=formations.units(self.c.g.story)
 b.selected=1
 for i,u in ipairs(b.units) do
  local old=previous[u.id]
  if old then u.zone=old.zone;u.morale=math.min(u.maxMorale,old.morale+u.maxMorale-old.maxMorale) end
  if u.id==selected then b.selected=i end
  u.fortStage=b.fortStage;u.fortIndex=i;require("FortSurface").bind(u,b.surfaceMap)
 end
 formations.arrange(b)
 local people=require("CombatPeople")
 people.rebuildAllies(b)
 if b.checkpoint then
  local units=formations.units(self.c.g.story)
  local originalZones={}
  for _,u in ipairs(b.checkpoint.units) do originalZones[u.id]=u.zone end
  for i,u in ipairs(units) do
   u.zone=originalZones[u.id] or u.zone;u.fortStage=b.fortStage;u.fortIndex=i
   require("FortSurface").bind(u,b.surfaceMap)
  end
  local snapshot={units=units,surfaceMap=b.surfaceMap}
  formations.arrange(snapshot);people.rebuildAllies(snapshot)
  b.checkpoint.units,b.checkpoint.allies=snapshot.units,snapshot.allies
 end
 b.previewZone=nil;self.rosterPage=math.ceil(b.selected/4);self.notice=b:forecast()
 if self.field then self.field:update(b,self.zone,0) end
 return true
end
function T:command(k,v)
 local b=self.b;if not b then return false end
 if self.orderPrompt then
  local o=self.orderPrompt
  if k=="cancel" then self.orderPrompt=nil;b.previewZone=nil;if self.field then self.field:update(b,self.zone,0) end;return true end
  if k~="confirm" then return false end
  self.orderPrompt=nil;b.previewZone=nil;self.zone=o.zone
  if o.jade then self.liveMap=false;self.liveDispatch=false;self.simScale=1;if o.refill then b.rewound=nil end;b.offeredLoss=nil;return require("CombatPeople").rewind(b) end
  if o.hero then return self:routeHero(o.zone) end
  b.selected=o.squad;k="issued"
 end
 if k=="guideNext" or k=="guideSkip" then
  if not self.tutorial then return false end
  if k=="guideSkip" or self.tutorial==3 then self.tutorial=nil;self.c.g.story.optional.r8Guide=true;self.c.g:save()
  else self.tutorial=self.tutorial+1 end
  return true
 end
 if k=="fold" then
  if self.report then return false end
  if b.phase=="交战" then
   self.liveMap=not self.liveMap;self.liveDispatch=false;self.folded=false
   if self.liveMap then b.heroMode=false;self:overview() else self.simScale=1 end
   return true
  end
  self.folded=not self.folded;return true
 end
 if k=="rewind" and self.report then
  local g=self.c.g;local old=self.before
  local s,x,z=require("story").decode(old);if not s then return false end
  if g.story.optional.r8Guide then s.optional.r8Guide=true end
  self:finish();g.story=s;g.map.x,g.map.y,g.map.z=x,z,g.map:elevation(x,z);g.route=nil;g:save()
  self.c:emit("REWIND_RELEASE");self.c.log("rewind restored pre-encounter resources and chapter step "..s.step);return true
 end
 if k=="exit" then
  if not self.report then self.notice="本场仍在进行，结算后返回探索";return false end
  return self:acceptReport()
 end
 if self.report then return false end
 if k=="dispatchHero" then self.unitChosen=false;self.dispatchHero=true;b.heroSelected=true;b.unitChosen=false;b.previewZone=nil;self.notice=self.dispatchHero and "点一个防区派遣主角" or "已收起派遣";return true
 elseif k=="rally" then return require("DefenseTools").rally(b)
 elseif k=="apparatus" then return require("DefenseTools").place(self,v)
 elseif k=="release" then return require("DefenseTools").release(self)
 elseif k=="home" then b.heroMode=false;self.tx,self.tz,self.tdist=b.hero.x,b.hero.z,12
 elseif k=="squad" and b.units[v] then self.liveDispatch=b.phase=="交战" and not b.heroMode;b.selected=v;self.rosterPage=math.ceil(v/4);self.unitChosen=true;self.dispatchHero=false;b.heroSelected=false;b.unitChosen=true
  local u=b.units[v]
  b.previewZone=(u and u.eta==0 and self.zone~=u.zone and March[u.zone] and March[u.zone][self.zone]) and self.zone or nil
  if self.field then self.field:update(b,self.zone,0) end
  if not b.heroMode then local p=self.field.squads[v];self.tx,self.tz,self.tdist=p.x,p.z,17 end
 elseif k=="zone" and b.zones[v] then self.zone=v;self.intelZone=v;self.intelUntil=D.App.totalTime+2.8
  local u=b.units[b.selected]
  b.previewZone=(self.unitChosen and not self.dispatchHero and u and u.eta==0 and v~=u.zone and March[u.zone] and March[u.zone][v]) and v or nil
  if self.field then self.field:update(b,v,0) end
  b.heroMode=false;local p=self.field.pads[v];self.tx,self.tz,self.tdist=p[1],p[2],20
 elseif k=="move" then
  if self.dispatchHero then self.liveDispatch=b.phase=="交战";self.orderPrompt={hero=true,zone=self.zone,name=self.c.g.story.name};return true end
  if not self.unitChosen then self.notice="先选择需要调动的小队";return false end
  local u=b.units[b.selected]
  if (b.phase~="交战" and b.orders<1) or u.count<=0 or u.zone==self.zone or u.eta>0 then self.notice="当前条件无法调动";return false end
  self.liveDispatch=b.phase=="交战";b.previewZone=self.zone;if self.field then self.field:update(b,self.zone,0) end;self.orderPrompt={name=u.name or b.types[u.kind],squad=b.selected,count=u.count,zone=self.zone,eta=b.phase=="部署" and 0 or March[u.zone][self.zone].length/b:marchSpeed(u)}
  return true
 elseif k=="issued" then
  if not b:order(b.selected,self.zone) then require("ChapterAudioRouter").dispatch(self.c,"UI_ERROR");self.notice="未调动：请检查间歇、余令、当前防区或在途状态";return false end
  self.issuedOrders=self.issuedOrders+1
  self.notice=b.units[b.selected].eta==0 and "战前部署已到位" or ("已调动 · 行军 %.1f 秒"):format(b.units[b.selected].eta);self.ordersLog=("第%d波 · %s → %s"):format(b.wave,b.types[b.units[b.selected].kind],b.zones[self.zone])
 elseif k=="start" then
  if self.c.homeMenu=="formation" or not b:start() then return false end
  self.liveMap=false;self.liveDispatch=false;self.simScale=1
  if self.tutorial then self:command("guideSkip") end
  self.notice=("第 %d 波开始"):format(b.wave)
 elseif k=="aid" then
  if not b:intent(self.zone) then require("ChapterAudioRouter").dispatch(self.c,"UI_ERROR");self.notice="援护尚在冷却，或此区暂无压力";return false end
  self.notice=b.zones[self.zone].."收到援护";self.aidPulse=.65
 elseif k=="focus" then local p=self.field.squads[b.selected];self.tx,self.tz,self.tdist=p.x,p.z,17
 elseif k=="overview" then self:overview()
 else return false end
 self.c:emit("UI_BATTLE_"..k:upper(),tostring(v or ""));return true
end
function T:panel()
 return self.c.g.panelHover
end
function T:camera(dt,i,world)
 local b=self.b;local k=1-math.exp(-dt*12)
 if b.heroMode then
  if world then
   if i.drag then self.tyaw=self.tyaw-i.dx*.006;self.tpitch=clamp(self.tpitch+i.dy*.005,-.05,1.47) end
   self.followDistance=clamp(self.followDistance*math.exp(-i.wheel*.14),2.4,10)
  end
  self.tx,self.tz,self.tdist=b.hero.x,b.hero.z,self.followDistance
 elseif world then
  if i.drag and not self.blockUntilUp then self.tyaw=self.tyaw-i.dx*.006;self.tpitch=clamp(self.tpitch+i.dy*.004,.25,1.38) end
  self.tdist=clamp(self.tdist*math.exp(-i.wheel*.14),7,(b.fortHeight or 0)>0 and 110 or 87)
  local yaw=self.yaw;local speed=self.dist*.7*dt
  local n=math.max(1,math.sqrt(i.right^2+i.forward^2))
  self.tx=clamp(self.tx+speed*(i.right*math.cos(yaw)-i.forward*math.sin(yaw))/n,14,159)
  self.tz=clamp(self.tz+speed*(-i.right*math.sin(yaw)-i.forward*math.cos(yaw))/n,13,102)
 end
 self.x,self.z=mix(self.x,self.tx,k),mix(self.z,self.tz,k)
 self.yaw,self.pitch,self.dist=mix(self.yaw,self.tyaw,k),mix(self.pitch,self.tpitch,k),mix(self.dist,self.tdist,k)
 local r=self.dist*math.cos(self.pitch)
 local ex,ez=self.x+r*math.sin(self.yaw),self.z+r*math.cos(self.yaw)
 local ey=math.max(.65,1+self.dist*math.sin(self.pitch))
 -- Raise the eye over local solids; leave target and bearing under player control.
 local v=D.Vec3
 if ey<12 then self.c.g.native.world:raycast(v(ex,16,ez),v(ex,0,ez),function(_,hit) ey=math.max(ey,hit.y+.65);return true end) end
 local rise=b.heroMode and self.c.g.map:elevation(b.hero.x,b.hero.z) or 0
 local pose={ex,ey+rise,ez,self.x,.7+rise,self.z}
 self.blend=math.min(1,self.blend+dt/.46)
 if self.blend<1 and self.oldpose then local f=self.blend^2*(3-2*self.blend);for j=1,6 do pose[j]=mix(self.oldpose[j],pose[j],f) end end
 local execution=b.execution
 if execution and execution.left>0 then
  local w=math.min(1,(1-execution.left)/.14,execution.left/.23)
  local angle=execution.yaw+.82
  local x,z=execution.x,execution.z
  local y=self.c.g.map:elevation(x,z)
  local close={x+3*math.sin(angle),y+1.45,z+3*math.cos(angle),x,y+.78,z}
  for j=1,6 do pose[j]=mix(pose[j],close[j],w) end
  execution.left=math.max(0,execution.left-dt)
 end
 local impact=b.impact
 if impact and impact.left>0 then
  local wave=math.sin(impact.left*115)*impact.left/.095
  local amount=impact.px*wave*2*self.dist*math.tan(math.rad(D.View.fieldOfView)*.5)/math.max(1,D.App.bufferSize.height)
  for _,j in ipairs({1,4}) do pose[j]=pose[j]+amount*math.sin(impact.yaw);pose[j+2]=pose[j+2]+amount*math.cos(impact.yaw) end
  impact.left=impact.left-dt
 end
 pose=self.reviewPose or pose
 local separation=((pose[1]-pose[4])^2+(pose[2]-pose[5])^2+(pose[3]-pose[6])^2)^.5
 self.field.drawPose=pose
 self.lod:set(separation>(self.lod.active and 49 or 56));self.c.h.r:look(pose)
end
function T:routeHero(z)
 do
  local h,p=self.b.hero,self.field.pads[z]
  local map=self.c.g.map
  h.art=nil;h.guard=false;h.dash=0;h.cool=0;h.struck=true;h.action="Grip"
  self.b.hitStop=nil;self.c.airAge=nil;self.c.air=0;self.c.wallAscent=nil
  self.heroRoute=nil;self.b.heroRoute=nil
  self.pathPeak=0;self.pathSlices=0;self.pathQuery=coroutine.create(function()
   local start=D.App.runningTime
   local function slice()
    if D.App.runningTime-start>.0015 then coroutine.yield();start=D.App.runningTime end
   end
   local nodes=require("VillagePath").dispatch(map,March,h.x,h.z,z,slice)
   if nodes then
    self.heroRoute={points=nodes,i=1,x=h.x,z=h.z};self.b.heroRoute=self.heroRoute
    self.notice=self.c.g.story.name.."正在赶往"..self.b.zones[z]
   else self.notice="此处无可走通路" end
  end)
  return true
 end
end
function T:observe(z)
 self.intelZone=z
 self.intelUntil=D.App.totalTime+3.5
 local now=D.App.totalTime
 local repeated=self.lastZone==z and now-(self.lastZoneAt or -1)<.42
 self.lastZone,self.lastZoneAt=z,now
 self:command("zone",z)
 if repeated then self.lastZone=nil;return self:deployHere(z) end
 return true
end
function T:deployHere(z)
 self:command("zone",z)
 if self.dispatchHero then return self:command("move") end
 if not self.unitChosen then self.notice="先点选一支小队，再选择目的地";return false end
 return self:command("move")
end
function T:pointer(i,world)
 if world and i.drag and not self.rightWasDown then self.rightOrigin={i.mx,i.my} end
 if self.rightOrigin and i.mx and math.abs(i.mx-self.rightOrigin[1])+math.abs(i.my-self.rightOrigin[2])>6 then self.rightOrigin=nil end
 if self.rightWasDown and not i.drag and self.rightOrigin and world then
  local kind,id=self.field:pick(i.mx,i.my,"zone")
  if kind=="zone" then self:deployHere(id) end
 end
 if not i.drag or not world then self.rightOrigin=nil end
 self.rightWasDown=i.drag
 local left=i.left or false
 if not world then self.pressOwned=false;self.blockUntilUp=true end
 if not i.drag and not left then self.blockUntilUp=false end
 if left and not self.prevLeft then self.pressOwned=world and not self.blockUntilUp;self.clickX,self.clickY=i.mx,i.my end
 if not left and self.prevLeft and self.pressOwned and world and i.mx and math.abs(i.mx-self.clickX)+math.abs(i.my-self.clickY)<7 then
  local kind,id=self.field:pick(i.mx,i.my);if kind=="zone" and (self.folded or self.b.phase=="交战" or self.dispatchHero or i.run) then self:observe(id) elseif kind then self:command(kind,id) end
 end
 self.prevLeft=left
end
function T:frame(dt,i,draw)
 local g,h=self.c.g,self.c.h
 if not self.b then if not g.story.battle then return false end;self:begin(g.story.battle,draw,true) end
 local b=self.b
 if self.pathQuery then
  local started=D.App.runningTime;local okay,err=coroutine.resume(self.pathQuery)
  self.pathPeak=math.max(self.pathPeak or 0,(D.App.runningTime-started)*1000);self.pathSlices=(self.pathSlices or 0)+1
  if not okay then self.c.log("route: "..tostring(err)) end
  if coroutine.status(self.pathQuery)=="dead" then self.pathQuery=nil end
 end
 -- Switching back to play dismisses an unconfirmed live order without moving anyone.
 if self.orderPrompt and not self.orderPrompt.jade and b.phase=="交战" and
    (i.toggle or i.fold and self.liveMap) then self:command("cancel") end
 if self.orderPrompt then
  if i.back then self:command("cancel") elseif i.start then self:command("confirm") end
  if b.phase~="交战" or self.orderPrompt and self.orderPrompt.jade then return true end
  i={right=0,forward=0,dx=0,dy=0,wheel=0}
 end
 if i.fold and not self.report then self:command("fold") end
 local dest=self.folded and 1 or 0
 self.foldAmount=self.foldAmount+math.max(-dt/.29,math.min(dt/.29,dest-self.foldAmount))
 local hover=draw and self:panel();local keyboard=h.ui:ownsWorld() and not self.orderPrompt and not self.leavePrompt
 local world=keyboard and not hover
 if self.pendingRewind then self.pendingRewind=false;self:command("rewind");return true end
 if self.pendingTitle then self.pendingTitle=false;self.c:title();return true end
 if world and i.back and not self.report then self.leavePrompt=not self.leavePrompt end
 world=world and (not self.leavePrompt or self.report)
 if self.report and (self.pendingExit or world and (i.interact or i.back)) then
  self.pendingExit=false;return self:acceptReport()
 end
 if self.switchByButton or not self.orderPrompt and not self.report and i.toggle then
  self.switchByButton=nil
  self.liveMap=false;self.liveDispatch=false;self.simScale=1
  b.heroMode=not b.heroMode
  if b.heroMode then
   if g.map:waterAt(b.hero.x,b.hero.z) and g.map:bridgeHeight(b.hero.x,b.hero.z)<=0 then
    local fallback=March[self.zone] and March[self.zone][self.zone] and March[self.zone][self.zone].points[1] or March[4][4].points[1]
    b.hero.x,b.hero.z=fallback[1],fallback[2];b.hero.footY=g.map:elevation(b.hero.x,b.hero.z)
   end
   self.pathQuery=nil;self.heroRoute=nil;b.heroRoute=nil;self.tpitch=.36;b.hero.art=nil;b.hero.action="Grip";b.hitStop=nil
  else self.liveDispatch=b.phase=="交战";b.hero.guard=false;b.hero.art=nil;b.hero.dash=0;b.hero.cool=0;b.hero.struck=true;b.hero.action="Grip";b.hitStop=nil;self.c.airAge=nil;self.c.air=0;self.c.wallAscent=nil;self:overview() end
 end
 if world and i.jade and b.phase=="交战" and b.rewound~=b.wave then self.orderPrompt={jade=true,zone=self.zone};return true end
 local wallDt=dt
 local planning=b.phase=="交战" and not b.heroMode and (self.liveMap or self.liveDispatch)
 self.simScale=planning and .35+(self.simScale-.35)*math.exp(-dt*12) or 1
 dt=wallDt*self.simScale
 if b.heroMode and not self.report then
  local intent=keyboard and i or {}
  if not self.c.wallAscent then require("CombatPeople").heroInput(b,intent,self.yaw,dt,g.map) end
 else
  local h=b.hero;h.dash=math.max(0,(h.dash or 0)-dt);h.dashCD=math.max(0,(h.dashCD or 0)-dt);h.bonus=math.max(0,(h.bonus or 0)-dt)
  if self.heroRoute and b.hero.hp>0 then
   local route=self.heroRoute;local p=route.points[route.i];local hero=b.hero
   local dx,dz=p[1]-hero.x,p[2]-hero.z;local d=(dx*dx+dz*dz)^.5
   local f=math.min(1,dt*4.95/math.max(.001,d))
   hero.x,hero.z=hero.x+dx*f,hero.z+dz*f;hero.footY=g.map:elevation(hero.x,hero.z);hero.yaw=math.atan(dx,dz);hero.action="Run"
   if f==1 then route.i=route.i+1;if route.i>#route.points then self.heroRoute=nil;b.heroRoute=nil;hero.action="Grip" end end
  end
  self:pointer(i,world and not self.liveMap)
 end
 if keyboard then
  if i.rally then self:command("rally") end
  if i.interact and b.phase=="交战" then
   local siege=require("SiegePlay")
   if b.heroMode and siege.canPush(b) then siege.push(b) else self:command("release") end
  end
  if i.squad then self:command("squad",i.squad) end
  if i.zone then self:command("zone",i.zone) end

  if i.start then self:command("start") end
  if i.aid and not b.heroMode then self:command("aid") end
  if i.home then self:command("home") elseif i.focus then self:command("focus") end
  if i.reset then self:command("overview") end
 end
 if i.order and not self.orderPrompt and not self.report and not self.leavePrompt then self:command("move") end
 self:camera(wallDt,i,world and not self.liveMap)
 if not self.report then
  local wave,phase=b.wave,b.phase
  -- Advance the shared story and persist settlement once; exploration geometry stays idle.
  g.ticks=g.ticks+1;g.story:tick(dt);
  if b.phase=="交战" and (b.breaches[1]+b.breaches[2]+b.breaches[3])>=7 and b.offeredLoss~=b.wave then
   b.offeredLoss=b.wave;self.orderPrompt={jade=true,failure=true,refill=b.rewound==b.wave,zone=self.zone}
  end;-- Settlement commits at acknowledgement.
  g.registry.items.player.node.visible=false;g.encounterView.root.visible=false
  if b.gateNotice then self.notice=b.gateNotice;b.gateNotice=nil end
  if b.phase=="交战" and (b.rallyUntil or 0)>b.clock then b.flameAt=nil end
  if phase=="交战" and b.phase~="交战" then
   self.liveMap=false;self.liveDispatch=false;self.simScale=1;self.orderPrompt=nil;b.previewZone=nil
   local row={};for n,loss in ipairs(b.breaches) do row[n]=b.zones[n]..(loss==0 and "守住" or ("失守%d次"):format(loss)) end
   if b.boss and b.boss.hp<=0 then row[#row+1]=b.boss.withdrew and "头目撤离" or b.boss.escaped and "头目突围" or "头目伏诛" end
   self.waveRows[#self.waveRows+1]={wave=wave,text=table.concat(row,"　")}
   self.notice=self.waveRows[#self.waveRows].text
   if not g.story.battle then self.report=true;self.c.log("settled actual step="..g.story.step.." loss="..b.loss) end
  end
 end
 self.lod:update(b,dt);self.field:update(b,self.zone,dt,wallDt);self.field:labels(h.r.pose)
 if self.aidPulse and self.aidPulse>0 then
  self.aidPulse=math.max(0,self.aidPulse-dt);local n=self.field.zones[self.zone].bar
  n.y=4.2+self.aidPulse*.8
 end
 return true
end
return T
