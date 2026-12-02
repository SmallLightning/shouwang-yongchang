-- Task-local adaptation of YC-012A/panel.lua; same gameplay controls and layout.
local D=require("Dora")
local UI=require("ImGui")
local Story=require("story")
local C=require("registry_data")
return function(g)
    UI.SetDefaultFont("sarasa-mono-sc-regular",18)
    local buf=D.Buffer(192)
    local controls=false;local reset=false;local last=""
    -- Protect existing panel geometry from arbitrary player text; keep the full saved name.
    local function displayName(name)
        local cut=utf8.offset(name,9)
        return cut and name:sub(1,cut-1).."…" or name
    end
    local function dialogue(text)
        local limit=math.max(8,math.floor((D.App.visualSize.width-64)/18))
        local line={}
        for _,code in utf8.codes(text) do
            if code==10 or #line>=limit then UI.Text(table.concat(line));line={} end
            if code~=10 then line[#line+1]=utf8.char(code) end
        end
        if #line>0 then UI.Text(table.concat(line)) end
    end
    local hovered={}
    local function click(text,f)
        local pressed=UI.Button(text)
        local over=UI.IsItemHovered()
        if g.chapterHost and over and not hovered[text] then g.chapterHost:emit("UI_HOVER") end
        hovered[text]=over
        if pressed then if g.chapterHost then g.chapterHost:emit("UI_PRESS") end;f() end
    end
    return function()
        local s=g.story;local page=s.page;local active=page=="探索" or page=="演练"
        local target=Story.nodes[s.step];local area=g.map:zone()
        UI.SetNextWindowPos(D.Vec2(14,12),"Always",D.Vec2(0,0))
        UI.Begin("守望·永昌  /  乡土初识###chapter",{"AlwaysAutoResize","NoCollapse","NoSavedSettings","NoMove"},function()
            if page=="声明" then
                UI.Text("序章的未来城破、时空回溯及三波乡防为虚构。第一章发生于1556年，永昌堡尚未建成。")
                click("开始第一章",function() s:advanceIntro() end)
                if D.Content:exist(g.savePath) then UI.SameLine();click("继续检查点",function() if not g:restore() then last="检查点无效，可重新开场。" end end) end
            elseif page=="序章" then
                UI.Text("未来 · 失守之夜");UI.Text("城头的灯灭了。你伸手扶住残玉，耳边忽然响起船桨声。")
                click("睁开眼睛",function() s:advanceIntro() end)
            elseif page=="命名" then
                UI.Text("嘉靖三十五年 · 河埠头");UI.Text("老船家：孩子，醒了？我该怎么称呼你？")
                local enter=UI.InputText("姓名",buf,{"EnterReturnsTrue"})
                if UI.Button("应声上岸") or enter then s:advanceIntro(buf.text);g:save() end
            elseif page=="结尾" then
                UI.Text("上金战役取得胜利。"..displayName(s.name).."成为王氏义师核心成员。")
                UI.Text(("本防区损耗 %d  ·  援护 %d 次"):format(s.loss,s.aid))
                UI.Text(("伤员 %d　物资损失 %d　防区救援 %d"):format(s.wounded,s.suppliesLost,s.rescued))
                if s.suppliesLost>s.rescued then
                    UI.Text("王德：救下的乡亲先歇脚，缺的粮物一起补。")
                elseif s.rescued>0 then
                    UI.Text("王德：乡亲接回来了。劳你陪我去看看伤员。")
                else
                    UI.Text("王德：一起清点物资，看看谁还需要照应。")
                end
                UI.Text("第二章 · 烽火未息　乡民开始商议筑堡。")
                click("返回标题（保留检查点）",function() g.chapterHost:title() end)
            else
                UI.Text(("1556  /  第%d日   %s   %s   行动力 %d/3"):format(s.day,area and area.label or "乡间",displayName(s.name),s.ap))
                if page=="交谈" then
                    dialogue(s.last);click("继续  [E]",function() g:interact() end)
                elseif page=="探索" then
                    local who,d=g:nearest();local goal=g:target(target[2])
                    local dx,dz=goal.point[1]-g.map.x,goal.point[2]-g.map.y
                    UI.Text(("%s  ·  %s   %.1f H"):format(target[3],goal.name,math.sqrt(dx*dx+dz*dz)))
                    UI.Text(("粮草 %d%s　%s"):format(s.grain,s.carrying and "  /  肩上有一担粮" or "",s.last))
                    local offer=g.roadOffer
                    if offer and not s.optional["help_"..offer[1]] then UI.Text(offer[2].."　[I] "..offer[9]) end
                    local earned={};for k,offer in pairs(Story.sides) do local total=0;for day=1,s.day do if s.optional[day..k] then total=total+1 end end;if total>0 then earned[#earned+1]=offer[2].."+"..total end end
                    if #earned>0 then table.sort(earned);UI.Text("乡里相助　"..table.concat(earned,"　")) end
                    if d<=1.65 and who==target[2] then click("交谈 / 办事  [E]",function() g:interact() end)
                    else click(g.route and "停止引路" or "沿路前往  [H]",function() if g.route then g.route=nil elseif not g:guide() then last="先回到最近的街道，再启用引路。" end end) end
                    if d<=1.65 and Story.sides[who] and not s.optional[s.day..who] then
                        UI.SameLine();click(Story.sides[who][1].." (-1 AP)",function() if s:side(who) then g:save() end end)
                    end
                elseif page=="演练" then
                    local b=s.battle
                    UI.Text(("第 %d/%d 波  ·  %s  ·  %s压力最高"):format(b.wave,b.waves,b.phase,b.zones[b:threat()]))
                    UI.Text("哨报　"..b:forecast())
                    if b.phase=="交战" then
                        UI.Text(("主陆 %.1f　侧翼 %.1f　水岸 %.1f　[J] 援护当前所选防区"):format(table.unpack(b.pressure)))
                        click("主陆",function() g.sector=1 end);UI.SameLine();click("侧翼",function() g.sector=2 end);UI.SameLine();click("水岸",function() g.sector=3 end)
                        UI.SameLine();click("援护 "..b.zones[g.sector or 1],function() b:intent(g.sector or 1) end)
                    else
                        UI.Text(("剩余调度 %d　行军途中不计战力"):format(b.orders))
                        for i,u in ipairs(b.units) do
                            local tag=u.eta>0 and ("行军 %.1fs"):format(u.eta) or (b.zones[u.zone] or "预备")
                            click(("%s%d · %d人 %s%s"):format(b.types[u.kind],i,u.count,tag,i==b.selected and " ◀" or ""),function() b.selected=i end)
                            if i%2==1 then UI.SameLine() end
                        end
                        for z=1,3 do click("调往"..b.zones[z],function() b:order(b.selected,z) end);UI.SameLine() end
                        click("开始本波",function() b:start() end)
                    end
                end
            end
            if last~="" then UI.Text(last) end
            if active then
                UI.Text("WASD 行走　Shift 跑　I 调查　右拖环绕　滚轮调距　R 回正　Esc 返回标题")
                click("操作与进度",function() controls=not controls end)
            end
            if controls and active or page=="结尾" then
                UI.Text("滚轮调远近；F 交谈或开门，V 开窗。")
                UI.Text("H 引路 / 手动移动取消　F/E 对话　J 援护　F10 退出")
                if not reset then click("重新开章",function() reset=true end)
                else click("确定重开",function() g:restart();buf.text="";reset=false;last="" end);UI.SameLine();click("保留进度",function() reset=false end) end
            end
            g.panelHover=UI.IsWindowHovered() or UI.IsAnyItemActive()
        end)
    end
end