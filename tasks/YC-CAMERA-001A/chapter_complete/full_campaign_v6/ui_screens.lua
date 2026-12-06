local Type=require("ReadableType")
-- Dora SSR 1.10.2 全屏满幅扩展功能界面（严格对齐 HTML 原型 1920x1080 比例与大按钮尺寸）
local D = require("Dora")
local Style=require("VoxelStyle")
local Guide=require("ExplorationGuide")
local UI = require("ImGui")

local M = {}

local Story=require("story")
local inventory=require("BagItems").list
local MAP_INFO = {
    { id="dock",    name="内弯码头", tag="开场 · 出生点", icon="guide", desc="舒缓 S 形主河道内弯岸段，泊有渡船与运粮木栈。主角自未来苏醒于此，被老船家所救。" },
    { id="market",  name="水乡街市", tag="生活区", icon="bag", desc="沿河青石板主街，白墙黛瓦、茶铺米行与铁匠铺鳞次栉比。" },
    { id="hall",    name="王氏宗祠", tag="议事中枢", icon="codex", desc="英桥王氏聚族议事之所。王沛、王德、王叔杲在此商议乡兵操练与乡土长期防务。" },
    { id="bridge",  name="主石桥",   tag="咽喉要道", icon="map", desc="横跨 S 形主河道中段收窄处的单孔石拱桥，亦是上金抗倭时的关键防区。" },
    { id="granary", name="农田粮仓", tag="粮草要地", icon="grain", desc="聚落东南大片稻田与公仓，设有独立粮草运输口，平时运粮、战时需派乡兵看守。" },
    { id="drill",   name="乡兵校场", tag="军事训练", icon="weapon", desc="王德操练弓箭手、长枪兵、刀盾兵的开阔场地，第一天夜晚将在此进行教学演练。" },
    { id="restaurant", name="永昌小馆", tag="家园 · 餐馆", icon="basket", desc="战后于永昌堡内开设的乡土小馆，可烹制鱼丸、麦饼、瓯柑茶等温州风味招待邻里旧友。", homeOnly=true },
    { id="villa",   name="自家小院", tag="家园 · 宅邸", icon="jade", desc="永昌堡内的自家宅院与菜畦，可自由布置家私、照料作物、更换时辰并翻阅记忆青石碑。", homeOnly=true },
    { id="shop",    name="家私铺",   tag="家园 · 采买", icon="crate", desc="采买各类明式木器家私、灯笼盆景与农作物种子的铺面。", homeOnly=true },
}

local BINGSHU = {
    { "兵种", "弓箭手 · 远程压制", "依托河岸高台与石桥栏杆远程倾泻箭雨，箭矢有飞行时间，宜与刀盾或长枪配合。" },
    { "兵种", "长枪兵 · 阻挡冲锋", "以长柄白蜡杆列阵拒敌，克制敌军正面突击，是守住主石桥口与街巷狭窄咽喉的核心力量。" },
    { "兵种", "刀盾兵 · 防御护民", "藤牌配腰刀，伤亡率最低、士气稳固，擅长死守粮仓运输口或掩护受伤小队后撤。" },
    { "战术", "波次间暂停调度（上限 2 条）", "波次间隙可抽调幸存小队与预备队，行军途中不计防区战力，需算准路网耗时。" },
    { "时空能力", "残时玉 · 局部回溯与险胜改写", "可回溯至战前重新布阵，或以时空能量险胜推进；但不可改变王沛、王德等重大历史结局。" },
}

local TUJIAN = {
    { "人物", "王沛 · 王德 · 王叔杲（历史人物）", "嘉靖三十五年（1556）率王氏义师于上金抗倭，其后由王叔果、王叔杲等倡议筑堡。" },
    { "建筑", "1556 开放聚落与王氏宗祠", "嘉靖三十五年时永昌堡尚未动工，聚落沿 S 形河道自然铺展，以白墙黛瓦、石桥与宗祠为精神中枢。" },
    { "地方文化", "宁村汤和信俗（独立历史脉络）", "【历史边界说明】汤和并非永昌堡建造者，宁村所城与永昌堡为两条独立历史脉络。第四章将由虚构的宁村来客以体素动画介绍巡游、拼字龙灯、拦街福与百家宴。" },
    { "历史记录", "嘉靖三十五年上金抗倭", "据《永昌堡十三进士与抗倭纪略》等史料记载，1556 年十月初九王沛、王德率义师于上金迎击倭寇；三波分段为游戏化演绎。" },
}

function M.new(g, uiState, styledBtn)
    local st = {
        help = false,
        confirm = nil,
        setTab = "画面",
        resPending = nil,
        resCountdown = 0,
        invCat = "全部",
        invSel = 1,
        codexTab = "兵书",
        codexIdx = 1,
        toast = "",
        toastT = 0,
        cfg = {
            resIdx = ({[1280]=1,[1600]=2,[1920]=3,[2560]=4})[D.App.bufferSize.width] or 2, resList = { "1280×720", "1600×900", "1920×1080", "2560×1440" },
            uiScale=100,
        }
    }

    local prefs=require("UISettings").new(g)
    st.cfg.resList=prefs.resLabels
    st.cfg.resIdx=prefs:currentResIndex()
    uiState.settings=prefs;uiState.screen=st
    g.chapterHost.h.r.sens=prefs.sensitivity/55
    local function showToast(msg) st.toast = msg; st.toastT = 2.4 end

    local function fullFrame(fn)
        local sc=uiState.view.k
        UI.PushStyleVar("WindowPadding", D.Vec2(24*sc,20*sc), function()
            UI.PushStyleVar("FramePadding", D.Vec2(16*sc,10*sc), function()
                UI.PushStyleVar("ItemSpacing", D.Vec2(14*sc,14*sc), fn)
            end)
        end)
    end

    local function cycleRow(label, list, idxKey, rowW)
        Type.text(label)
        UI.SameLine(rowW - 360)
        styledBtn("  " .. list[st.cfg[idxKey]] .. "  ▸##" .. idxKey, false, function()
            st.cfg[idxKey] = (st.cfg[idxKey] % #list) + 1
        end, 300*uiState.view.k, 46*uiState.view.k)
        UI.Separator()
    end

    return function(dt)
        if st.toastT > 0 then st.toastT = st.toastT - (dt or 0.016) end
        st.resPending=prefs.pending
        if st.resPending then
            st.resCountdown=st.resPending.deadline-D.App.totalTime
            if st.resCountdown<=0 then prefs:finish(false);st.resPending=nil;showToast("已恢复原显示模式") end
        end
        uiState.modal=nil
        local ov = uiState.overlay
        if not ov and not st.resPending then return false end

        local vs = D.App.visualSize
        local vw, vh = vs.width, vs.height
        local view=uiState.view
        local sx, sy = view.k,view.k
        local function px(x) return x * sx end
        local function py(y) return y * sy end

        fullFrame(function()
            -- 顶部右侧通用返回按钮（暂停除外）
            if not (st.confirm or st.resPending) then
            if ov ~= "pause" then
                UI.SetNextWindowPos(Style.pos(view,1864,44), "Always", D.Vec2(1, 0))
                UI.SetNextWindowBgAlpha(0)
                UI.Begin("###ext_top_back", { "NoDecoration", "AlwaysAutoResize", "NoSavedSettings", "NoMove" }, function()
                    styledBtn("  返回 [Esc]  ", false, function()
                        if ov == "settings" then uiState.overlay = uiState.prevOverlay; uiState.prevOverlay = nil
                        else uiState.overlay = nil end
                    end, px(210), py(52))
                end)
            end

            if ov == "pause" then
                -- 中左：无外框悬浮木质菜单列（与 HTML 1:1 一致）
                UI.SetNextWindowPos(Style.pos(view,340,180), "Always", D.Vec2(0, 0))
                UI.SetNextWindowSize(D.Vec2(px(622),py(766)), "Always")
                UI.SetNextWindowBgAlpha(0)
                UI.Begin("###pause_menu", { "NoDecoration", "NoSavedSettings", "NoMove" }, function()
                    local bw, bh = px(540), py(78)
                    if not st.slotMode then styledBtn("继续游戏   [Esc]", true, function() uiState.overlay = nil end, bw, bh, true) end
                    local slots=require("SaveSlots")
                    if st.slotMode then
                        for i,summary in ipairs(st.slotCards) do
                            styledBtn(("槽位 %d  %s"):format(i,summary:gsub("  |  "," · ")),false,function()
                                local write=st.slotMode=="save"
                                local function choose()
                                    local ok=slots.use(g,i,write)
                                    st.slotMode=nil
                                    if ok then showToast((write and "已保存" or "已读入").." · 槽位 "..i)
                                    else showToast("存档不可用") end
                                end
                                if write and summary~="空位" then st.confirm={title="覆盖槽位 "..i.."？",msg=summary,ok=choose} else choose() end
                            end,bw,py(56),true)
                        end
                        styledBtn("返回暂停菜单",false,function() st.slotMode=nil end,bw,py(52));return
                    end
                    styledBtn("选择槽位保存",false,function()st.slotCards=slots.cards(g);st.slotMode="save" end,bw,bh,true)
                    styledBtn("选择槽位读取",false,function()st.slotCards=slots.cards(g);st.slotMode="load" end,bw,bh,true)
                    styledBtn("游戏设置（五分类）", false, function() uiState.prevOverlay = "pause"; uiState.overlay = "settings" end, bw, bh, true)
                    styledBtn("操作帮助", false, function() st.help = not st.help end, bw, py(66), true)
                    styledBtn("脱离卡死（回到安全点）", false, function()
                        local host = g.chapterHost
                        if host then
                            host.airAge = nil; host.air = 0; host.wallAscent = nil
                            if host.tactics and host.tactics.b and host.tactics.field then
                                local b = host.tactics.b
                                local pad = host.tactics.field.pads[host.tactics.zone or 1] or host.tactics.field.pads[1]
                                if pad then b.hero.x, b.hero.z = pad[1], pad[2]; b.hero.footY = g.map:elevation(pad[1], pad[2]) end
                            else
                                local anchor = (g:target("uncle") or g:target("boat")).point
                                g.map.x, g.map.y = anchor[1], anchor[2]
                                g.map.z = g.map:elevation(anchor[1], anchor[2])
                                g.route = nil
                            end
                        end
                        uiState.overlay = nil
                        showToast("已脱离卡死，回到安全空地")
                    end, bw, py(66), true)
                    styledBtn("返回主菜单 / 声明页", false, function()
                        st.confirm = { title = "返回声明页？", msg = "将重新开始本章节，确认继续吗？", ok = function() g.chapterHost:title(); uiState.overlay = nil end }
                    end, bw, bh, true)
                    styledBtn("退出游戏", false, function()
                        st.confirm = { title = ("退出《%s》？"):format(Style.gameTitle), msg = "确认保存并退出程序吗？", ok = function() g:save(); g.chapterHost.exitRequested=true end }
                    end, bw, bh, true)
                end)

                -- 右侧：透明内容叠在底层 8px 阶梯切角卡片之上
                UI.SetNextWindowPos(Style.pos(view,1002,281), "Always", D.Vec2(0, 0))
                UI.SetNextWindowSize(D.Vec2(px(680),py(523)), "Always")
                UI.SetNextWindowBgAlpha(0)
                UI.Begin("###pause_status", { "NoDecoration", "NoSavedSettings", "NoMove" }, function()
                    Type.color(D.Color(0xFFDFBC8B), "当前章节状态")
                    UI.Separator()
                    local book = require("CampaignBook")
                    local day = g.story.day or 1
                    local chapTitle = g.story.optional and g.story.optional.atHome and "自由家园《永昌水乡·日常》"
                        or (day <= 3 and "第一章《乡土初识·上金烽烟》"
                        or day <= 5 and "第二章《烽火乡关·忠烈》"
                        or day <= 7 and "第三章《石筑永昌·合拢》"
                        or day <= 9 and "第四章《百年守望·家风》"
                        or "尾声《记忆长存·古今重逢》")
                    local eraYear = (book.years and book.years[day]) or "嘉靖三十五年"
                    Type.text("章节：" .. chapTitle)
                    Type.text(("时间：%s · 第 %d 日"):format(eraYear, day))
                    Type.text(("主角：%s  ·  行动力 %d / 3"):format(g.story.name ~= "" and g.story.name or "顾溯川", g.story.ap))
                    Type.text(("粮草：%d  ·  游戏世界已暂停（防输入穿透）"):format(g.story.grain))
                    UI.Separator()
                    Type.color(D.Color(0xFFDFBC8B), st.help and "基础键位与操作说明" or "快捷提示（点击左侧「操作帮助」展开）")
                    if st.help then
                        Type.text("WASD 移动 · E 交谈 · H 沿路前往 · F/V 开关门窗")
                        Type.text("跟拍移动鼠标转镜 · 按住 Alt 呼出指针 · 总览右键拖动")
                        Type.text("M 舆图 · B 行囊 · T 兵书 · L 典籍 · Y 战斗回溯")
                    end
                end)

            elseif ov == "settings" then
                -- 左栏：无外框悬浮五分类导航（与 HTML 1:1 一致，左对齐锐利方块按钮）
                UI.SetNextWindowPos(Style.pos(view,40,144), "Always", D.Vec2(0, 0))
                UI.SetNextWindowSize(D.Vec2(px(300),py(760)), "Always")
                UI.SetNextWindowBgAlpha(0)
                UI.Begin("###set_nav", { "NoDecoration", "NoSavedSettings", "NoMove" }, function()
                    for _, tab in ipairs({ "画面设置", "声音设置", "操作设置", "游戏设置", "辅助功能" }) do
                        local short = tab:sub(1, 6)
                        local isOn = (st.setTab == tab or st.setTab == short)
                        styledBtn(tab, isOn, function() st.setTab = tab end, px(260), py(62), true)
                    end
                end)

                -- 右栏：透明内容叠在底层 8px 阶梯切角暖墨大面板上（1490 x 760）
                local rW = px(1476)
                UI.SetNextWindowPos(Style.pos(view,376,154), "Always", D.Vec2(0, 0))
                UI.SetNextWindowSize(D.Vec2(rW, py(766)), "Always")
                UI.SetNextWindowBgAlpha(0)
                UI.Begin("###set_body", { "NoDecoration", "NoSavedSettings", "NoMove" }, function()
                    if st.setTab == "画面" or st.setTab == "画面设置" then
                        cycleRow("分辨率（修改后应用将触发 15 秒安全倒计时）", st.cfg.resList, "resIdx", rW)
                        Type.text("HD / FHD 采用窗口，匹配桌面像素的档位采用桌面全屏。")
                    elseif st.setTab=="声音设置" then
                        for _,v in ipairs({{"音乐音量","music"},{"环境音量","ambient"},{"音效音量","effects"}}) do
                            local pct=math.floor(prefs[v[2]]*100+.5)
                            Type.color(D.Color(0xFFDFBC8B), v[1])
                            UI.SameLine(px(220))
                            styledBtn("- 10%##dn_"..v[2], false, function() prefs:volume(v[2], math.max(0, pct-10)) end, px(110), py(46))
                            UI.SameLine(px(350))
                            Type.color(D.Color(0xFFF1EEE4), ("%3d%%"):format(pct))
                            UI.SameLine(px(465))
                            styledBtn("+ 10%##up_"..v[2], false, function() prefs:volume(v[2], math.min(100, pct+10)) end, px(110), py(46))
                            UI.SameLine(px(605))
                            UI.SetNextItemWidth(px(560))
                            local changed,n=UI.SliderInt("##sl_"..v[2],pct,0,100,"%d%%")
                            if changed then prefs:volume(v[2],n) end
                            UI.Dummy(D.Vec2(1, py(12)))
                            UI.Separator()
                            UI.Dummy(D.Vec2(1, py(8)))
                        end
                    elseif st.setTab=="操作设置" then
                        Type.text("WASD 移动 · Shift 奔跑 · 右拖观察 · 滚轮调距 · E 交谈")
                        Type.text("V 切镜 · 左键挥剑 / 右键格挡 · E/R 武学 · 空格跳跃")
                        local ch,n=UI.SliderInt("镜头灵敏度",prefs.sensitivity,10,100)
                        if ch then prefs.sensitivity=n;g.chapterHost.h.r.sens=n/55;prefs:save() end
                    elseif st.setTab=="游戏设置" then
                        local ch,v=UI.Checkbox("显示当前任务目标",prefs.showQuest)
                        if ch then prefs.showQuest=v;prefs:save() end
                    else
                        local ch,v=UI.Checkbox("减少界面动效",prefs.reduce)
                        if ch then prefs.reduce=v;prefs:save() end
                    end
                end)

                -- 底部无外框操作条（贴合底层细木界线，与 HTML 1:1 一致）
                UI.SetNextWindowPos(Style.pos(view,40,972), "Always", D.Vec2(0, 0))
                UI.SetNextWindowSize(D.Vec2(px(1840),py(96)), "Always")
                UI.SetNextWindowBgAlpha(0)
                UI.Begin("###set_ftr", { "NoDecoration", "NoSavedSettings", "NoMove" }, function()
                    Type.text(("当前生效分辨率：%s   ·   UI 缩放：%d%%"):format(tostring(D.App.bufferSize.width).."×"..tostring(D.App.bufferSize.height), st.cfg.uiScale))
                    UI.SameLine(px(1220))
                    styledBtn("恢复默认", false, function()
                        st.cfg.resIdx=prefs:defaultResIndex();for _,k in ipairs({"music","ambient","effects"}) do prefs:volume(k,1) end;prefs.reduce=false;prefs.sensitivity=55;prefs.showQuest=true;g.chapterHost.h.r.sens=1;prefs:save()
                        showToast("已恢复默认设置")
                    end, px(176), py(50))
                    UI.SameLine()
                    styledBtn("取消", false, function() uiState.overlay = uiState.prevOverlay; uiState.prevOverlay = nil end, px(140), py(50))
                    UI.SameLine()
                    styledBtn("应用设置", true, function()
                        if st.setTab=="画面" or st.setTab=="画面设置" then
                            if not prefs:request(st.cfg.resIdx) then showToast("当前显示器无法容纳此档位") end
                        else prefs:save();showToast("已保存设置") end
                    end, px(210), py(50))
                end)

            elseif ov == "inventory" then
                UI.SetNextWindowPos(Style.pos(view,137,153), "Always", D.Vec2(0, 0))
                UI.SetNextWindowBgAlpha(0)
                UI.Begin("###inv_tabs", { "NoDecoration", "AlwaysAutoResize", "NoSavedSettings", "NoMove" }, function()
                    for _,c in ipairs({ "全部", "装备", "材料", "粮食", "道具", "任务物品" }) do
                        styledBtn(c,st.invCat==c,function()st.invCat=c;st.invSel=1 end,
                            px(c=="任务物品" and 154 or 112),py(50))
                        UI.SameLine()
                    end
                end)
                local items={}
                for _,it in ipairs(inventory(g.story)) do
                    if st.invCat=="全部" or it.cat==st.invCat then items[#items+1]=it end
                end
                st.invSel=math.max(1,math.min(st.invSel,#items))
                local cur=items[st.invSel]
                UI.SetNextWindowPos(Style.pos(view,137,248), "Always", D.Vec2(0, 0))
                UI.SetNextWindowSize(D.Vec2(px(1043),py(672)), "Always")
                UI.SetNextWindowBgAlpha(0)
                UI.Begin("###inv_grid", { "NoDecoration", "NoSavedSettings", "NoMove" }, function()
                    local slots=math.max(10,math.ceil(#items/5)*5)
                    for i=1,slots do
                        local it=items[i]
                        if it then
                            local id=("%s##slot_%d"):format(it.name,i)
                            styledBtn(id,i==st.invSel,function()st.invSel=i end,px(180),py(145),false,false,
                                {item=true,caption=it.name,quantity=it.qty,equipped=it.equipped,
                                 icon=require("ArtIcons").items[it.name],jade=it.special})
                        else
                            styledBtn("##empty_"..i,false,nil,px(180),py(145),false,false,{item=true,empty=true})
                        end
                        if i%5~=0 then UI.SameLine() end
                    end
                end)
                UI.SetNextWindowPos(Style.pos(view,1213,248), "Always", D.Vec2(0, 0))
                UI.SetNextWindowSize(D.Vec2(px(539),py(560)), "Always")
                UI.SetNextWindowBgAlpha(0)
                UI.Begin("###inv_detail", { "NoDecoration", "NoSavedSettings", "NoMove" }, function()
                    local dark= D.Color(Style.ink)
                    if cur then
                        local art=require("ArtIcons")
                        if art.items[cur.name] then
                            Type.icon(art.items[cur.name],px(52));UI.SameLine()
                        end
                        Type.color(D.Color(cur.special and 0xff285d50 or Style.ink),cur.name)
                        Type.wrap(cur.quality.." · 持有 "..cur.qty,dark)
                        UI.Separator()
                        if cur.special then
                            Type.wrap("战中每波可回溯一次，战后可返回战前布阵。",dark)
                        end
                        Type.wrap(cur.desc,dark)
                        UI.Separator()
                        Type.wrap("获取来源："..(cur.source or "永昌聚落"),dark)
                        Type.wrap(cur.special and "核心剧情信物 · 不可丢弃" or "由章节任务管理",dark)
                    else Type.wrap("这个分类暂无物品。",dark) end
                end)
            elseif ov == "codex" then
                UI.SetNextWindowPos(Style.pos(view,56,138), "Always", D.Vec2(0, 0))
                UI.SetNextWindowBgAlpha(0)
                UI.Begin("###cdx_tabs", { "NoDecoration", "AlwaysAutoResize", "NoSavedSettings", "NoMove" }, function()
                    for _, t in ipairs({ "兵书", "图鉴", "任务日志", "角色详情" }) do
                        styledBtn("  " .. t .. "  ", st.codexTab == t, function() st.codexTab = t; st.codexIdx = 1 end, px(190), py(52))
                        UI.SameLine()
                    end
                end)

                UI.SetNextWindowPos(Style.pos(view,56,214), "Always", D.Vec2(0, 0))
                UI.SetNextWindowSize(D.Vec2(px(1808),py(760)), "Always")
                UI.SetNextWindowBgAlpha(0)
                UI.Begin("###cdx_body", { "NoDecoration", "NoSavedSettings", "NoMove", "NoScrollbar", "NoScrollWithMouse" }, function()
                    if st.codexTab=="图鉴" then
                        local titles={"水关","水乡","残时玉","乡兵阵列","烽烟","庭院"}
                        for j,title in ipairs(titles) do if j>1 then UI.SameLine() end
                            styledBtn(title,st.codexIdx==j,function()st.codexIdx=j end,px(225),py(53))
                        end
                        Type.wrap(({"石拱跨水，墙身从两岸接入水关。","石桥、河埠与沿岸街市连接两岸生活。","断环青玉凝聚乡人的记忆，只能回溯局部战局。","战前就位，波间调动。在途乡兵抵达后加入驻防。","哨报先到，远方的船影未必就是主攻。","留在永昌堡，可以耕种、开店或拜访旧友。"})[st.codexIdx])
                        styledBtn("查看人物立绘",false,function()st.codexTab="角色详情" end,px(275),py(49))
                        if st.codexIdx==1 then Type.wrap("史事与演绎 · 王沛、王德殉国与筑堡结局固定。")
                        elseif st.codexIdx==2 then Type.wrap(g.story.optional.folk and "已解锁 · 宁村来客的巡游、拼字龙灯与百家宴。宁村所城另有历史脉络。" or "第四章听宁村来客讲述独立信俗。汤和并非永昌堡建造者。")
                        elseif st.codexIdx==3 then
                            for i,echo in ipairs(require("VillageStories").echoes) do if (g.story.estate or {})["echo"..i] then Type.wrap(echo[1].." · "..echo[2]) end end
                        end
                    else
                    if st.codexTab == "兵书" then
                        uiState.bingshuRows = {}
                        for idx, b in ipairs(BINGSHU) do
                            local cp = UI.GetCursorScreenPos()
                            uiState.bingshuRows[idx] = 1080 - ((cp.y-view.y) / sy) - 24
                            UI.Indent(px(76))
                            Type.color(D.Color(0xFF8A5A3B), "[" .. b[1] .. "]  " .. b[2])
                            Type.wrap(b[3])
                            UI.Unindent(px(76))
                            UI.Dummy(D.Vec2(1, py(10)))
                            UI.Separator()
                            UI.Dummy(D.Vec2(1, py(4)))
                        end
                    elseif st.codexTab == "任务日志" then
                        Type.color(D.Color(0xff8a5a3b), ("当前主线：第 %d 日 · 节点 %d"):format(g.story.day, g.story.step))
                        Type.text(("粮草：%d  ·  今日行动力：%d / 3"):format(g.story.grain, g.story.ap))
                        UI.Separator()
                        styledBtn("  在舆图中定位目标 ▶  ", true, function() local n=Story.nodes[g.story.step];uiState.mapDest=n and n[2] or "dock";uiState.overlay="map" end, px(340), py(58))
                    else
                        local names={g.story.name,"王沛","王叔杲","王德"}
                        local roles={"断环青玉的持有者 · 第一章行旅","王氏宗祠 · 主持乡中考验","义师领袖 · 听取战后回报","王氏乡兵 · 探察敌情与筹措乡防"}
                        for i,name in ipairs(names) do
                            if i>1 then UI.SameLine() end
                            styledBtn(name, (st.person or 1)==i,function()st.person=i end,px(215),py(50))
                        end
                        Type.color(D.Color(0xff8a5a3b),roles[st.person or 1])
                    end
                    end
                end)

            elseif ov == "map" then
                if D.Mouse.leftButtonPressed and not uiState.mapMouse then
                    local m=UI.GetMousePos();local best=26^2
                    for _,hit in ipairs(uiState.atlasHits or {}) do
                        local d=((m.x-view.x)/sx-hit[2])^2+(1080-(m.y-view.y)/sy-hit[3])^2
                        if d<best then best=d;uiState.mapDest=hit[1] end
                    end
                end
                uiState.mapMouse=D.Mouse.leftButtonPressed
                -- 右侧满高地点详情栏（440 x 860，与左侧 1344 x 860 舆图严格齐平）
                UI.SetNextWindowPos(Style.pos(view,1424,134), "Always", D.Vec2(0, 0))
                UI.SetNextWindowSize(D.Vec2(px(440),py(860)), "Always")
                UI.SetNextWindowBgAlpha(0)
                UI.Begin("###map_side", { "NoDecoration", "NoSavedSettings", "NoMove", "NoScrollbar", "NoScrollWithMouse" }, function()
                    local sel={name=uiState.mapDest,tag="导航标记"};for _,ev in ipairs(require("RoadData")) do if ev[1]==uiState.mapDest then sel.name=ev[2] end end
                    for _, m in ipairs(MAP_INFO) do if m.id == uiState.mapDest then sel = m end end
                    Type.color(D.Color(0xFFDFBC8B), sel.name)
                    Type.text(sel.tag)
                    if sel.desc and sel.desc ~= "" then
                        UI.Separator()
                        Type.wrap(sel.desc)
                    end
                    UI.Separator()
                    Type.color(D.Color(0xFFDFBC8B), "快捷选择聚落地标：")
                    local showHome = (g.story.day == 9 or g.story.optional.atHome)
                    local visIdx = 0

                    for _, m in ipairs(MAP_INFO) do
                        if not m.homeOnly or showHome then
                            visIdx = visIdx + 1
                            styledBtn(m.name,uiState.mapDest==m.id,function()uiState.mapDest=m.id end,px(194),py(40),true,false,{icon=m.icon})
                            if visIdx % 2 == 1 then UI.SameLine() end
                        end
                    end
                    UI.Dummy(D.Vec2(1, py(6)))
                    UI.Separator()
                    UI.Dummy(D.Vec2(1, py(4)))
                    styledBtn("  沿路前往当前目标 [H]  ", true, function()
                        uiState.nav=uiState.mapDest
                        uiState.navName=sel.name
                        local destPt=require("Atlas").point(g,uiState.nav)
                        local id=require("Atlas").links[uiState.nav] or uiState.nav
                        if uiState.nav=="market" or uiState.nav=="restaurant" or uiState.nav=="villa" or uiState.nav=="shop" or g.story.optional.atHome then
                            if destPt then Guide.request(g.chapterHost,nil,destPt) end
                        elseif require("registry_data").targets[id] then Guide.request(g.chapterHost,id)
                        elseif destPt then Guide.request(g.chapterHost,nil,destPt) end
                        g.chapterHost.h.ui:setPage("hud");uiState.overlay=nil
                    end, px(396), py(50))
                end)
            end

            end -- Modal dialogs own all page input.
            -- 二次确认弹窗
            if st.confirm and not st.resPending then
                UI.SetNextWindowPos(D.Vec2(vw * 0.5, vh * 0.5), "Always", D.Vec2(0.5, 0.5))
                UI.SetNextWindowSize(D.Vec2(px(560),py(240)), "Always")
                UI.SetNextWindowBgAlpha(0)
                UI.Begin("###confirm_modal", { "NoDecoration", "NoSavedSettings", "NoMove" }, function()
                    uiState.modal="confirm"
                    Type.color(D.Color(0xFFDFBC8B), st.confirm.title)
                    UI.Separator()
                    Type.wrap(st.confirm.msg)
                    UI.Separator()
                    styledBtn("取消", false, function() st.confirm = nil end, px(220), py(52))
                    UI.SameLine()
                    styledBtn("确认执行", true, function() local fn = st.confirm.ok; st.confirm = nil; fn() end, px(260), py(52))
                end)
            end

            -- 分辨率 15 秒倒计时确认弹窗
            if st.resPending then
                UI.SetNextWindowPos(D.Vec2(vw * 0.5, vh * 0.5), "Always", D.Vec2(0.5, 0.5))
                UI.SetNextWindowSize(D.Vec2(px(620),py(260)), "Always")
                UI.SetNextWindowBgAlpha(0)
                UI.Begin("###res_modal", { "NoDecoration", "NoSavedSettings", "NoMove" }, function()
                    uiState.modal="resolution"
                    Type.color(D.Color(0xFFDFBC8B), "确认保留新分辨率：" .. st.cfg.resList[st.cfg.resIdx] .. " ？")
                    UI.Separator()
                    Type.wrap(("若画面异常，系统将在 %d 秒后恢复原显示模式。"):format(math.ceil(st.resCountdown)))
                    UI.Separator()
                    styledBtn("立即恢复", false, function() prefs:finish(false); st.resPending=nil; showToast("已恢复原显示模式") end, px(240), py(52))
                    UI.SameLine()
                    styledBtn("保留更改", true, function() if prefs:finish(true) then st.resPending=nil;showToast("已确认实际游戏画面尺寸") end end, px(280), py(52))
                end)
            end

            if st.toastT > 0 and st.toast ~= "" then
                UI.SetNextWindowPos(Style.pos(view,960,54), "Always", D.Vec2(0.5, 0))
                UI.SetNextWindowSize(D.Vec2(px(760), py(66)), "Always")
                UI.SetNextWindowBgAlpha(0)
                UI.Begin("###ext_toast", { "NoDecoration", "NoSavedSettings", "NoMove", "NoInputs", "NoScrollbar" }, function()
                    Type.color(D.Color(0xFFF3D9B0), st.toast)
                end)
            end
        end)
        return true
    end
end

return M
