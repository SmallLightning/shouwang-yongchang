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
function T:begin(b)
 b.nativeFX=function(id,a,minor)
  self.c.fx:play(id,a.x,(a.floorY or a.footY or self.c.g.map:elevation(a.x,a.z))+.65,a.z,minor)
 end
 b.sound=function(id) require("ChapterAudioRouter").dispatch(self.c,id) end
 self.unitChosen=false;self.dispatchHero=false;self.heroRoute=nil;self.orderPrompt=nil;self.folded=false;self.foldAmount=0;self.tutorial=nil
 if not self.c.g.story.optional.r8Guide then self.tutorial=1 end
 self.followDistance=4.5;self.c.airAge=nil;self.c.air=0;D.View.fieldOfView=52
 local march=require("march");local front=march[1][1].points[1]
 local v=require("CombatPeople").bearing[1]
 local best,rank
 for _,depth in ipairs({7,8,9}) do for lateral=-5,5 do
  local dx,dz=-v[1]*depth+v[2]*lateral,-v[2]*depth-v[1]*lateral
  local clear=true
  for j=1,24 do if not self.c.g.map:clear(front[1]+dx*j/24,front[2]+dz*j/24) then clear=false;break end end
  if clear then
   local x,z=front[1]+dx,front[2]+dz
   local safety=100
   for n=1,3 do local p=march[n][n].points[1];local bearing=require("CombatPeople").bearing[n]
    safety=math.min(safety,((x-p[1]-5*bearing[1])^2+(z-p[2]-5*bearing[2])^2)^.5)
   end
   local score=safety-.14*math.abs(lateral)
   if not rank or score>rank then rank=score;best={x,z} end
  end
 end end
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
 b.fortHeight=self.c.worldStage=="fort" and 2.25 or self.c.worldStage=="raised" and 1.55 or self.c.worldStage=="works" and .65 or 0
 self.c.dressing:battleMode(true);self.field=Field.new(self.c.g.root);self.field.map=self.c.g.map;self.field:update(b,1,0)
 self.blockUntilUp=true;self.pressOwned=false;self.prevLeft=false;self.blend=0
 h.r.mode="battle";h.ui:flush();h.caption.node.visible=false
 self.c.log("tactical enter wave count="..b.waves.." original map and encounter retained")
end
function T:finish()
 if self.c.fx then self.c.fx:clear() end
 if self.c.avatar then self.c.avatar.anchor:removeFromParent(false);self.c.actorRoot:addChild(self.c.avatar.anchor) end
 self.c.dressing:battleMode(false);local h=self.c.h;self.field:close();self.field=nil;self.b=nil;self.report=false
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
function T:command(k,v)
 local b=self.b;if not b then return false end
 if self.orderPrompt then
  local o=self.orderPrompt
  if k=="cancel" then self.orderPrompt=nil;b.previewZone=nil;if self.field then self.field:update(b,self.zone,0) end;return true end
  if k~="confirm" then return false end
  self.orderPrompt=nil;b.previewZone=nil;b.selected=o.squad;self.zone=o.zone;k="issued"
 end
 if k=="guideNext" or k=="guideSkip" then
  if not self.tutorial then return false end
  if k=="guideSkip" or self.tutorial==3 then self.tutorial=nil;self.c.g.story.optional.r8Guide=true;self.c.g:save()
  else self.tutorial=self.tutorial+1 end
  return true
 end
 if k=="fold" then
  if self.report or b.phase=="交战" then return false end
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
 if k=="dispatchHero" then self.dispatchHero=not self.dispatchHero;self.notice=self.dispatchHero and "点一个防区派遣主角" or "已收起派遣";return true
 elseif k=="rally" then return require("DefenseTools").rally(b)
 elseif k=="apparatus" then return require("DefenseTools").place(self,v)
 elseif k=="release" then return require("DefenseTools").release(self)
 elseif k=="home" then b.heroMode=false;self.tx,self.tz,self.tdist=b.hero.x,b.hero.z,12
 elseif k=="squad" and b.units[v] then b.selected=v;self.unitChosen=true;self.dispatchHero=false
  if not b.heroMode then local p=self.field.squads[v];self.tx,self.tz,self.tdist=p.x,p.z,17 end
 elseif k=="zone" and b.zones[v] then if self.dispatchHero or D.Keyboard:isKeyPressed("LShift") then return self:deployHere(v) end;self.zone=v
  if b.phase=="交战" then b.heroMode=false;local p=self.field.pads[v];self.tx,self.tz,self.tdist=p[1],p[2],20 end
 elseif k=="move" then
  if not self.unitChosen then self.notice="先选择需要调动的小队";return false end
  local u=b.units[b.selected]
  if b.phase=="交战" or b.orders<1 or u.count<=0 or u.zone==self.zone or u.eta>0 then self.notice="当前条件无法调动";return false end
  b.previewZone=self.zone;if self.field then self.field:update(b,self.zone,0) end;self.orderPrompt={name=b.selected==4 and "预备队" or b.types[u.kind],squad=b.selected,count=u.count,zone=self.zone,eta=March[u.zone][self.zone].length/2.45}
  return true
 elseif k=="issued" then
  if not b:order(b.selected,self.zone) then require("ChapterAudioRouter").dispatch(self.c,"UI_ERROR");self.notice="未调动：请检查间歇、余令、当前防区或在途状态";return false end
  self.notice=("已调动 · 行军 %.1f 秒"):format(b.units[b.selected].eta);self.ordersLog=("第%d波 · %s → %s"):format(b.wave,b.types[b.units[b.selected].kind],b.zones[self.zone])
 elseif k=="start" then
  if not b:start() then return false end
  if self.tutorial then self:command("guideSkip") end
  self.notice=("第 %d 波开始"):format(b.wave)
 elseif k=="aid" then
  if not b:intent(self.zone) then require("ChapterAudioRouter").dispatch(self.c,"UI_ERROR");self.notice="援护尚在冷却，或此区暂无压力";return false end
  self.notice=b.zones[self.zone].."收到援护";self.aidPulse=.65
 elseif k=="focus" then local p=self.field.squads[b.selected];self.tx,self.tz,self.tdist=p.x,p.z,17
 elseif k=="overview" then self.tx,self.tz,self.tdist,self.tpitch=96,65,82,.9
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
  self.tdist=clamp(self.tdist*math.exp(-i.wheel*.14),7,108)
  local yaw=self.yaw;local speed=self.dist*.7*dt
  local n=math.max(1,math.sqrt(i.right^2+i.forward^2))
  self.tx=clamp(self.tx+speed*(i.right*math.cos(yaw)-i.forward*math.sin(yaw))/n,5,169)
  self.tz=clamp(self.tz+speed*(-i.right*math.sin(yaw)-i.forward*math.cos(yaw))/n,5,110)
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
 self.c.h.r:look(pose)
end
function T:deployHere(z)
 if self.dispatchHero or D.Keyboard:isKeyPressed("LShift") then
  local h,p=self.b.hero,self.field.pads[z]
  local nodes=require("VillagePath").find(self.c.g.map,h.x,h.z,p[1],p[2])
  if not nodes then self.notice="此处尚无可走的通路";return false end
  self.heroRoute={points=nodes,i=1,x=h.x,z=h.z};self.dispatchHero=false;self.b.heroRoute=self.heroRoute;self.notice="主角正在赶往"..self.b.zones[z];return true
 end
 self:command("zone",z)
 if not self.unitChosen then self.notice="先点选一支小队，再选择目的地";return false end
 return self:command("move")
end
function T:pointer(i,world)
 local left=i.left or false
 if not world then self.pressOwned=false;self.blockUntilUp=true end
 if not i.drag and not left then self.blockUntilUp=false end
 if left and not self.prevLeft then self.pressOwned=world and not self.blockUntilUp;self.clickX,self.clickY=i.mx,i.my end
 if not left and self.prevLeft and self.pressOwned and world and i.mx and math.abs(i.mx-self.clickX)+math.abs(i.my-self.clickY)<7 then
  local kind,id=self.field:pick(i.mx,i.my);if kind=="zone" and (self.folded and self.b.phase~="交战" or self.dispatchHero or i.run) then self:deployHere(id) elseif kind then self:command(kind,id) end
 end
 self.prevLeft=left
end
function T:frame(dt,i,draw)
 local g,h=self.c.g,self.c.h
 if not self.b then if not g.story.battle then return false end;self:begin(g.story.battle) end
 local b=self.b
 if self.orderPrompt then
  self.field:update(b,self.zone,0)
  if i.back then self:command("cancel") elseif i.start then self:command("confirm") end
  return true
 end
 if i.fold and not self.report and b.phase~="交战" then self:command("fold") end
 local dest=self.folded and 1 or 0
 self.foldAmount=self.foldAmount+math.max(-dt/.29,math.min(dt/.29,dest-self.foldAmount))
 local hover=draw and self:panel();local world=h.ui:ownsWorld() and not hover
 if self.pendingRewind then self.pendingRewind=false;self:command("rewind");return true end
 if self.pendingTitle then self.pendingTitle=false;self.c:title();return true end
 if world and i.back and not self.report then self.leavePrompt=not self.leavePrompt end
 world=world and (not self.leavePrompt or self.report)
 if self.report and (self.pendingExit or world and (i.interact or i.back)) then
  self.pendingExit=false;return self:acceptReport()
 end
 if self.switchByButton or world and i.toggle then
  self.switchByButton=nil
  b.heroMode=not b.heroMode
  if b.heroMode then self.heroRoute=nil;b.heroRoute=nil;self.tpitch=.36 else b.hero.guard=false;b.hero.action="Grip";self.tx,self.tz,self.tdist,self.tpitch=96,65,82,.90 end
 end
 if world and i.jade and require("CombatPeople").rewind(b) then self.notice="玉光退去，已回到本波布阵。";self.aidPulse=0 end
 if b.heroMode and not self.report then
  local intent=world and i or {}
  require("CombatPeople").heroInput(b,intent,self.yaw,dt,g.map)
 else
  local h=b.hero;h.dash=math.max(0,(h.dash or 0)-dt);h.dashCD=math.max(0,(h.dashCD or 0)-dt);h.bonus=math.max(0,(h.bonus or 0)-dt)
  if self.heroRoute and b.hero.hp>0 then
   local route=self.heroRoute;local p=route.points[route.i];local hero=b.hero
   local dx,dz=p[1]-hero.x,p[2]-hero.z;local d=(dx*dx+dz*dz)^.5
   local f=math.min(1,dt*4.95/math.max(.001,d))
   hero.x,hero.z=hero.x+dx*f,hero.z+dz*f;hero.footY=g.map:elevation(hero.x,hero.z);hero.yaw=math.atan(dx,dz);hero.action="Run"
   if f==1 then route.i=route.i+1;if route.i>#route.points then self.heroRoute=nil;b.heroRoute=nil;hero.action="Grip" end end
  end
  self:pointer(i,world)
 end
 if world then
  if i.rally then self:command("rally") end
  if i.interact then
   local siege=require("SiegePlay")
   if b.heroMode and siege.canPush(b) then siege.push(b) else self:command("release") end
  end
  if i.squad then self:command("squad",i.squad) end
  if i.zone then self:command("zone",i.zone) end
  if i.order then self:command("move") end
  if i.start then self:command("start") end
  if i.aid and not b.heroMode then self:command("aid") end
  if i.home then self:command("home") elseif i.focus then self:command("focus") end
  if i.reset then self:command("overview") end
 end
 self:camera(dt,i,world)
 if not self.report then
  local wave,phase=b.wave,b.phase
  -- Advance the shared story and persist settlement once; exploration geometry stays idle.
  g.ticks=g.ticks+1;g.story:tick(dt);-- Settlement commits at acknowledgement.
  g.registry.items.player.node.visible=false;g.encounterView.root.visible=false
  if phase=="交战" and b.phase~="交战" then
   local row={};for n,loss in ipairs(b.breaches) do row[n]=b.zones[n]..(loss==0 and "守住" or ("突破%d人"):format(loss)) end
   if b.boss and b.boss.hp<=0 then row[#row+1]=b.boss.withdrew and "头目撤离" or b.boss.escaped and "头目突围" or "头目伏诛" end
   self.waveRows[#self.waveRows+1]={wave=wave,text=table.concat(row,"　")}
   self.notice=self.waveRows[#self.waveRows].text
   if not g.story.battle then self.report=true;self.c.log("settled actual step="..g.story.step.." loss="..b.loss) end
  end
 end
 self.field:update(b,self.zone,dt);self.field:labels(h.r.pose)
 if self.aidPulse and self.aidPulse>0 then
  self.aidPulse=math.max(0,self.aidPulse-dt);local n=self.field.zones[self.zone].bar
  n.y=4.2+self.aidPulse*.8
 end
 return true
end
return T