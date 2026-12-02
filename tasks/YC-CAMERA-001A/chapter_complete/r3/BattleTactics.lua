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
 b.sound=function(id) require("ChapterAudioRouter").dispatch(self.c,id) end
 self.followDistance=4.5
 self.b=b;self.before=self.c.g.story:encode(self.c.g.map.x,self.c.g.map.y);self.beforeXY={self.c.g.map.x,self.c.g.map.y};self.report=false;self.leavePrompt=false;self.pendingExit=false;self.aidPulse=0;self.zone=1;self.waveRows={};self.notice=b:forecast();self.session=self.session+1
 local h=self.c.h;self.saved=h.r:snapshot();self.oldpose=h.r.pose
 self.x,self.z,self.yaw,self.pitch,self.dist=96,65,.05,.90,82
 self.tx,self.tz,self.tyaw,self.tpitch,self.tdist=self.x,self.z,self.yaw,self.pitch,self.dist
 if self.c.avatar then self.c.avatar.anchor:removeFromParent(false);self.c.g.root:addChild(self.c.avatar.anchor) end
 self.c.dressing:battleMode(true);self.field=Field.new(self.c.g.root);self.field:update(b,1,0)
 self.blockUntilUp=true;self.pressOwned=false;self.prevLeft=false;self.blend=0
 h.r.mode="battle";h.ui:flush();h.caption.node.visible=false
 self.c.log("tactical enter wave count="..b.waves.." original map and encounter retained")
end
function T:finish()
 if self.c.avatar then self.c.avatar.anchor:removeFromParent(false);self.c.actorRoot:addChild(self.c.avatar.anchor) end
 self.c.dressing:battleMode(false);local h=self.c.h;self.field:close();self.field=nil;self.b=nil;self.report=false
 h.r:restore(self.saved);h.ui:flush();self.c.log("tactical exit to chapter step "..self.c.g.story.step)
end
function T:command(k,v)
 local b=self.b;if not b then return false end
 if k=="rewind" and self.report then
  local g=self.c.g;local old=self.before
  local s,x,z=require("story").decode(old);if not s then return false end
  self:finish();g.story=s;g.map.x,g.map.y,g.map.z=x,z,g.map:elevation(x,z);g.route=nil;g:save()
  self.c:emit("REWIND_RELEASE");self.c.log("rewind restored pre-encounter resources and chapter step "..s.step);return true
 end
 if k=="exit" then
  if not self.report then self.notice="本场仍在进行，结算后返回探索";return false end
  self:finish();return true
 end
 if self.report then return false end
 if k=="squad" and b.units[v] then b.selected=v
 elseif k=="zone" and b.zones[v] then self.zone=v
 elseif k=="move" then
  if not b:order(b.selected,self.zone) then require("ChapterAudioRouter").dispatch(self.c,"UI_ERROR");self.notice="未调动：请检查间歇、余令、当前防区或在途状态";return false end
  self.notice=("已调动 · 行军 %.1f 秒"):format(b.units[b.selected].eta)
 elseif k=="start" then
  if not b:start() then return false end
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
 local b=self.b;local hover=false
 UI.SetNextWindowPos(D.Vec2(14,12),"FirstUseEver",D.Vec2(0,0))
 UI.Begin(self.report and "战后结算###battle_tactical" or "战场沙盘###battle_tactical",{"AlwaysAutoResize","NoSavedSettings","NoCollapse"},function()
  if self.leavePrompt and not self.report then
   UI.Text("返回标题会舍弃本场未结算的进度。可以从战前检查点继续。")
   if UI.Button("继续观察") then self.leavePrompt=false;self.blockUntilUp=true end
   UI.SameLine();if UI.Button("返回标题") then self.pendingTitle=true end
  elseif self.report then
   UI.Text(("本场乡防　%d 波结束"):format(b.waves))
   UI.Text(("伤员 %d　物资损失 %d　救援 %d"):format(b.wounded,b.suppliesLost,b.rescued))
   UI.Text(("综合损耗 %d　援护 %d 次"):format(b.loss,b.aid))
   for z=1,3 do UI.Text(("%s · 被突破 %d 人次"):format(b.zones[z],b.zoneLoss[z])) end
   for _,row in ipairs(self.waveRows) do UI.Text(("第 %d 波　%s"):format(row.wave,row.text)) end
   UI.Text(("击退 %d　突破 %d　箭矢命中 %d"):format(b.kills,b.escaped,b.impacts))
   UI.Text("己方倒地按伤员撤出。")
   UI.Text(b.rescued==0 and "本地防区失利。乡民等待救援。" or (b.wounded>0 and "本地险守。先照料伤员，再回报战况。" or "本地守住。清点物资，接应乡民。"))
   if UI.Button("残时玉 · 重返本场布阵前") then self.pendingRewind=true end
   if UI.Button("继续剧情 / 返回探索 [F]") then self.pendingExit=true end
  else
   UI.Text(("第 %d / %d 波　%s　余令 %d / 2"):format(b.wave,b.waves,b.phase,b.orders))
   if b.waves==3 then UI.Text(({"试探","集中进攻","撤退与救援"})[b.wave]) end
   UI.Text("哨报　"..(b.phase=="交战" and b.zones[b:threat()].."压力最高" or b:forecast()))
   for n,u in ipairs(b.units) do
    if n>1 then UI.SameLine() end
    if UI.Button((n==b.selected and "◇" or "")..(n==4 and "预备队" or b.types[u.kind]).."##sq"..n) then self:command("squad",n) end
   end
   local u=b.units[b.selected]
   local status=u.eta>0 and ("行往%s　%.1f 秒"):format(b.zones[u.to],u.eta) or (b.zones[u.zone] or "预备驻地")
   UI.Text(("%d队 · %s　%d 人　士气 %d%%"):format(b.selected,b.types[u.kind],u.count,math.floor(u.morale*100+.5)))
   UI.Text(status.."　累计减员 "..(6-u.count));if u.eta>0 then UI.Text("尚在行军，抵达后加入驻防") end
   for z=1,3 do
    if z>1 then UI.SameLine() end
    if UI.Button((self.zone==z and "◇" or "")..b.zones[z].."##zone") then self:command("zone",z) end
   end
   local ready=0;for _,v in ipairs(b.units) do if v.eta==0 and v.zone==self.zone then ready=ready+v.count end end
   UI.Text(("%s　驻防 %d 人　当前压力 %.1f"):format(b.zones[self.zone],ready,b.pressure[self.zone]))
   if b.phase=="交战" then
    if UI.Button(("%s　%.1f 秒##aid"):format(b.heroMode and "防区援护" or "援护 [J]",b.cooldown)) then self:command("aid") end
   else
    if UI.Button("调往所选防区 [G]") then self:command("move") end
    UI.SameLine();if UI.Button("开始本波 [Enter]") then self:command("start") end
   end
   UI.SameLine();if UI.Button("看队伍 [Tab]") then self:command("focus") end
   UI.Text(("V 切换参战/观察　体力 %.0f / 48　击退 %d"):format(b.hero.hp,b.kills))
   if b.heroMode then UI.Text("J 挥击　K 格挡　空格翻滚　Y 残时玉") end
   if b.hero.hp<=0 then UI.Text("已失去支撑。按 Y 回溯本波，或继续指挥。") end
   UI.Text(self.notice)
   UI.Text("WASD 平移　右拖旋转　滚轮缩放　R 总览　Esc 离开观察")
  end
  hover=UI.IsWindowHovered() or UI.IsAnyItemActive()
 end)
 return hover
end
function T:camera(dt,i,world)
 local b=self.b;local k=1-math.exp(-dt*12)
 if b.heroMode then
  if world then
   if i.drag then self.tyaw=self.tyaw-i.dx*.006;self.tpitch=clamp(self.tpitch+i.dy*.004,.20,1.1) end
   self.followDistance=clamp(self.followDistance*math.exp(-i.wheel*.14),2.4,10)
  end
  self.tx,self.tz,self.tdist=b.hero.x,b.hero.z,self.followDistance
 elseif world then
  if i.drag and not self.blockUntilUp then self.tyaw=self.tyaw-i.dx*.006;self.tpitch=clamp(self.tpitch+i.dy*.004,.25,1.38) end
  self.tdist=clamp(self.tdist*math.exp(-i.wheel*.14),7,108)
  local yaw=self.yaw;local speed=self.dist*.7*dt
  local n=math.max(1,math.sqrt(i.right^2+i.forward^2))
  self.tx=clamp(self.tx+speed*(i.right*math.cos(yaw)-i.forward*math.sin(yaw))/n,35,154)
  self.tz=clamp(self.tz+speed*(-i.right*math.sin(yaw)-i.forward*math.cos(yaw))/n,32,98)
 end
 self.x,self.z=mix(self.x,self.tx,k),mix(self.z,self.tz,k)
 self.yaw,self.pitch,self.dist=mix(self.yaw,self.tyaw,k),mix(self.pitch,self.tpitch,k),mix(self.dist,self.tdist,k)
 local r=self.dist*math.cos(self.pitch)
 local ex,ez=self.x+r*math.sin(self.yaw),self.z+r*math.cos(self.yaw)
 local ey=math.max(3.2,1+self.dist*math.sin(self.pitch))
 -- Raise the eye over local solids; leave target and bearing under player control.
 local v=D.Vec3
 if ey<12 then self.c.g.native.world:raycast(v(ex,16,ez),v(ex,0,ez),function(_,hit) ey=math.max(ey,hit.y+.65);return true end) end
 local pose={ex,ey,ez,self.x,.7,self.z}
 self.blend=math.min(1,self.blend+dt/.46)
 if self.blend<1 and self.oldpose then local f=self.blend^2*(3-2*self.blend);for j=1,6 do pose[j]=mix(self.oldpose[j],pose[j],f) end end
 self.c.h.r:look(pose)
end
function T:pointer(i,world)
 local left=i.left or false
 if not world then self.pressOwned=false;self.blockUntilUp=true end
 if not i.drag and not left then self.blockUntilUp=false end
 if left and not self.prevLeft then self.pressOwned=world and not self.blockUntilUp;self.clickX,self.clickY=i.mx,i.my end
 if not left and self.prevLeft and self.pressOwned and world and i.mx and math.abs(i.mx-self.clickX)+math.abs(i.my-self.clickY)<7 then
  local kind,id=self.field:pick(i.mx,i.my);if kind then self:command(kind,id) end
 end
 self.prevLeft=left
end
function T:frame(dt,i,draw)
 local g,h=self.c.g,self.c.h
 if not self.b then if not g.story.battle then return false end;self:begin(g.story.battle) end
 local b=self.b;local hover=draw and self:panel();local world=h.ui:ownsWorld() and not hover
 if self.pendingRewind then self.pendingRewind=false;self:command("rewind");return true end
 if self.pendingTitle then self.pendingTitle=false;self.c:title();return true end
 if world and i.back and not self.report then self.leavePrompt=not self.leavePrompt end
 world=world and (not self.leavePrompt or self.report)
 if self.report and (self.pendingExit or world and (i.interact or i.back)) then
  self.pendingExit=false;self:finish();return true
 end
 if world and i.toggle then
  b.heroMode=not b.heroMode
  if b.heroMode then self.tpitch=.36 else b.hero.guard=false;b.hero.action="Grip";self.tx,self.tz,self.tdist,self.tpitch=96,65,82,.90 end
 end
 if world and i.jade and require("CombatPeople").rewind(b) then self.notice="玉光退去，已回到本波布阵。";self.aidPulse=0 end
 if b.heroMode and not self.report then
  local intent=world and i or {}
  require("CombatPeople").heroInput(b,intent,self.yaw,dt,g.map)
 else self:pointer(i,world) end
 if world then
  if i.squad then self:command("squad",i.squad) end
  if i.zone then self:command("zone",i.zone) end
  if i.order then self:command("move") end
  if i.start then self:command("start") end
  if i.aid and not b.heroMode then self:command("aid") end
  if i.focus then self:command("focus") end
  if i.reset then self:command("overview") end
 end
 self:camera(dt,i,world)
 if not self.report then
  local wave,phase=b.wave,b.phase
  -- Advance the shared story and persist settlement once; exploration geometry stays idle.
  g.ticks=g.ticks+1;g.story:tick(dt);if not g.story.battle then g:save() end
  g.registry.items.player.node.visible=false;g.encounterView.root.visible=false
  if phase=="交战" and b.phase~="交战" then
   local row={};for n,loss in ipairs(b.breaches) do row[n]=b.zones[n]..(loss==0 and "守住" or ("突破%d人"):format(loss)) end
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