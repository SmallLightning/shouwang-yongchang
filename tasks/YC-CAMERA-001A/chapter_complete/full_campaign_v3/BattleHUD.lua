local Type=require("ReadableType")
-- Placement follows the four states in Antigravity's screens 27–30.
local D=require("Dora")
local UI=require("ImGui")
local phases={"战前布阵","战斗进行","波间调度","战后结算"}
local function heading(txt) Type.color(D.Color(0xffdfbc8b),txt) end
return function(t,pane,btn,k)
 local b=t.b;if not b then return end
 local echo=t.field.effects and (t.field.effects.jadeTime or 0)>0 and b.phase=="部署"
 local live=b.phase=="交战" or echo
 local index=t.report and 4 or live and 2 or b.phase=="间歇" and 3 or 1
 local function action(text,op,v,sel,w,h) btn(text,sel,function() t:command(op,v) end,w and w*k,h and h*k,true) end
 if t.orderPrompt then
  local o=t.orderPrompt
  pane("order_dialog",605,406,720,240,function()
   heading("军令复核");Type.wrap(("将%s %d人调往%s？行军 %.1f 秒 · 消耗 1 调令"):format(o.name,o.count,b.zones[o.zone],o.eta))
   action("确认调动","confirm",nil,true,288,58);UI.SameLine();action("取消","cancel",nil,false,205,58)
  end)
  return
 end
 if not live and not t.report then pane("switch_brief",820,99,375,62,function()btn("切换视角 [V]",false,function() t.switchByButton=true end,320*k,49*k)end) end
 if not live or t.report then pane("war_head",52,16,1820,76,function()
  heading("乡 防");for i,name in ipairs(phases) do UI.SameLine();Type.color(D.Color(i==index and 0xffffb598 or 0xfff1eee4),("  %d. %s   "):format(i,name)) end
 end) end
 if t.report then
  pane("front_result",100,628,1550,156,function()
   heading("各防区结果")
   for z=1,3 do Type.text(("%s    突破 %d 人次"):format(b.zones[z],b.zoneLoss[z])) end
   UI.Separator();Type.text(("共 %d 波    援护 %d 次"):format(b.waves,b.aid))
  end)
  pane("rewind_after",88,822,645,90,function()btn("残时玉 · 重返战前布阵",false,function()t.pendingRewind=true end,465*k,56*k)end)
  pane("result_done",1458,822,390,90,function()btn("继续剧情  [F]",true,function()t.pendingExit=true end,352*k,56*k)end)
  return
 end
 if not live and not t.tutorial then
  pane("devices",75,813,920,70,function()
   action("布拒马","apparatus","barrier",false,158,42);UI.SameLine();action("置滚木","apparatus","log",false,158,42);UI.SameLine();action("置油罐","apparatus","pot",false,158,42)
  end)
 end
 if not live then
  pane("fold",1240,15,610,68,function()
   action(t.folded and "展开战略图  [M / Tab]" or "收起战略图 · 俯瞰 3D 战场 [M / Tab]","fold",nil,t.folded or t.tutorial==2,575,48)
  end)
  if t.tutorial then
   local steps={"选中小队，再点防区名称下令。波间最多两道调令。","WASD 平移，右键旋转、滚轮缩放。M / Tab 收图，Home 查看主角。","Enter 开波，V 切换视角。J 挥击、K 格挡、Shift 闪步疾跑、空格跳跃、Y 回溯。"}
   pane("guide_card",82,682,870,185,function()
    heading(("乡防入门    %d / 3"):format(t.tutorial));Type.wrap(steps[t.tutorial])
    action(t.tutorial==3 and "了解 · 收起" or "下一步","guideNext",nil,true,222,45);UI.SameLine();action("跳过指引","guideSkip",nil,false,185,45)
   end)
  end
  if t.folded then
   pane("folded_control",1488,150,365,785,function()
    heading("战场观察")
    for i,u in ipairs(b.units) do
     action(("%s   %d 人##s%d"):format(i==4 and "预备队" or b.types[u.kind],u.count,i),"squad",i,b.selected==i,331,47)
    end
    action("派遣主角 · 选择目的地","dispatchHero",nil,t.dispatchHero,330,42);heading("点防区直接下令")
    for z,name in ipairs(b.zones) do btn(name.."##direct"..z,t.zone==z,function() t:deployHere(z) end,330*k,43*k,true) end
    action("调动所选队伍 [G]","move",nil,false,330,43)
    Type.text(t.notice or "")
    action("查看主角  [Home]","home",nil,false,330,44);action("开始本波 [Enter]","start",nil,true,330,52)
   end)
   return
  end
  for z=1,3 do
   local pad=t.field.pads[z];local sx,sy=87+pad[1]*7.42,858-pad[2]*5.45
   pane("map_zone"..z,sx+7,1080-sy-55,142,57,function()
    if UI.InvisibleButton("##map_order"..z,D.Vec2(121*k,39*k)) then t:deployHere(z) end
   end)
   local row=0
   for i,u in ipairs(b.units) do if u.eta==0 and u.zone==z then
    pane("map_unit"..i,sx+3,1080-sy-14+35*row,155,45,function()
     if UI.InvisibleButton("##map_select"..i,D.Vec2(139*k,31*k)) then t:command("squad",i) end
    end);row=row+1
   end end
  end
 end
 if not live then pane("war_brief",65,105,live and 660 or 1190,83,function()
  heading(("第 %d / %d 波   ·   %s"):format(b.wave,b.waves,phases[index]))
  
 end) end
 if live then
  pane("rally_signal",64,140,680,72,function()
   action(("众志成城 [Q]　%d%%"):format(b.spirit or 0),"rally",nil,(b.spirit or 0)>=100,335,43);UI.SameLine();action("启用守具 [F]","release",nil,false,234,43)
  end)
  if b.boss and b.boss.hp>0 then pane("boss_health",695,82,655,74,function()
   Type.color(D.Color(0xffedbc87),("赤帜浪人　%d/%d　架势 %d/20　合围后重击"):format(math.ceil(b.boss.hp),b.boss.maxhp,math.ceil(b.boss.posture)))
   
  end) end
  local layout=require("LiveLayout")
  local function tile(id,render)
   local r=layout[id]
   pane(id,r[1],r[2],r[3],r[4],render)
  end
  for z=1,3 do tile("zone"..z,function()
   action(("%s   %.1f"):format(b.zones[z],b.pressure[z]),"zone",z,b.pressure[z]>6,238,35)
  end) end
  if b.heroMode and ((b.hero.bonus or 0)>0 or b.hero.action=="Attack01") then
   pane("jade_combo",54,836,530,75,function()
    Type.color(D.Color((b.hero.bonus or 0)>0 and 0xff97d5c5 or 0xffe8bb84),(b.hero.bonus or 0)>0 and "残时玉 · 极限闪避　下一击双倍" or (b.hero.chain==4 and "第四式 · 破阵" or ("连击 · %d / 4"):format(b.hero.chain or 1)))
   end)
  end
  if b.heroMode and require("SiegePlay").canPush(b) then pane("push_ladder",1220,680,530,80,function()btn("[F] 推翻天梯",true,function()require("SiegePlay").push(b)end,415*k,54*k)end) end
  tile("squads",function()
   local u=b.units[b.selected]
   heading(("%s    %d 人    士气 %d%%"):format(b.selected==4 and "预备队" or b.types[u.kind],u.count,math.floor(u.morale*100+.5)))
   for n=1,4 do if n>1 then UI.SameLine() end;action(tostring(n),"squad",n,b.selected==n,54,35) end
   UI.SameLine();btn("V 切换视角",false,function()t.switchByButton=true end,150*k,35*k)
   UI.SameLine();action(("援护 %.1fs"):format(b.cooldown),"aid",nil,true,175,35)
  end)
  pane("home_live",1455,290,434,115,function()action("查看主角  [Home]","home",nil,false,302,42);action("派遣主角到防区","dispatchHero",nil,t.dispatchHero,302,42)end)
  return
 end
 pane("threat_card",1460,116,397,120,function()
  heading("哨报");Type.wrap(b:forecast())
 end)
 pane("deployment",1460,261,398,510,function()

  heading("驻防小队")
  for n,u in ipairs(b.units) do
   local pos=u.eta>0 and ("行军 %.1f 秒"):format(u.eta) or b.zones[u.zone] or "待命"
   action(("%s    %d 人\n%s    士气 %d%%##s%d"):format(n==4 and "预备队" or b.types[u.kind],u.count,pos,math.floor(100*u.morale+.5),n),"squad",n,n==b.selected,345,76)
  end
  action("查看主角  [Home]","home",nil,false,345,53)
 end)
 for z=1,3 do pane("deploy_zone"..z,62+(z-1)*440,924,427,110,function()
  local n=0;for _,u in ipairs(b.units) do if u.eta==0 and u.zone==z then n=n+u.count end end
  btn(("%s  ·  %d 人驻防"):format(b.zones[z],n),t.zone==z,function()t:deployHere(z)end,410*k,84*k,true)
 end) end
 pane("deploy_confirm",1448,827,417,211,function()
  heading(("可用调令 %d / 2"):format(b.orders))
  action("调动所选队伍 [G]","move",nil,false,365,53)
  action("开始本波 [Enter]","start",nil,true,365,59)
 end)
end