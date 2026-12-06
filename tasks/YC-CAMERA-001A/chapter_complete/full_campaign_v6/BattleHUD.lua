local Type=require("ReadableType")
-- Placement follows the four states in Antigravity's screens 27–30.
local D=require("Dora")
local UI=require("ImGui")
local Art=require("ArtIcons")
local phases={"战前布阵","战斗进行","波间调度","战后结算"}
local function heading(txt) Type.color(D.Color(0xffdfbc8b),txt) end
return function(t,pane,btn,k)
 local b=t.b;if not b then return end
 local echo=t.field.effects and (t.field.effects.jadeTime or 0)>0 and b.phase=="部署"
 local combat=b.phase=="交战"
 local live=combat and not t.liveMap or echo
 local index=t.report and 4 or combat and 2 or b.phase=="间歇" and 3 or 1
 local function action(text,op,v,sel,w,h,icon) btn(text,sel,function() t:command(op,v) end,w and w*k,h and h*k,true,false,icon and {icon=icon}) end
 local zoneIcons={"emblem_fort","unit_spear","map"}
 local right=D.Mouse.rightButtonPressed
 local rightEdge=right and not t.uiRightDown;t.uiRightDown=right
 local function rightZone(z)
  if UI.IsItemHovered() then
   t.intelZone=z;t.intelUntil=D.App.totalTime+.2
   if rightEdge then t:deployHere(z) end
  end
 end
 local function roster()
  local pages=math.ceil(#b.units/4)
  t.rosterPage=math.max(1,math.min(pages,t.rosterPage or 1))
  if pages>1 then btn(("◀ 编队 %d / %d · 点击翻页 ▶"):format(t.rosterPage,pages),false,function()t.rosterPage=t.rosterPage%pages+1 end,345*k,42*k,true,false,{icon="guide",jade=true}) end
  return 1+(t.rosterPage-1)*4,math.min(#b.units,4*t.rosterPage)
 end
 local function unitName(u,i)return u.name or (u.militia and "乡勇" or (u.skin==4 and "预备队" or b.types[u.kind])..(u.detachment and "分队" or "")) end
 if t.intelUntil and D.App.totalTime<t.intelUntil and not t.orderPrompt and not t.report then
  pane("terrain_intel",live and 670 or 590,live and 276 or 172,765,155,function()require("CombatCards").intel(b,t.intelZone or t.zone,k)end)
 end
 if t.orderPrompt then
  local o=t.orderPrompt
  pane("order_dialog",605,406,720,240,function()
   heading("军令复核");if o.jade then Type.wrap(o.refill and "乡民守望相助的共同愿望汇聚成光，重新充盈了残时玉……是否重整本波防线？" or o.failure and "防线多处告急。可回溯本波，或取消以承受战果。" or "催动残时玉将恢复本波部署与兵力。") elseif o.hero then Type.wrap("派遣"..o.name.."前往"..b.zones[o.zone].."？") else Type.wrap(("将%s %d人调往%s？行军 %.1f 秒 · %s"):format(o.name,o.count,b.zones[o.zone],o.eta,combat and "战中增援" or "消耗 1 调令")) end
   action(o.jade and "确认回溯" or "确认调动","confirm",nil,true,288,58,o.jade and "jade" or "emblem_banner");UI.SameLine();action("取消","cancel",nil,false,205,58,"pause")
  end)
  return
 end
 if not live and not t.report then pane("switch_brief",840,99,252,62,function()btn("切换视角 [V]",false,function() t.switchByButton=true end,234*k,48*k,true,false,{icon="guide"})end) end
 if not live or t.report then pane("war_head",52,16,1100,76,function()
  for i,name in ipairs(phases) do if i>1 then UI.SameLine() end;Type.color(D.Color(i==index and 0xffffb598 or 0xfff1eee4),("%d %s  "):format(i,name)) end
 end) end
 if t.report then
  pane("rewind_after",88,822,645,90,function()btn("残时玉 · 重返战前布阵",false,function()t.pendingRewind=true end,465*k,56*k,true,false,{icon="jade"})end)
  pane("result_done",1458,822,390,90,function()btn("继续剧情  [F]",true,function()t.pendingExit=true end,352*k,56*k,true,false,{icon="guide"})end)
  return
 end
 if t:canEditFormation() then
  pane("formation_entry",1102,99,272,62,function()
   btn("军务 · 编队##deployment",false,function()t.c:openEstate("formation") end,254*k,48*k,true,false,{icon="emblem_banner"})
  end)
 end
 if not combat and not live and not t.tutorial then
  pane("devices",75,813,920,70,function()
   action("布拒马","apparatus","barrier",false,168,42,"unit_shield");UI.SameLine();action("置滚木","apparatus","log",false,168,42,"crate");UI.SameLine();action("置油罐","apparatus","pot",false,168,42,"emblem_fire")
  end)
 end
 if not live then
  pane("fold",1240,15,610,68,function()
   action(t.folded and "展开战略图  [M / Tab]" or "收起战略图 · 俯瞰 3D 战场 [M / Tab]","fold",nil,t.folded or t.tutorial==2,575,48,"map")
  end)
  if t.folded then
   pane("folded_control",1478,130,410,640,function()
    heading("战场观察")
    local first,last=roster()
    for i=first,last do local u=b.units[i]
     action(("%s · %s · %d##s%d"):format(unitName(u,i),b.zones[u.zone] or "预备",u.count,i),"squad",i,t.unitChosen and b.selected==i,383,44)
    end
    action("派遣"..t.c.g.story.name.." · 选择目的地","dispatchHero",nil,t.dispatchHero,383,44,"weapon")
    for z,name in ipairs(b.zones) do btn(name..(t.zone==z and " · 观察中" or "").."##direct"..z,false,function()t:observe(z)end,383*k,43*k,true,false,{icon=zoneIcons[z]});rightZone(z) end
    action("调动所选队伍 [G]","move",nil,false,383,46,"emblem_banner")
   end)
   pane("folded_home",1478,793,410,79,function()action("查看主角  [Home]","home",nil,false,383,54,"guide")end)
   pane("folded_start",1478,900,410,100,function()action("开始本波 [Enter]","start",nil,true,383,68,"emblem_drum")end)
   return
  end
  for z=1,3 do
   local pad=t.field.pads[z];local sx,sy=87+pad[1]*7.42,858-pad[2]*5.45
   pane("map_zone"..z,sx+7,1080-sy-55,142,57,function()
    if UI.InvisibleButton("##map_order"..z,D.Vec2(121*k,39*k)) then t:observe(z) end;rightZone(z)
   end)
   local row=0
   for i,u in ipairs(b.units) do if u.eta==0 and u.zone==z then
    UI.PushStyleVar("WindowPadding",D.Vec2(0,0),function()
     pane("map_unit"..i,sx+10,1080-sy-7+35*row,200,31,function()
      if UI.InvisibleButton("##map_select"..i,D.Vec2(200*k,31*k)) then t:command("squad",i) end
     end)
    end);row=row+1
   end end
  end
 end
 if not live then pane("war_brief",65,105,745,83,function()
  if combat then heading("战术缓速 · 调度中  0.35×") else heading(("第 %d / %d 波   ·   %s"):format(b.wave,b.waves,phases[index])) end

 end) end
 if live then
  if b.heroMode and combat then require("CombatCards").skills(t,pane,k) end
  if t.liveDispatch and not b.heroMode then pane("tempo",930,14,565,75,function()
   heading("战术缓速 · 调度中　0.35×")
  end) end
  pane("rally_signal",64,140,680,72,function()
   action(("众志成城 [Q]　%d%%"):format(math.floor(b.spirit or 0)),"rally",nil,(b.spirit or 0)>=100,335,43,"emblem_drum");UI.SameLine();action("启用守具 [F]","release",nil,false,234,43,"emblem_fire")
  end)
  if b.boss and b.boss.hp>0 then pane("boss_health",650,82,760,74,function()
   Type.color(D.Color(0xffedbc87),("赤帜浪人　%d/%d　架势 %d/20　闪避后重击"):format(math.ceil(b.boss.hp),b.boss.maxhp,math.ceil(b.boss.posture)))

  end) end
  if b.boss and b.boss.hp>0 and b.boss.duel then
   pane("duel_tell",628,184,670,82,function()
    heading(b.clock-b.boss.duelAt<1.2 and "赤帜剑客 · 单挑" or b.boss.tellUntil and "金芒起势 · 留意闪步" or "剑锋相对 · 破去架势")
   end)
  end
  local layout=require("LiveLayout")
  local function tile(id,render)
   local r=layout[id]
   pane(id,r[1],r[2],r[3],r[4],render)
  end
  for z=1,3 do tile("zone"..z,function()
   local progress=b.capture and b.capture[z] or 0
   local title=progress>0 and ("%s · 敌占 %d%%"):format(b.zones[z],math.max(1,math.floor(progress*100))) or ("%s   %.1f"):format(b.zones[z],b.pressure[z])
   local gate=b.gates and b.gates[z]
   if gate and progress<=0 then title=b.zones[z]..(gate.hp>0 and (" · 门 %d%%"):format(math.ceil(100*gate.hp/gate.maxhp)) or " · 门破") end
   btn(title.."##pressure"..z,progress>0 or b.pressure[z]>6 or gate and gate.hp<=0,function()t:observe(z)end,238*k,35*k,true,false,{icon=zoneIcons[z]});rightZone(z)
  end) end
  if b.heroMode and ((b.hero.bonus or 0)>0 or b.hero.action=="Attack01") then
   pane("jade_combo",54,836,530,75,function()
    Type.color(D.Color((b.hero.bonus or 0)>0 and 0xff97d5c5 or 0xffe8bb84),(b.hero.bonus or 0)>0 and "残时玉 · 极限闪避　下一击双倍" or (b.hero.chain==4 and "第四式 · 破阵" or ("连击 · %d / 4"):format(b.hero.chain or 1)))
   end)
  end
  if b.heroMode and require("SiegePlay").canPush(b) then pane("push_ladder",1220,680,530,80,function()btn("[F] 推翻天梯",true,function()require("SiegePlay").push(b)end,415*k,54*k,true,false,{icon="ladder"})end) end
  tile("squads",function()
   local u=b.units[b.selected]
   Type.icon(u.icon or Art.units[u.skin or u.kind],27*k)
   UI.SameLine()
   heading(("%s    %d 人    士气 %d%%"):format(u.name or b.types[u.kind],u.count,math.floor(u.morale*100+.5)))
   for n=1,math.min(6,#b.units) do
    if n>1 then UI.SameLine() end
    local unit=b.units[n]
    local icon=unit.icon or Art.units[unit.skin or unit.kind]
    btn(tostring(n),t.unitChosen and b.selected==n,function()t:command("squad",n)end,
     (#b.units>4 and 40 or 54)*k,35*k,false,false,{icon=icon,compact=true})
   end
   UI.SameLine();btn("V 切换视角",false,function()t.switchByButton=true end,162*k,35*k,true,false,{icon="guide"})
   UI.SameLine();action(("援护 %.1fs"):format(b.cooldown),"aid",nil,true,185,35,"unit_shield")
  end)
  pane("home_live",1455,290,434,115,function()action("查看主角  [Home]","home",nil,false,302,42,"guide");action("派遣"..t.c.g.story.name.."到防区","dispatchHero",nil,t.dispatchHero,302,42,"weapon")end)
  pane("live_dispatch",1455,421,436,196,function()
   action("战略图 [M / Tab]","fold",nil,false,335,43,"map")
   action("调动所选队伍 [G]","move",nil,false,335,43,"emblem_banner")
   if t.liveDispatch then btn("战术缓速 · 返回实时",true,function()t.liveDispatch=false end,335*k,43*k,true,false,{icon="jade"}) end
  end)
  return
 end
 pane("threat_card",1460,116,397,120,function()
  UI.Image("icon_intel.png",D.Vec2(30*k,30*k));UI.SameLine();heading("哨报");Type.wrap(b:forecast())
 end)
 pane("deployment",1460,261,398,510,function()

  heading("驻防小队")
  local first,last=roster();for n=first,last do local u=b.units[n]
   local pos=u.intercepting and u.eta>0 and "接敌 · 暂停行军" or u.eta>0 and ("行军 %.1f 秒"):format(u.eta) or b.zones[u.zone] or "待命"
   action(("%s    %d 人\n%s    士气 %d%%##s%d"):format(unitName(u,n),u.count,pos,math.floor(100*u.morale+.5),n),"squad",n,t.unitChosen and n==b.selected,345,65)
  end
  action("查看主角  [Home]","home",nil,false,345,48,"guide")
 end)
 for z=1,3 do pane("deploy_zone"..z,62+(z-1)*440,924,427,110,function()
  local n=0;for _,u in ipairs(b.units) do if u.eta==0 and u.zone==z then n=n+u.count end end
  local progress=b.capture and b.capture[z] or 0
  local info=progress>0 and ("%s · 敌占 %d%%"):format(b.zones[z],math.max(1,math.floor(progress*100))) or ("%s  ·  %d 人驻防"):format(b.zones[z],n)
  btn(info,t.zone==z,function()t:observe(z)end,410*k,84*k,true,false,{icon=zoneIcons[z]});rightZone(z)
 end) end
 pane("deploy_confirm",1448,827,417,211,function()
  heading(combat and "交战 · 援军调度" or ("可用调令 %d / 2"):format(b.orders))
  action("调动所选队伍 [G]","move",nil,false,365,53,"emblem_banner")
  if combat then action("收图 · 恢复实时","fold",nil,true,365,59,"map") else action("开始本波 [Enter]","start",nil,true,365,59,"emblem_drum") end
 end)
end