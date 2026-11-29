-- 《守望·永昌》Dora SSR 1.10.2 原生 60fps 体素 UI 渲染层
-- 支持：探索 HUD + 升级 1 精修对话（逐帧汇聚/解构、立绘共生漂散、继续块呼吸、选项悬停轮转、点击朱砂压印、残时玉折痕）+ 暂停竖排柱 + 1556 手绘舆图
local D = require("Dora")
local Story = require("story")
local C = require("registry_data")

local M = {}

local COL = {
    ink      = 0xFF2E2924,
    moon     = 0xFFF1EEE4,
    paper    = 0xFFF3EFE4,
    honey    = 0xFFC89B63,
    honeyHi  = 0xFFDFBC8B,
    sandal   = 0xFF8A5A3B,
    cinnabar = 0xFFB5402F,
    cinDark  = 0xFF732318,
    willow   = 0xFFA5AE6A,
    jade     = 0xFF6FA597,
    jadeDark = 0xFF3E6A5F,
    river    = 0xFF648F84,
    stone    = 0xFFD6CFBB,
    shadow   = 0x7016100A,
}

local function splitChars(str)
    local out = {}
    if not str or str == "" then return out end
    for _, code in utf8.codes(str) do
        out[#out + 1] = utf8.char(code)
    end
    return out
end

local function parseSpeaker(line, heroName)
    if not line or line == "" then return heroName or "顾溯川", "" end
    local s, body = line:match("^(.-)：(.*)$")
    if s and s ~= "" then return s, body end
    return "旁白", line
end

local function makeRect(dn, x, y, w, h, argb)
    if math.abs(w) < .001 or math.abs(h) < .001 then return end
    dn:drawPolygon({
        D.Vec2(x, y), D.Vec2(x + w, y), D.Vec2(x + w, y + h), D.Vec2(x, y + h)
    }, D.Color(argb))
end

local function draw3DCube(dn, x, y, w, h, depth, topCol, frontCol)
    makeRect(dn, x + 2, y - depth - 3, w, 4, COL.shadow)
    makeRect(dn, x, y - depth, w, depth, frontCol)
    makeRect(dn, x, y, w, h, topCol)
    makeRect(dn, x, y + h - 2, w, 2, 0x55FFF8E8)
end

local function drawSteppedBox(dn, x, y, w, h, argb, hiCol)
    local u = 8
    -- 8px 阶梯切角体素面板（与 HTML .ext-card 完全一致）
    makeRect(dn, x + u * 2, y, w - u * 4, h, argb)
    makeRect(dn, x + u, y + u, w - u * 2, h - u * 2, argb)
    makeRect(dn, x, y + u * 2, w, h - u * 4, argb)
    if hiCol then
        makeRect(dn, x + u * 2, y + h - 2, w - u * 4, 2, hiCol)
    end
end

local function addLabel(parent, text, size, x, y, argb, anchorX, anchorY, maxW)
    local base=math.min(D.View.size.width/1920,D.View.size.height/1080)
    size=math.floor(size*(size<=26 and 1.36 or 1.08)*math.max(1,.75/base)+.5)
    local sh = D.Label("sarasa-mono-sc-regular", size)
    sh.text = text
    sh.color = D.Color(0xB0140E08)
    sh.anchor = D.Vec2(anchorX or 0, anchorY or 0.5)
    if maxW then sh.textWidth = maxW; sh.alignment = "Left" end
    sh.position = D.Vec2(x + 2, y - 2)
    parent:addChild(sh)

    local lb = D.Label("sarasa-mono-sc-regular", size)
    lb.text = text
    lb.color = D.Color(argb or COL.moon)
    lb.anchor = D.Vec2(anchorX or 0, anchorY or 0.5)
    if maxW then lb.textWidth = maxW; lb.alignment = "Left" end
    lb.position = D.Vec2(x, y)
    parent:addChild(lb)
    return lb
end

local MAP_NODES = {
    { id = "dock",    name = "内弯码头", x = 350, y = 260, kind = "dock" },
    { id = "market",  name = "水乡街市", x = 440, y = 450, kind = "house" },
    { id = "hall",    name = "王氏宗祠", x = 310, y = 710, kind = "hall" },
    { id = "bridge",  name = "主石桥",   x = 640, y = 490, kind = "bridge" },
    { id = "bridge2", name = "次石桥",   x = 840, y = 690, kind = "bridge" },
    { id = "granary", name = "农田粮仓", x = 900, y = 380, kind = "house" },
    { id = "drill",   name = "乡兵校场", x = 760, y = 210, kind = "house" },
    { id = "houses",  name = "临河民居", x = 550, y = 300, kind = "house" },
}

function M.new(g)
    local root = D.Node()
    g.campaignInk=root
    root.order = 50
    D.Director.ui:addChild(root)

    local canvas = D.Node()
    root:addChild(canvas)

    local curtain=D.DrawNode();canvas:addChild(curtain);curtain.order=190;local pageKey,transitionAge=nil,1
    local staticNode = D.Node()
    canvas:addChild(staticNode)

    local animNode = D.DrawNode()
    animNode.order = 20
    canvas:addChild(animNode)

    -- The native reference font in ImGui can remain very small on HD/FHD;
    -- paint captions in design pixels while the ImGui item owns focus and clicks.
    local inkLayer=D.Node();inkLayer.order=26;canvas:addChild(inkLayer)
    local inkRoot=D.DrawNode();inkLayer:addChild(inkRoot)
    local art=require("ArtIcons")
    local inkSprites={}
    local lifts={}
    local inkLabels={}
    local textLabels={}
    local inlinePool={}
    local cooldownInk=D.DrawNode();cooldownInk.order=3;inkLayer:addChild(cooldownInk)
    local function inkButtons(state,scale)
        inkRoot:clear()
        local visible=state.buttonInk or {}
        for i,v in ipairs(visible) do
            local x,y,w,h=v.x/scale,1080-(v.y+v.h)/scale,v.w/scale,v.h/scale
            local color=v.hot and 0xff8a5a3b or v.selected and COL.cinnabar or 0xec403831
            if v.label:find("敌占",1,true) then
                local wave=.5+.5*math.sin(D.App.totalTime*5)
                color=0xff000000|((158+math.floor(48*wave))<<16)|((54+math.floor(45*wave))<<8)|46
            end
            local id,kind=art.forButton(v,g.story.battle)
            if kind=="shortcut" then
                local old=lifts[id] or 0;local target=v.hot and 3 or 0
                lifts[id]=old+(target-old)*(1-math.exp(-17*math.min(.1,D.App.deltaTime)))
                y=y+lifts[id]
            end
            if id=="jade" then color=v.hot and 0xff526859 or 0xf03d4d43 end
            drawSteppedBox(inkRoot,x,y,w,h,color,id=="jade" and COL.jade or 0x99c89b63)
            local percent=v.label:match("敌占 (%d+)%%")
            if percent then
                local width=math.min(w-16,(w-16)*tonumber(percent)/100)
                makeRect(inkRoot,x+8,y+3,w-16,4,0xff58392e)
                makeRect(inkRoot,x+8,y+3,width,4,0xffedc47c)
            end
            if id=="jade" then
                local light=(math.floor(110+80*(.5+.5*math.sin(D.App.runningTime*2)))<<24)|0x90c6ae
                makeRect(inkRoot,x+12,y+9,3,h-18,light);makeRect(inkRoot,x+8,y+8,3,h-16,COL.jade);makeRect(inkRoot,x+16,y,w-32,3,COL.jade)
                makeRect(inkRoot,x+w-11,y+8,3,h-16,COL.jade)
            end
            local sp=inkSprites[i]
            if sp and sp.id~=id then sp.node:removeFromParent();inkSprites[i]=nil;sp=nil end
            if id then
                local side=kind=="shortcut" and 53 or kind=="item" and 68 or 43
                if not sp then sp={id=id,node=art.add(inkLayer,id,side)};inkSprites[i]=sp end
                sp.node.visible=true;sp.node.position=D.Vec2(kind=="shortcut" and x+w/2 or x+side/2+12,kind=="shortcut" and y+h*.60 or y+h*.52)
            end
            local n=inkLabels[i]
            if not n then n=D.Label("sarasa-mono-sc-regular",43);inkLayer:addChild(n);inkLabels[i]=n end
            n.visible=true;n.text=v.label;n.color=D.Color(COL.moon)
            local k=math.min(math.max(1,.75/scale),(h-8)/math.max(1,n.height),(w-16)/math.max(1,n.width))
            v.drawn={x=x*scale,y=(1080-y-h)*scale,w=w*scale,h=h*scale,glyphH=n.height*k*scale,glyphW=n.width*k*scale}
            n.scaleX=k;n.scaleY=k;n.anchor=D.Vec2(v.left and 0 or .5,.5)
            if kind=="shortcut" then n.scaleX=.41;n.scaleY=.41;n.anchor=D.Vec2(.5,.5);n.position=D.Vec2(x+w*.5,y+13)
            elseif id then n.anchor=D.Vec2(0,.5);local k=math.min(kind=="item" and .65 or .64,(w-(kind=="item" and 94 or 67))/math.max(1,n.width));n.scaleX=k;n.scaleY=k
                n.position=D.Vec2(x+(kind=="item" and 91 or 66),y+h*.5)
            else n.position=D.Vec2(v.left and x+8 or x+w*.5,y+h*.5) end
            v.drawn.glyphH=n.height*n.scaleY*scale;v.drawn.glyphW=n.width*n.scaleX*scale
        end
        for i=#visible+1,#inkLabels do inkLabels[i].visible=false;if inkSprites[i] then inkSprites[i].node.visible=false end end
        local active={};cooldownInk:clear()
        for i,v in ipairs(state.inlineIcons or {}) do
            local key=v.id..i
            local sprite=inlinePool[key]
            if not sprite then sprite=art.add(inkLayer,v.id,32);inlinePool[key]=sprite end
            active[key]=true;sprite.visible=true
            sprite.scaleX=v.size/(scale*sprite.width);sprite.scaleY=sprite.scaleX
            sprite.color=D.Color(v.tint or 0xffffffff)
            sprite.position=D.Vec2((v.x+v.size/2)/scale,1080-(v.y+v.size/2)/scale)
            if v.cooldown and v.cooldown>0 then
                makeRect(cooldownInk,v.x/scale,1080-(v.y+v.size)/scale,v.size/scale,v.size/scale*math.min(1,v.cooldown),0x65403730)
            end
        end
        for key,sprite in pairs(inlinePool) do if not active[key] then sprite.visible=false end end
        for i,v in ipairs(state.inkText or {}) do
            local n=textLabels[i]
            if not n then n=D.Label("sarasa-mono-sc-regular",40);inkLayer:addChild(n);textLabels[i]=n end
            n.visible=true;n.text=v.text;n.color=type(v.color)=="number" and D.Color(v.color) or v.color;n.anchor=D.Vec2(0,.5)
            local k=math.min(v.px/40,v.w/math.max(1,n.width))
            n.scaleX=k;n.scaleY=k;n.position=D.Vec2(v.x,v.y)
        end
        for i=#(state.inkText or {})+1,#textLabels do textLabels[i].visible=false end
    end

    local bearing= D.Label("sarasa-mono-sc-regular",30);canvas:addChild(bearing);bearing.position=D.Vec2(950,1008);bearing.color=D.Color(0xfff1eee4);bearing.order=29
    local villageHUD=require("VillageHUD").new(canvas,g)
    local lastKey = ""
    local lastPage = ""
    local talkAge = 1.0
    local talkIsHero = false
    local portraitSp = nil
    local vPillarNode = nil

    local function drawVerticalPillar(parent, dn, text, isHero, colX, baseY)
        local chars = splitChars(text)
        local totalH = #chars * 60 + (isHero and 36 or 0)
        makeRect(dn, colX - 10, baseY - 2, 4, totalH, COL.honey)
        for i, ch in ipairs(chars) do
            local by = baseY + (#chars - i) * 60 + (isHero and 36 or 0)
            local topC = isHero and COL.cinnabar or COL.honey
            local frtC = isHero and COL.cinDark or COL.sandal
            local txtC = isHero and COL.moon or COL.ink
            draw3DCube(dn, colX, by, 54, 54, 7, topC, frtC)
            addLabel(parent, ch, 32, colX + 27, by + 27, txtC, 0.5, 0.5)
        end
        if isHero then
            draw3DCube(dn, colX + 12, baseY, 30, 30, 4, COL.cinnabar, COL.cinDark)
            addLabel(parent, "守", 16, colX + 27, baseY + 15, COL.moon, 0.5, 0.5)
        end
    end

    local function rebuild(s, area, target, uiState, w, h)
        staticNode:removeAllChildren()
        portraitSp = nil
        vPillarNode = nil

        local sc = math.min(w / 1920, h / 1080)
        canvas.scaleX = sc
        canvas.scaleY = sc
        canvas.position = D.Vec2(-1920 * sc * 0.5, -1080 * sc * 0.5)

        local dn = D.DrawNode()
        staticNode:addChild(dn)
        local ov = uiState and uiState.overlay or nil

        -- 全屏功能叠层背景（暂停 / 设置 / 行囊 / 典籍 / 舆图 — 1:1 复刻 HTML 阶梯切角大面板与细界线）
        if uiState.modal then
            makeRect(dn,0,0,1920,1080,0xad211b16)
            local wide=uiState.modal=="resolution"
            local mw,mh=wide and 644 or 590,wide and 286 or 270
            drawSteppedBox(dn,(1920-mw)/2,(1080-mh)/2,mw,mh,0xff302a24,COL.honey)
            return
        end
        if ov == "pause" then
            makeRect(dn, 0, 0, 1920, 1080, 0xBC18130E)
            local pNode = D.Node()
            staticNode:addChild(pNode)
            local pdn = D.DrawNode()
            pNode:addChild(pdn)
            pNode.scaleX=1.18;pNode.scaleY=1.18;drawVerticalPillar(pNode, pdn, "暂停", true, 180, 376)
            -- 右侧章节状态阶梯切角卡片（完全对齐 HTML）
            drawSteppedBox(dn, 992, 263, 700, 548, 0xD82E2924, 0x60DFBC8B)
            return
        elseif ov == "settings" or ov == "inventory" or ov == "codex" then
            makeRect(dn, 0, 0, 1920, 1080, (ov=="codex" and 0xfff3efe4 or 0xD41B1510))
            -- 顶部与底部细木界线（无厚重外框，与 HTML 1:1 一致）
            makeRect(dn, 56, 956, 1808, 2, 0x68C89B63)
            makeRect(dn, 56, 114, 1808, 1, 0x48C89B63)
            local title = ov == "settings" and "设置" or (ov == "inventory" and "行囊" or "典籍录")
            local sub = ov == "settings" and "五分类系统配置 · 支持多分辨率安全倒计时确认"
                or (ov == "inventory" and "明代水乡行囊 · 残时玉时空核心与物资管理" or "历史图册阅读版式 · 严格区分永昌堡与宁村汤和信俗脉络")
            local chars = splitChars(title)
            for i, ch in ipairs(chars) do
                local bx = 56 + (i - 1) * 48
                draw3DCube(dn, bx, 982, 44, 44, 6, COL.honey, COL.sandal)
                addLabel(staticNode, ch, 34, bx + 22, 1004, COL.cinnabar, 0.5, 0.5)
            end
            addLabel(staticNode, sub, 20, 56 + #chars * 48 + 20, 1004, ov=="codex" and COL.ink or 0xD8F1EEE4, 0, 0.5)

            -- 各页专属 8px 阶梯切角内容底板（ImGui 窗口透明浮于其上）
            if ov == "settings" then
                drawSteppedBox(dn, 366, 480, 1400, 448, 0xD42E2924, 0x55DFBC8B)
            elseif ov == "inventory" then
                local basket=art.add(staticNode,"basket",54);basket.position=D.Vec2(1215,955)
                drawSteppedBox(dn, 56, 445, 1230, 421, 0xD42E2924, 0x55DFBC8B)
                drawSteppedBox(dn, 1314, 445, 550, 421, 0xD42E2924, 0x556FA597)
            else
                drawSteppedBox(dn, 56, 146, 1808, 720, 0xffeae3d3, 0x55DFBC8B)
                if not uiState.screen or uiState.screen.codexTab=="兵书" then
                    local icons={"icon_unit_archer.png","icon_unit_spear.png","icon_unit_shield.png","icon_unit_reserve.png","icon_jade.png"}
                    local rows=uiState.bingshuRows or {}
                    for i,file in ipairs(icons) do
                        local cy=rows[i] or (834-(i-1)*114)
                        draw3DCube(dn, 70, cy-24, 50, 50, 4, 0xfff6f0e2, COL.sandal)
                        if D.Content:exist(file) then
                            local sp=D.Sprite(file)
                            if sp then
                                local sc=38/math.max(1,sp.width,sp.height)
                                sp.scaleX=sc;sp.scaleY=sc;sp.position=D.Vec2(95,cy+1)
                                staticNode:addChild(sp)
                            end
                        end
                    end
                elseif uiState.screen and uiState.screen.codexTab=="图鉴" then
                    local ids={"watergate","watertown","jade","formation","beacon","homestead"}
                    local img=assert(D.Sprite("codex_"..ids[uiState.screen.codexIdx]..".png"))
                    staticNode:addChild(img);img.scaleX=2.25;img.scaleY=2.25;img.position=D.Vec2(960,400)
                elseif uiState.screen and uiState.screen.codexTab=="角色详情" then
                    for i,name in ipairs({s.name,"王沛","王叔杲","王德"}) do
                        local x=302+432*(i-1)
                        require("Portraits").add(staticNode,name,i==1,x,235,i==(uiState.screen.person or 1) and 445 or 365)
                        addLabel(staticNode,name,36,x,186,COL.ink,.5,.5)
                    end
                end
            end
            return
        elseif ov == "map" then
            -- 2D 手绘明代水乡舆图（占满左侧 1350x870 区域，与右侧 450x870 详情栏严格对齐）
            makeRect(dn, 0, 0, 1920, 1080, 0xF5EFE6D4)
            makeRect(dn, 56, 86, 1344, 860, 0xFFE5DCC6)
            makeRect(dn, 56, 958, 1808, 3, 0xFFCFC7B6)
            -- 顶部活字标题
            local chars = splitChars("永昌舆图")
            for i, ch in ipairs(chars) do
                local bx = 56 + (i - 1) * 48
                draw3DCube(dn, bx, 984, 44, 44, 6, COL.honey, COL.sandal)
                addLabel(staticNode, ch, 26, bx + 22, 1006, COL.cinnabar, 0.5, 0.5)
            end
            addLabel(staticNode, require("CampaignBook").years[s.day].." · 水乡舆图（M / Esc 返回探索）", 22, 266, 1006, COL.ink, 0, 0.5)
            drawSteppedBox(dn,1418,86,452,860,0xff3d342c,COL.honey)
            require("Atlas").draw(g,staticNode,dn,uiState,addLabel,makeRect)
            -- 右上指北标
            draw3DCube(dn, 1266, 868, 44, 44, 4, COL.paper, COL.sandal)
            addLabel(staticNode, "北", 20, 1288, 890, COL.cinnabar, 0.5, 0.5)
            return
        end

        if ov=="order" then
            local t=g.chapterHost.tactics
            if not t.folded then require("BattleBoard")(t,staticNode,dn,"deploy",drawSteppedBox,addLabel,makeRect) end
            local top=D.DrawNode();staticNode:addChild(top);top.order=18
            drawSteppedBox(top,590,413,740,274,0xff302a24,COL.honey);makeRect(top,608,432,4,230,COL.cinnabar);return end
        if ov=="estate" and g.chapterHost.homeMenu=="formation" then for _,r in ipairs({{105,88,395,885},{507,88,787,885},{1300,88,516,885}}) do drawSteppedBox(dn,r[1],r[2],r[3],r[4],0xf62e2924,COL.honey) end;return end
        if ov=="estate" and g.chapterHost.homeMenu=="decor" then drawSteppedBox(dn,165,15,1590,176,0xf22e2924,COL.honey);return end
        if ov=="estate" and g.chapterHost.homeMenu=="paper" then
            makeRect(dn,0,0,1920,1080,0x53363127);drawSteppedBox(dn,536,150,848,783,0xffede4ce,COL.sandal)
            makeRect(dn,584,201,2,660,0xffbe9c70);makeRect(dn,1322,201,2,660,0xffbe9c70)
            local letter=require("VillageStories").letters[g.chapterHost.estateScene.pick]
            addLabel(staticNode,letter[1],48,950,840,0xff754239,.5,.5)
            local col=0;for phrase in letter[2]:gmatch("[^|]+") do
              for i,ch in ipairs(splitChars(phrase)) do addLabel(staticNode,ch,49,1097-col*98,775-i*76,0xff49392d,.5,.5) end
              col=col+1
            end
            makeRect(dn,664,339,64,65,0xffa33e32);addLabel(staticNode,"永昌",21,697,373,COL.paper,.5,.5);return end
        if ov=="estate" then local h=({plot=382,shop=924,restaurant=640,decor=610,raid=350,memory=620,drill=476})[g.chapterHost.homeMenu] or 480;drawSteppedBox(dn,1223,1080-80-h-8,690,h+22,0xf12e2924,COL.honey);makeRect(dn,1231,1080-80-h+12,4,h-22,COL.cinnabar);return end
        if ov=="hidden" then return end
        if ov=="naming" then
            makeRect(dn,0,0,1920,1080,0x70403528)
            drawSteppedBox(dn,390,265,1140,555,0xee2e2924,0xffc89b63)
            makeRect(dn,412,298,7,480,COL.cinnabar)
            addLabel(staticNode,"嘉靖三十五年　·　内弯码头",24,960,757,COL.honey,.5,.5)
            addLabel(staticNode,"老船家",53,960,681,COL.moon,.5,.5)
            addLabel(staticNode,"孩子，醒了？我该怎么称呼你？",32,960,615,COL.moon,.5,.5)
            return
        end
        if ov=="chronicle" then
            drawSteppedBox(dn,452,250,1016,545,0xee2e2924,COL.honey)
            makeRect(dn,474,340,5,422,COL.cinnabar)
            addLabel(staticNode,uiState.credits and "致　谢" or "全剧终　·　守望纪事",52,960,712,COL.moon,.5,.5)
            addLabel(staticNode,uiState.credits and "献给守护乡土、保存记忆的人们" or ("%s　　累计击退 %d　　救援 %d"):format(s.name,s.kills,s.rescued),32,960,615,COL.honey,.5,.5)
            addLabel(staticNode,uiState.credits and "《守望·永昌》制作组　　浮风 · 泠朔与协作成员" or ("堡墙合拢　·　木石入库 %d 批　·　文化图鉴 %d / 1"):format(s.materials,s.optional.folk and 1 or 0),26,960,548,COL.moon,.5,.5)
            addLabel(staticNode,s.optional.directEntry and "章节选读 · 数值汇总本次旅程" or "自水乡启程　　于今日重逢",22,960,495,COL.honey,.5,.5)
            return
        elseif ov=="cover" then
            if uiState.titleConfirm then
                drawSteppedBox(dn,192,287,542,396,0xe42e2924,0x666b5747)
            end
            local names=splitChars("守望永昌")
            for i,ch in ipairs(names) do
                local y=792-i*95
                draw3DCube(dn,78,y,78,78,7,COL.sandal,COL.ink)
                addLabel(staticNode,ch,55,117,y+39,COL.moon,.5,.5)
            end
            makeRect(dn,177,405,3,390,COL.honey)
            addLabel(staticNode,"嘉靖三十五年",27,207,760,COL.moon)
            addLabel(staticNode,"自水乡至永昌堡",33,207,707,COL.moon)
            return
        elseif ov=="deploy" or ov=="live" or ov=="intermission" or ov=="settle" then
            require("BattleBoard")(g.chapterHost.tactics,staticNode,dn,ov,drawSteppedBox,addLabel,makeRect)
            return
        end
        if s.page == "探索" and not uiState.roadText then
            makeRect(dn, 0, 960, 1920, 120, 0x38201812)
            makeRect(dn, 0, 1020, 1920, 60, 0x38201812)

            -- 1. 左上：体素日晷弧刻度 + 时辰与日期
            local cx, cy, R = 86, 990, 30
            for i = 0, 6 do
                local a = math.pi - (i / 6) * math.pi
                local col = (i <= 2) and COL.honey or 0x55F1EEE4
                draw3DCube(dn, cx + math.cos(a) * R - 3, cy + math.sin(a) * R - 3, 7, 7, 3, col, COL.sandal)
            end
            makeRect(dn, cx - 32, cy - 10, 64, 3, 0x80F1EEE4)

            local timeLabel=s.step==1 and "清晨" or s.step==12 and "入夜" or s.step==13 and "战前" or s.step==14 and "战后" or "日间"
            addLabel(staticNode, timeLabel, 40, 136, 1014, COL.moon, 0, 0.5)
            draw3DCube(dn, 232, 1002, 74, 26, 4, COL.cinnabar, COL.cinDark)
            addLabel(staticNode, ({"一日","二日","三日","一日","二日","一日","二日","一日","二日","尾声"})[s.day], 18, 269, 1015, COL.moon, 0.5, 0.5)
            addLabel(staticNode, (require("CampaignBook").years[s.day].." · "..area.label), 19, 136, 976, 0xE6F1EEE4, 0, 0.5)

            -- 2. 右上：行动力 3 枚蜜木活字块 + 粮草
            local rx = 1460
            for i = 1, 3 do
                local on = i <= s.ap
                draw3DCube(dn, rx + (i - 1) * 26, 1004, 18, 18, 4, on and COL.honey or 0x44F1EEE4, on and COL.sandal or 0x30201810)
            end
            addLabel(staticNode, ("%d/3"):format(s.ap), 24, rx + 88, 1013, COL.moon, 0, 0.5)
            draw3DCube(dn, rx + 165, 1004, 18, 18, 4, COL.willow, 0xFF556338)
            addLabel(staticNode, ("粮草 %d"):format(s.grain), 24, rx + 194, 1013, COL.moon, 0, 0.5)
            addLabel(staticNode,"士气 · 集结时查看",16,rx+194,975,0xe6f1eee4,0,.5)
            if s.carrying then
                draw3DCube(dn, rx + 305, 1004, 14, 18, 4, COL.cinnabar, COL.cinDark)
                addLabel(staticNode, "负粮中", 20, rx + 328, 1013, 0xFFF3D9B0, 0, 0.5)
            end

            -- 3. 左中：极简主线追踪
            if target and g.chapterHost.mix.showQuest and not s.optional.atHome then
                local goal = g:target(target[2]);if s.optional.atHome then local h=g.chapterHost.estateScene;goal={name="乡野别墅",point={h.x,h.z+4.8}} end
                local dx, dz = goal.point[1] - g.map.x, goal.point[2] - g.map.y
                local dist = math.sqrt(dx * dx + dz * dz)
                draw3DCube(dn, 52, 856, 14, 14, 4, COL.cinnabar, COL.cinDark)
                addLabel(staticNode, s.optional.atHome and "自由家园 · 庭前生计" or target[3], 28, 78, 864, COL.moon, 0, 0.5)
                addLabel(staticNode, ("目标：%s · 约 %.1f H"):format(goal.name, dist), 20, 78, 826, 0xFFF3D9B0, 0, 0.5)
            end

            if uiState.nav then
                local p=require("Atlas").point(g,uiState.nav)
                if p then
                    local dx,dz=p[1]-g.map.x,p[2]-g.map.y
                    local bearingDir=({"东","东南","南","西南","西","西北","北","东北"})[1+(math.floor(math.atan(dz,dx)/(math.pi/4)+.5)%8)]
                    local distance=math.sqrt(dx*dx+dz*dz)
                    local navLabel=uiState.navName or uiState.nav
                    draw3DCube(dn, 52, 785, 14, 14, 4, COL.honey, COL.sandal)
                    addLabel(staticNode,("舆图标记 · %s   %s %.1f H"):format(navLabel,bearingDir,distance),20,78,793,COL.honeyHi,0,.5)
                    if distance<2.0 then uiState.nav=nil;uiState.navName=nil end
                end
            end
            -- 4. 左下：主角活字铭牌（一字一块自适应）+ 残时玉能量
            local chars = splitChars(s.name ~= "" and s.name or "顾溯川")
            local nx = 52
            if #chars>8 then chars={table.unpack(chars,1,7)};chars[8]="…" end
            for i, ch in ipairs(chars) do
                local bx = nx + (i - 1) * 48
                draw3DCube(dn, bx, 64, 44, 44, 6, COL.honey, COL.sandal)
                makeRect(dn, bx + 32, 68, 8, 8, COL.cinnabar)
                addLabel(staticNode, ch, 26, bx + 22, 86, COL.cinnabar, 0.5, 0.5)
            end
            local jx = nx + #chars * 48 + 16
            addLabel(staticNode, "残时玉 · 随身", 16, jx, 100, 0xE0F1EEE4, 0, 0.5)
            for i = 1, 1 do
                local on = true
                draw3DCube(dn, jx + (i - 1) * 20, 68, 14, 20, 4, on and COL.jade or 0x406FA597, on and COL.jadeDark or 0x3020302C)
            end

            require("VillageHUD").mapBase(dn,makeRect,staticNode)
        elseif (s.page == "交谈" or uiState and uiState.roadText) then
            -- 升级 1 精修对话：彻底无矩形框 · 单人焦点立绘 · 竖排活字柱（动画入场） · 通透正文
            local speaker, body = parseSpeaker(s.last, s.name)
            if uiState.roadText then speaker,body=uiState.roadName,uiState.roadText elseif target and speaker~=s.name then speaker=g:target(target[2]).name end
            local spoken=require("VillageHUD").lines[g.chapterHost.h.dir.active and g.chapterHost.h.dir.i]
            if spoken then speaker=spoken[1]=="hero" and s.name or spoken[1];body=spoken[2] end
            if g.chapterHost.h.dir.waiting then speaker=s.name;body="多谢。还要请教，去街市该走哪条路？" end
            talkIsHero = (speaker == s.name or speaker == "顾溯川")

            makeRect(dn, 0, 0, 1920, 340, 0x581A140E)
            makeRect(dn, 0, 0, 1920, 230, 0x621A140E)
            makeRect(dn, 0, 0, 1920, 130, 0x501A140E)

            local listenerName=talkIsHero and (target and g:target(target[2]).name or uiState.roadName) or s.name
            if listenerName and listenerName~=speaker then
                local listener=require("Portraits").add(staticNode,listenerName,not talkIsHero,95,-10,430)
                listener.opacity=.49;listener.color3=D.Color3(0xb7aca2)
            end
            portraitSp=require("Portraits").add(staticNode,speaker,talkIsHero,190,-14,640)

            vPillarNode = D.Node()
            staticNode:addChild(vPillarNode)
            local pdn = D.DrawNode()
            vPillarNode:addChild(pdn)
            drawVerticalPillar(vPillarNode, pdn, speaker, talkIsHero or speaker=="王沛" or speaker=="王叔杲", 392, 92)

            addLabel(staticNode, (require("CampaignBook").years[s.day].." · "..area.label), 18, 480, 266, 0xD0DFBC8B, 0, 0.5)
            addLabel(staticNode, body, 34, 480, 212, COL.moon, 0, 1, 780)
        end
    end

    -- 逐帧 60 FPS 体素动效更新（汇聚/解构、共生飘散、呼吸继续块、悬停轮转、朱砂压印、玉青折痕）
    local function updateAnim(t, s, uiState)
        animNode:clear()
        local reduce = uiState and uiState.reduceAnim
        local ov = uiState and uiState.overlay or nil

        local host=g.chapterHost
        if (host.echoTime or 0)>0 and not ov then
            local a=math.floor(32*math.sin(math.pi*host.echoTime/1.45));makeRect(animNode,0,0,1920,1080,(a<<24)|0x6fa597)
        end
        local cook=host.estateScene and host.estateScene.cooking
        if ov=="estate" and host.homeMenu=="restaurant" and cook and cook.stage=="fire" then
            local x,y,w=1262,873,550;makeRect(animNode,x,y,w,17,0xff615243)
            makeRect(animNode,x+w*.38,y,w*.24,17,0xffd5ad61)
            makeRect(animNode,x+w*(1+math.sin(cook.elapsed*2.35))*.5-3,y-8,6,33,0xfff5edd6)
        end
        if ov=="live" and host.tactics.b then
            local b=host.tactics.b
            if b.boss and b.boss.duel and b.boss.duelAt then
                local u=(b.clock-b.boss.duelAt)/1.2
                if u>=0 and u<1 then
                    local h=math.floor(34*math.min(1,u*7,(1-u)*7))
                    makeRect(animNode,0,0,1920,h,0xf423211f);makeRect(animNode,0,1080-h,1920,h,0xf423211f)
                end
            end
            drawSteppedBox(animNode,54,857,640,80,0xec342d26,COL.sandal)
            local spirit=b.spirit or 0
            makeRect(animNode,70,865,300,7,0xff705e49)
            makeRect(animNode,70,865,3*spirit,7,spirit>=100 and 0xffb5402f or 0xff6fa597)
            if spirit>=100 then
                local alpha=math.floor(148+78*math.sin(D.App.totalTime*3))
                makeRect(animNode,70,870,300,2,(alpha<<24)|0xeabc72)
            end
            if b.boss and b.boss.hp>0 then
                drawSteppedBox(animNode,638,912,780,88,0xf42e2924,COL.honey)
                makeRect(animNode,710,927,590,10,0xff59463b);makeRect(animNode,710,927,590*b.boss.hp/b.boss.maxhp,10,0xffb5402f)
                makeRect(animNode,710,920,590*b.boss.posture/20,4,0xffc89b63)
            end
        end
        if g.chapterHost and g.chapterHost.tactics then
            local tc=g.chapterHost.tactics
            if tc.b and tc.intelUntil and D.App.totalTime<tc.intelUntil and not tc.orderPrompt and not tc.report then
                drawSteppedBox(animNode,576,772,768,138,0xf02e2924,COL.honey)
                makeRect(animNode,588,788,4,106,COL.cinnabar)
            end
        end
        if ov and uiState.screen and (uiState.screen.toastT or 0)>0 and (uiState.screen.toast or "")~="" then
            drawSteppedBox(animNode,560,968,800,62,0xf22e2924,COL.honey)
            makeRect(animNode,572,980,4,38,COL.cinnabar)
        end
        if ov=="deploy" or ov=="intermission" then
            local tactics=g.chapterHost.tactics
            local f=tactics.foldAmount or 0
            if tactics.mapSheet then tactics.mapSheet.x=-1490*(f*f*(3-2*f));tactics.mapSheet.visible=f<1 end
            if f>.001 then return end
            local b=tactics.b;local u=b.units[b.selected]
            local points={}
            for z=1,3 do local p=tactics.field.pads[z];local a=require("CombatPeople").bearing[z];points[#points+1]={p[1]+a[1]*8,p[2]+a[2]*8,a[1],a[2]} end
            if (b.fortHeight or 0)>0 then for _,x in ipairs({136.12,140.73,145.33}) do points[#points+1]={x,19+(x-136)*.23,.24,-.97} end end
            local col=D.Color(((math.floor(184+65*math.sin(t*3)))<<24)|0xb5402f)
            for _,p in ipairs(points) do
             local x,y=87+p[1]*7.42,858-p[2]*5.45;local vx,vy=-p[3],p[4]
             local offset=(t*8)%7;x=x+vx*offset;y=y+vy*offset
             local head=D.Vec2(x,y)
             for _,side in ipairs({-1,1}) do animNode:drawSegment(head,D.Vec2(x-vx*13+side*vy*7,y-vy*13-side*vx*7),2,col) end
            end
            local path=tactics.unitChosen and (u.eta>0 and u.path or tactics.orderPrompt and not tactics.orderPrompt.jade and require("march")[u.zone][tactics.orderPrompt.zone])
            if path and path.length>.01 then
                for j=0,3 do
                    local along=((t*.24+j*.25)%1)*path.length
                    for k=2,#path.points do
                        local a,bp=path.points[k-1],path.points[k];local dx,dz=bp[1]-a[1],bp[2]-a[2];local len=math.sqrt(dx*dx+dz*dz)
                        if len>.001 and along<=len then
                            local x,z=a[1]+along*dx/len,a[2]+along*dz/len
                            makeRect(animNode,84+x*7.42,855-z*5.45,8,8,0xfff2c47e);break
                        end
                        along=along-len
                    end
                end
            end
            local pad=tactics.field.pads[u.zone]
            if pad and u.eta==0 then local radius=10+2*math.sin(t*4);local x,y=87+pad[1]*7.42,858-pad[2]*5.45
                animNode:drawSegment(D.Vec2(x-radius,y-10),D.Vec2(x+radius,y-10),2,D.Color(0xffb5402f)) end
            return
        elseif ov == "map" then return
        elseif ov then
            return
        end

        if s.page == "探索" and not uiState.roadText then
            -- 1. 日晷太阳块轻盈微动
            local sa = math.pi - (0.25 + (reduce and 0 or math.sin(t * 1.4) * 0.015)) * math.pi
            draw3DCube(animNode, 86 + math.cos(sa) * 30 - 5, 990 + math.sin(sa) * 30 - 5, 11, 11, 4, COL.cinnabar, COL.cinDark)
            require("VillageHUD").markers(g,animNode,makeRect)
        elseif (s.page == "交谈" or uiState and uiState.roadText) then
            -- 聚合进度 p: 0 -> 1（0.45 秒平滑汇聚；减少动画开启时直接为 1）
            local p = reduce and 1 or math.min(1, talkAge / 0.45)
            local rewind = uiState and (uiState.rewindTimer or 0) > 0

            if vPillarNode then
                local fly = 1 - p
                vPillarNode.position = D.Vec2(-fly * 36, fly * 26)
                vPillarNode.opacity = math.max(0.1, p)
            end
            if portraitSp then
                local fly = 1 - p
                portraitSp.position = D.Vec2(190 - fly * 42, -14+2*math.sin(D.App.totalTime*1.8));portraitSp.opacity=.95+.05*p
            end

            -- 1. 开放式断碎木界栏（16 段逐格从空中汇聚成型！）
            local rx, ry, rw = 480, 88, 720
            local segs = 16
            local segW = rw / segs
            for i = 0, segs - 1 do
                local ratio = i / segs
                local lp = math.max(0, math.min(1, (p * 1.45 - ratio * 0.55) * 2.4))
                if lp > 0.02 then
                    local fly = 1 - lp
                    local sx = rx + i * segW + fly * (42 + (i % 4) * 14)
                    local sy = ry + fly * (26 + (i % 3) * 16)
                    local tc = rewind and COL.jade or ((i < 2 and talkIsHero) and COL.cinnabar or COL.honey)
                    local fc = rewind and COL.jadeDark or ((i < 2 and talkIsHero) and COL.cinDark or COL.sandal)
                    draw3DCube(animNode, sx, sy, segW + 0.6, 6, 5, tc, fc)
                end
            end

            -- 2. 右端 11 颗断碎漂浮小体素（持续呼吸律动）
            for i = 0, 10 do
                local lp = math.max(0, math.min(1, (p - 0.15) * 1.4))
                if lp > 0.05 then
                    local fly = 1 - lp
                    local wave = reduce and 0 or math.sin(t * 2.2 + i * 1.1) * 4.5
                    local dx = rx + rw + 12 + i * 13 + fly * (65 + i * 8)
                    local dy = ry + ((i % 3) - 1) * 7 + wave + fly * 24
                    local sz = math.max(4, 9 - math.floor(i / 2))
                    local tc = rewind and COL.jade or ((i == 1 and talkIsHero) and COL.cinnabar or COL.honeyHi)
                    local fc = rewind and COL.jadeDark or ((i == 1 and talkIsHero) and COL.cinDark or COL.sandal)
                    draw3DCube(animNode, dx, dy, sz, sz, 3, tc, fc)
                end
            end

            -- 3. 末端上下呼吸的朱砂继续指示块
            if p > 0.5 then
                local bob = reduce and 0 or math.sin(t * 3.6) * 5
                draw3DCube(animNode, rx + rw - 16, ry + 20 + bob, 12, 12, 4, rewind and COL.jade or COL.cinnabar, rewind and COL.jadeDark or COL.cinDark)
            end

            -- 4. 立绘边缘向活字柱飘散的 8 颗共生微体素
            if not reduce and p > 0.4 then
                local heroCols = { 0xFF33416B, COL.cinnabar, COL.jade, COL.moon }
                for i = 0, 7 do
                    local life = (t * 0.25 + i * 0.14) % 1
                    local px = 285 + life * 92 + math.sin(t * 1.8 + i * 2) * 6
                    local py = 110 + (i % 4) * 52 + life * 40
                    local sCube = 5 + (i % 2) * 2
                    local tc = rewind and COL.jade or (talkIsHero and heroCols[(i % #heroCols) + 1] or COL.honey)
                    local fc = rewind and COL.jadeDark or COL.sandal
                    draw3DCube(animNode, px, py, sCube, sCube, 2, tc, fc)
                end
            end

            -- 5. 右侧选项悬停体素轮转 + 点击朱砂压印闪框（与 panel.lua 按钮 [1508, 220..278, 320x58] 严丝合缝对齐）
            local ox,oy,ow,oh=table.unpack(uiState.optRect or {1508,220,320,58})
            if uiState and uiState.optHovered and not reduce then
                local perim = 2 * (ow + oh)
                for i = 0, 9 do
                    local pos = ((t * 150 + (i / 10) * perim) % perim)
                    local bx, by
                    if pos < ow then bx, by = ox + pos, oy + oh + 5
                    elseif pos < ow + oh then bx, by = ox + ow + 5, oy + oh - (pos - ow)
                    elseif pos < 2 * ow + oh then bx, by = ox + ow - (pos - ow - oh), oy - 9
                    else bx, by = ox - 9, oy + (pos - 2 * ow - oh) end
                    draw3DCube(animNode, bx, by, 6, 6, 3, (i % 3 == 0) and COL.cinnabar or COL.honeyHi, (i % 3 == 0) and COL.cinDark or COL.sandal)
                end
            end
            if uiState and (uiState.stampTimer or 0) > 0 then
                local k = uiState.stampTimer / 0.28
                local pad = (1 - k) * 18
                makeRect(animNode, ox - pad, oy + oh + pad, ow + pad * 2, 3, COL.cinnabar)
                makeRect(animNode, ox - pad, oy - pad, ow + pad * 2, 3, COL.cinnabar)
            end
        end

        -- 6. 残时玉时空回溯：斜向锯齿玉青体素折痕（按 R 或点击回溯按钮触发）
        if uiState and (uiState.rewindTimer or 0) > 0 then
            for i = 0, 32 do
                local ratio = i / 32
                local cx = 1920 * (0.72 - ratio * 0.44) + math.sin(i * 0.9 + t * 4) * 14
                local cy = ratio * 1080
                makeRect(animNode, cx - 24, cy, 48, 36, 0x386FA597)
                draw3DCube(animNode, math.floor(cx / 8) * 8, cy, 12, 12, 4, COL.jade, COL.jadeDark)
            end
        end
    end

    return {
        update = function(dt, uiState)
            local s = g.story
            local area={label=require("R6Presentation").place(g)}
            local target = Story.nodes[s.step]
            local vs = D.View.size
            if s.page ~= lastPage then
                lastPage = s.page
                if (s.page == "交谈" or uiState and uiState.roadText) then talkAge = 0 end
            elseif (s.page == "交谈" or uiState and uiState.roadText) then
                talkAge = math.min(2.0, talkAge + (dt or 0.016))
            end
            local ov = uiState and uiState.overlay or ""
            local key = table.concat({
                g.chapterHost.tactics and g.chapterHost.tactics.b and (ov=="deploy" or ov=="intermission") and math.floor((g.chapterHost.tactics.b.units[g.chapterHost.tactics.b.selected].eta or 0)*4) or "",
                g.chapterHost.tactics.folded and 1 or 0,g.chapterHost.tactics.tutorial or 0,s.page, ov, tostring(uiState.modal), tostring(uiState.credits), uiState.titleConfirm or "", uiState.screen and uiState.screen.codexIdx or 1, uiState.screen and uiState.screen.person or 1, uiState.screen and uiState.screen.codexTab or "", g.chapterHost.tactics and g.chapterHost.tactics.b and table.concat({g.chapterHost.tactics.zone,g.chapterHost.tactics.b.selected,g.chapterHost.tactics.b.orders,g.chapterHost.tactics.b.wave,math.floor(g.chapterHost.tactics.b.hero.hp),g.chapterHost.tactics.b.kills,g.chapterHost.tactics.b:threat(),g.chapterHost.tactics.b.heroMode and 1 or 0},"/") or "", uiState and uiState.mapDest or "",
                g.chapterHost.homeMenu or "",tostring(s.step), tostring(s.day), tostring(s.ap), tostring(s.grain),
                uiState.nav or "", tostring(s.carrying), s.name, s.last, area and area.label or "", #(uiState.bingshuRows or {}), #(uiState.mapBtnIcons or {}),
                g.chapterHost.h.dir.active and g.chapterHost.h.dir.i or "",tostring(g.chapterHost.h.dir.waiting),uiState.roadText or "", tostring(g.chapterHost.mix.showQuest), math.floor(g.map.x), math.floor(g.map.y), math.floor(vs.width), math.floor(vs.height)
            }, "|")
            if key ~= lastKey then
                lastKey = key
                rebuild(s, area, target, uiState, vs.width, vs.height)
            end
            staticNode.opacity=uiState.talkOpacity or 1
            inkLayer.opacity=uiState.talkOpacity or 1
            local navPt=uiState.nav and require("Atlas").point(g,uiState.nav) or nil
            bearing.visible=s.page=="探索" and not uiState.overlay and not uiState.roadText and (navPt~=nil or (target~=nil and not s.optional.atHome))
            if bearing.visible then
                local p=navPt or g:target(target[2]).point
                local bName=navPt and (uiState.navName or uiState.nav) or g:target(target[2]).name
                local a=math.atan(p[1]-g.map.x,p[2]-g.map.y)-g.chapterHost.h.r.yaw-math.pi
                local compass={"前方","左前","左侧","左后","后方","右后","右侧","右前"}
                bearing.text=compass[math.floor((a%(2*math.pi))/(math.pi/4)+.5)%8+1].."  ·  "..bName
            end
            inkButtons(uiState,math.min(vs.width/1920,vs.height/1080))
            updateAnim(D.App.runningTime, s, uiState)
            local host=g.chapterHost;local tac=host.tactics
            local stateKey=table.concat({s.page,uiState.overlay or "",uiState.titleConfirm or "",host.homeMenu or "",tac.orderPrompt and "order" or "",tac.b and tac.b.phase or "",tac.folded and "fold" or "",tostring(uiState.modal or ""),uiState.credits and "credits" or ""},"/")
            if stateKey~=pageKey then
                if pageKey and not uiState.reduceAnim then transitionAge=0;require("ChapterAudioRouter").dispatch(host,"UI_PAGE_OPEN") end
                pageKey=stateKey
            end
            transitionAge=math.min(.24,transitionAge+dt);curtain:clear()
            local progress=transitionAge/.24
            local reveal=.12+.88*(1-(1-progress)^3)
            staticNode.opacity=(uiState.talkOpacity or 1)*reveal
            inkLayer.opacity=(uiState.talkOpacity or 1)*reveal
            if transitionAge<.24 then local f=progress
                for j=0,7 do local phase=math.min(1,math.max(0,(f-j*.035)*1.35))
                    local w=(1-phase)^2*190;makeRect(curtain,0,135*j,w+.1,135,(math.floor(135*(1-f))<<24)|0x382c24)
                    makeRect(curtain,w,135*j,3,135,(math.floor(160*(1-f))<<24)|0xc89b63)
                end
            end
            g.transitionPhase=transitionAge
            villageHUD:update(dt,s.page=="探索" and not uiState.overlay and not uiState.roadText,uiState)
        end,
        replayTalk = function() talkAge = 0 end,
        close = function() root:removeFromParent() end,
    }
end

return M
