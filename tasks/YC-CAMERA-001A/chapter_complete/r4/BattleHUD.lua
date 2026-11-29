-- Placement follows the four states in Antigravity's screens 27–30.
local D=require("Dora")
local UI=require("ImGui")
local phases={"战前布阵","战斗进行","波间调度","战后结算"}
local function heading(txt) UI.TextColored(D.Color(0xffdfbc8b),txt) end
return function(t,pane,btn,k)
 local b=t.b;if not b then return end
 local live=b.phase=="交战"
 local index=t.report and 4 or live and 2 or b.phase=="间歇" and 3 or 1
 local function action(text,op,v,sel,w,h) btn(text,sel,function() t:command(op,v) end,w and w*k,h and h*k,true) end
 pane("war_head",52,16,1820,76,function()
  heading("守 城 战");for i,name in ipairs(phases) do UI.SameLine();UI.TextColored(D.Color(i==index and 0xffffb598 or 0xfff1eee4),("  %d. %s   "):format(i,name)) end
 end)
 if t.report then
  pane("report_title",78,209,1660,122,function() heading("乡防纪事");UI.Text("上金乡防 · 战后结算") end)
  local stats={{"击退敌兵",b.kills},{"突破防线",b.escaped},{"伤员 / 物资损失",b.wounded.." / "..b.suppliesLost},{"救援乡亲",b.rescued}}
  for i,v in ipairs(stats) do pane("result"..i,82+(i-1)*442,364,418,133,function() heading(v[1]);UI.Text(tostring(v[2])) end) end
  pane("front_result",90,552,1570,307,function()
   heading("各防区结果")
   for z=1,3 do UI.Text(("%s    突破 %d 人次"):format(b.zones[z],b.zoneLoss[z])) end
   UI.Separator();UI.Text(("共 %d 波    援护 %d 次"):format(b.waves,b.aid))
  end)
  pane("rewind_after",80,944,645,90,function()btn("残时玉 · 重返战前布阵",false,function()t.pendingRewind=true end,465*k,56*k)end)
  pane("result_done",1458,944,390,90,function()btn("继续剧情  [F]",true,function()t.pendingExit=true end,352*k,56*k)end)
  return
 end
 pane("war_brief",65,105,live and 660 or 1190,83,function()
  heading(("第 %d / %d 波   ·   %s"):format(b.wave,b.waves,phases[index]))
  if not live then UI.Text(t.notice) end
 end)
 if live then
  pane("enemy_news",1415,114,442,107,function()heading("敌情");UI.Text(b.zones[b:threat()].."压力最高  ·  击退 "..b.kills)end)
  for z=1,3 do pane("zone_card"..z,1505,413+(z-1)*105,358,92,function()
   action(("%s    压力 %.1f"):format(b.zones[z],b.pressure[z]),"zone",z,t.zone==z,320,55)
  end) end
  pane("hero_status",72,895,590,136,function()
   heading(b.heroMode and "顾溯川 · 参战" or "全局观察")
   UI.Text(("体力 %.0f / 48    已击退 %d"):format(b.hero.hp,b.kills))
   UI.Text("J 挥击   K 格挡   空格 翻滚   Y 回溯")
  end)
  pane("live_actions",1084,913,765,125,function()
   local u=b.units[b.selected]
   UI.Text(("%s　%d 人　士气 %d%%"):format(b.selected==4 and "预备队" or b.types[u.kind],u.count,math.floor(u.morale*100+.5)))
   for n=1,4 do if n>1 then UI.SameLine() end;action(tostring(n),"squad",n,b.selected==n) end
   UI.SameLine();btn("切换视角 [V]",false,function() t.switchByButton=true end)
   UI.SameLine();action(("援护 %.1fs"):format(b.cooldown),"aid",nil,true)
  end)
  return
 end
 pane("deployment",1460,132,398,630,function()
  heading("待命部队  /  行军 ETA");UI.Separator()
  for n,u in ipairs(b.units) do
   local pos=u.eta>0 and ("行军 %.1f 秒"):format(u.eta) or b.zones[u.zone] or "待命"
   action(("%s    %d 人\n%s    士气 %d%%##s%d"):format(n==4 and "预备队" or b.types[u.kind],u.count,pos,math.floor(100*u.morale+.5),n),"squad",n,n==b.selected,345,98)
  end
  UI.TextWrapped(t.ordersLog or "选择小队，再指定防区。行军途中暂不计战力。")
 end)
 for z=1,3 do pane("deploy_zone"..z,78+(z-1)*440,910,421,118,function()
  local n=0;for _,u in ipairs(b.units) do if u.eta==0 and u.zone==z then n=n+u.count end end
  action(("%s  ·  %d 人驻防"):format(b.zones[z],n),"zone",z,t.zone==z,384,62)
 end) end
 pane("deploy_confirm",1448,827,417,211,function()
  heading(("可用调令 %d / 2"):format(b.orders))
  action("调动所选队伍 [G]","move",nil,false,365,53)
  action("开始本波 [Enter]","start",nil,true,365,59)
 end)
end