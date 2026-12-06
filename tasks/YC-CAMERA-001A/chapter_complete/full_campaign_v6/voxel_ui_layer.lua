local Style=require("VoxelStyle")
-- Dora SSR 1.10.2 原生 60fps 体素 UI 渲染层
-- 支持：探索 HUD + 升级 1 精修对话（逐帧汇聚/解构、立绘共生漂散、继续块呼吸、选项悬停轮转、点击朱砂压印、残时玉折痕）+ 暂停竖排柱 + 1556 手绘舆图
local D = require("Dora")
local Story = require("story")
local Dialogue = require("DialogueActors")
local C = require("registry_data")
local VillageHUD = require("VillageHUD")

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

local function boardFontSize(view, size)
    local base=math.min(view.width/1920,view.height/1080)
    return math.floor(size*(size<=26 and 1.36 or 1.08)*math.max(1,.75/base)+.5)
end

local function addLabel(parent, text, size, x, y, argb, anchorX, anchorY, maxW)
    size=boardFontSize(D.View.size,size)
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

local function topText(parent, text, size, x, y, color, tag, anchorX, maxWidth)
    local label = D.Label("sarasa-mono-sc-regular", size)
    label.text = text
    label.color = D.Color(color)
    label.anchor = D.Vec2(anchorX or 0, .5)
    label.position = D.Vec2(x, y)
    if maxWidth then
        local scale = math.min(1, maxWidth / math.max(1, label.width))
        label.scaleX, label.scaleY = scale, scale
    end
    if tag then parent:addChild(label,1,tag) else parent:addChild(label,1) end
    return label
end

local daySeals = {"一日","二日","三日","一日","二日","一日","二日","一日","二日","尾声"}

local function outlined(label)
    label.outlineColor = D.Color(0xe4271d17)
    label.outlineWidth = .15
    return label
end

local function playerNameplate(parent,art,name,left,bottom)
    local plate=D.Node();plate.position=D.Vec2(left,bottom);parent:addChild(plate,1,"player-nameplate")
    local ink=D.DrawNode();plate:addChild(ink)
    local outline={D.Vec2(0,0),D.Vec2(322,0),D.Vec2(322,28),D.Vec2(315,28),
        D.Vec2(315,53),D.Vec2(306,53),D.Vec2(306,70),D.Vec2(292,70),
        D.Vec2(292,86),D.Vec2(276,86),D.Vec2(276,96),D.Vec2(258,96),
        D.Vec2(258,106),D.Vec2(238,106),D.Vec2(238,112),D.Vec2(0,112)}
    ink:drawPolygon(outline,D.Color(0xee382a20),1,D.Color(0xffa48460))
    local texture=assert(D.Texture2D("ui_assets/portrait_gu.png"))
    local portrait=D.Sprite(texture,D.Rect(80,10,610,619))
    local scale=110/portrait.height
    portrait.scaleX,portrait.scaleY=scale,scale;portrait.position=D.Vec2(55,57)
    plate:addChild(portrait,1,"player-portrait")
    topText(plate,Style.fit(name,32,196),32,112,70,Style.moon,"player-name")
    art.add(plate,"jade",25).position=D.Vec2(124,32)
    topText(plate,"残时玉 · 随身",22,144,32,Style.jade,"player-jade")
    return plate
end

local function topStatus(parent,s,area,art)
    local dn=D.DrawNode();parent:addChild(dn)
    -- 左上体素日晷 + 时辰（与右上角同款深褐阶梯框，左右视觉严格统一）
    Style.plate(dn,36,964,412,86,0xe2392c22,0xb0b89164)
    local cx, cy, R = 82, 996, 26
    local lit = s.step==1 and 1 or s.step==12 and 6 or s.step>=13 and 5 or 3
    for i = 0, 6 do
        local a = math.pi - (i / 6) * math.pi
        local col = (i <= lit) and COL.honey or 0x55F1EEE4
        draw3DCube(dn, cx + math.cos(a) * R - 3, cy + math.sin(a) * R - 3, 7, 7, 3, col, COL.sandal)
    end
    makeRect(dn, cx - 28, cy - 9, 56, 3, 0x80F1EEE4)
    local phase=s.step==1 and "清晨" or s.step==12 and "入夜" or s.step==13 and "战前" or s.step==14 and "战后" or "日间"
    topText(parent,phase,34,126,1021,Style.moon,"phase")
    draw3DCube(dn,208,1008,66,26,4,COL.cinnabar,COL.cinDark)
    topText(parent,daySeals[s.day],19,241,1021,Style.moon,"day",.5)
    local place=require("CampaignBook").years[s.day].." · "..area.label
    topText(parent,Style.fit(place,21,310),21,126,984,Style.gold,"place")
    Style.plate(dn,1532,977,351,72,0xe2392c22,0xb0b89164)
    local rx=1551
    for i=1,3 do
        local color=i<=s.ap and 0xffc89561 or 0xff67533e
        Style.button(dn,rx+(i-1)*20,1012,15,15,"normal")
        makeRect(dn,rx+(i-1)*20+3,1017,9,6,color)
    end
    topText(parent,("%d/3"):format(s.ap),25,1613,1022,Style.moon,"action-points")
    art.add(parent,art.items["粮草"],29).position=D.Vec2(1690,1022)
    topText(parent,("粮草 %d"):format(s.grain),25,1712,1022,Style.moon,"grain")
    topText(parent,s.carrying and "负粮中" or "士气 · 集结时查看",19,1648,992,Style.gold,"morale")
end

local function questTracker(parent,g)
    local q=Style.quest
    local x,top=q.x,1080-q.y
    local panel=D.Node();parent:addChild(panel,18,"quest-tracker");panel.visible=false
    local ink=D.DrawNode();panel:addChild(ink)
    local title=topText(panel,"",29,x+34,top-28,Style.moon,"quest-title")
    local title2=topText(panel,"",29,x+34,top-61,Style.moon,"quest-title-cont")
    local objective=topText(panel,"",22,x+16,top-80,Style.gold,"quest-target")
    local distance=topText(panel,"",23,x+q.w-16,top-80,Style.moon,"quest-distance",1)
    local marker=topText(panel,"",21,x+16,0,Style.gold,"nav-name")
    local direction=topText(panel,"",21,x+q.w-16,0,Style.moon,"nav-distance",1)
    local directions={"东","东南","南","西南","西","西北","北","东北"}
    local lastKey
    local function update(story,target,state)
        if story.page~="探索" or state.overlay or state.modal or state.roadText then
            panel.visible=false;return
        end
        local px,pz=g.map.x,g.map.y
        local point=state.nav and require("Atlas").point(g,state.nav) or nil
        local navText
        if point then
            local dx,dz=point[1]-px,point[2]-pz
            local d=(dx*dx+dz*dz)^.5
            if d<2 then state.nav,state.navName,point=nil,nil,nil
            else navText=directions[1+(math.floor(math.atan(dz,dx)/(math.pi/4)+.5)%8)].." · "..VillageHUD.distanceText(d) end
        end
        local goal=target and g.chapterHost.mix.showQuest and not story.optional.atHome and g:target(target[2])
        local hasMain,hasNav=not not goal,point~=nil
        panel.visible=hasMain or hasNav
        if not panel.visible then return end
        local task=hasMain and target[3] or ""
        local targetText=hasMain and ("目标 · "..goal.name) or ""
        local mark=hasNav and ("舆图标记 · "..(state.navName or state.nav)) or ""
        local key=table.concat({task,targetText,mark,tostring(hasMain),tostring(hasNav)},"/")
        if key~=lastKey then
            lastKey=key;ink:clear()
            local h=hasMain and (q.h+(hasNav and 42 or 0)) or 45
            Style.plate(ink,x,top-h,q.w,h,0xee3c2c22,0xffa78356)
            title.visible=hasMain;objective.visible=hasMain;distance.visible=hasMain
            marker.visible=hasNav;direction.visible=hasNav
            marker.y=top-(hasMain and q.h+18 or 23);direction.y=marker.y
            title2.visible=false
            if hasMain then
                local lines=Style.lines(task,29,q.w-50)
                title.text=lines[1]
                objective.y=top-(#lines>1 and 92 or 72);distance.y=objective.y
                if #lines>1 then
                    title2.text=Style.fit(table.concat(lines,"",2),29,q.w-50)
                    title2.visible=true
                end
                objective.text=Style.fit(targetText,22,q.w-155)
                makeRect(ink,x+15,top-34,11,11,0xffb9654a)
            end
            if hasNav then marker.text=Style.fit(mark,21,156) end
        end
        if goal then
            local dx,dz=goal.point[1]-px,goal.point[2]-pz
            local value=VillageHUD.distanceText((dx*dx+dz*dz)^.5)
            if distance.text~=value then distance.text=value end
        end
        if point and direction.text~=navText then direction.text=navText end
        return point
    end
    return panel,update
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

local function drawVerticalPillar(parent, dn, text, isHero, colX, baseY, maxHeight)
    local chars = splitChars(text)
    local seal = isHero and 36 or 0
    local step = maxHeight and math.min(60,(maxHeight-seal)/math.max(1,#chars)) or 60
    local size = step-6
    local totalH = #chars * step + seal
    makeRect(dn, colX - 10, baseY - 2, 4, totalH, COL.honey)
    for i, ch in ipairs(chars) do
        local by = baseY + (#chars - i) * step + seal
        local topC = isHero and COL.cinnabar or COL.honey
        local frtC = isHero and COL.cinDark or COL.sandal
        local txtC = isHero and COL.moon or COL.ink
        draw3DCube(dn, colX, by, size, size, 7, topC, frtC)
        addLabel(parent, ch, math.floor(step*.54), colX + size/2, by + size/2, txtC, 0.5, 0.5)
    end
    if isHero then
        draw3DCube(dn, colX + 12, baseY, 30, 30, 4, COL.cinnabar, COL.cinDark)
        addLabel(parent, "守", 16, colX + 27, baseY + 15, COL.moon, 0.5, 0.5)
    end
end

function M.drawDialogue(parent,dn,speaker,body,context,listener)
    -- 升级 1 精修对话：彻底无矩形框 · 单人焦点立绘 · 竖排活字柱（动画入场） · 通透正文
    makeRect(dn, 0, 0, 1920, 340, 0x581A140E)
    makeRect(dn, 0, 0, 1920, 230, 0x621A140E)
    makeRect(dn, 0, 0, 1920, 130, 0x501A140E)
    local portrait,pillar
    if listener and (not speaker or listener.name~=speaker.name) then
        local lsp=Dialogue.addPortrait(parent,listener,95,-10,430)
        if lsp then lsp.opacity=.49;lsp.color3=D.Color3(0xb7aca2) end
    end
    if speaker then
        portrait=Dialogue.addPortrait(parent,speaker,190,-14,640)
        pillar=D.Node();parent:addChild(pillar)
        local pdn=D.DrawNode();pillar:addChild(pdn)
        drawVerticalPillar(pillar,pdn,speaker.name,speaker.hero or speaker.name=="王沛" or speaker.name=="王叔杲",392,92)
    end
    if context then
        addLabel(parent,context,18,480,266,0xD0DFBC8B,0,0.5)
    end
    addLabel(parent,body or "",34,480,212,COL.moon,0,1,780)
    return pillar,portrait
end

function M.new(g)
    local root = D.Node()
    g.campaignInk=root
    root.order = 50
    D.Director.ui:addChild(root)

    local canvas = D.Node()
    root:addChild(canvas)

    local curtain=D.DrawNode();canvas:addChild(curtain);curtain.order=190;local pageKey,transitionAge=nil,1
    local staticLayer = D.Node()
    canvas:addChild(staticLayer)
    local exploreStatic = D.Node()
    staticLayer:addChild(exploreStatic)
    local compassInk = D.DrawNode()
    exploreStatic:addChild(compassInk)
    VillageHUD.mapBase(compassInk,makeRect,exploreStatic)
    exploreStatic.visible=false
    local playerPlaque, plaqueName
    local staticNode = D.Node()
    staticLayer:addChild(staticNode)

    local animNode = D.DrawNode()
    animNode.order = 20
    canvas:addChild(animNode)

    -- The native reference font in ImGui can remain very small on HD/FHD;
    -- paint captions in design pixels while the ImGui item owns focus and clicks.
    local inkLayer=D.Node();inkLayer.order=26;canvas:addChild(inkLayer)
    local inkRoot=D.DrawNode();inkLayer:addChild(inkRoot)
    local art=require("ArtIcons")
    local inkSprites,inkLabels,textLabels,inlinePool={},{},{},{}
    local cooldownInk=D.DrawNode();cooldownInk.order=3;inkLayer:addChild(cooldownInk)
    local labelState={}
    local function labelAt(pool,index,text,size,x,y,anchor,color)
        local n=pool[index]
        if not n then
            n=D.Label(Style.font,40);inkLayer:addChild(n,4);pool[index]=n
            labelState[n]={}
        end
        local last=labelState[n]
        if last.text~=text then n.text=text;last.text=text end
        if not n.visible then n.visible=true end
        if last.color~=color then n.color=type(color)=="number" and D.Color(color) or color;last.color=color end
        if last.anchor~=anchor then n.anchor=D.Vec2(anchor,.5);last.anchor=anchor end
        if last.x~=x or last.y~=y then n.position=D.Vec2(x,y);last.x,last.y=x,y end
        if last.size~=size then
            n.scaleX=size/40;n.scaleY=size/40;last.size=size
        end
        return n
    end
    local function keyFrom(text)
        local hotkey=text:match("%[([A-Za-z][A-Za-z0-9 /]*)%]")
        if hotkey then
            return text:gsub("%[[A-Za-z][A-Za-z0-9 /]*%]","",1):match("^%s*(.-)%s*$"),hotkey
        end
        return text:match("^%s*(.-)%s*$")
    end
    local function paintButtons(visible,view)
        inkRoot:clear()
        local vs=view.k
        local used=0
        for i,v in ipairs(visible) do
            local meta=v.meta or {}
            local x,y,w,h=(v.x-view.x)/vs,1080-(v.y-view.y+v.h)/vs,v.w/vs,v.h/vs
            local bias=v.pressed and 2/vs or 0
            local yy=y-bias
            if meta.item then
                Style.pocket(inkRoot,x,y,w,h,v.selected,meta.jade)
            else
                local style=v.selected and "active" or "normal"
                if meta.jade then style="jade" end
                if v.quick then
                    Style.button(inkRoot,x,y,w,h-bias,style,v.hot,v.pressed)
                else
                    Style.button(inkRoot,x,y,w,h,style,v.hot,v.pressed)
                end
            end
            local id=meta.icon or art.forButton(v,g.story.battle)
            local iconSize,iconX,iconY
            if v.quick then iconSize,iconX,iconY=39,x+w/2,yy+64
            elseif meta.item then iconSize,iconX,iconY=75,x+w/2,y+h*.60
            elseif id and meta.compact then iconSize,iconX,iconY=17,x+w/2-8,y+h*.52
            elseif id then iconSize,iconX,iconY=math.min(38,h-11),x+26,y+h*.52 end
            local sp=inkSprites[i]
            if sp and sp.id~=id then sp.node:removeFromParent();inkSprites[i]=nil;sp=nil end
            if id then
                if not sp then sp={id=id,node=art.add(inkLayer,id,iconSize)};inkSprites[i]=sp end
                sp.node.visible=true
                sp.node.scaleX,sp.node.scaleY=iconSize/64,iconSize/64
                sp.node.position=D.Vec2(iconX,iconY)
            end
            local drawn={x=v.x,y=v.y,w=v.w,h=v.h,glyphW=0,glyphH=0,lines={}}
            v.drawn=drawn
            local function text(value,size,xx,cy,anchor,maxWidth,color)
                if not value or value=="" or maxWidth<10 then return end
                value=Style.fit(value,size,maxWidth)
                used=used+1
                local n=labelAt(inkLabels,used,value,size,xx,cy,anchor,color or Style.moon)
                local tw,th=n.width*size/40,n.height*size/40
                drawn.glyphW=math.max(drawn.glyphW,tw*vs)
                drawn.glyphH=math.max(drawn.glyphH,th*vs)
                local left=xx-anchor*tw
                drawn.lines[#drawn.lines+1]={text=value,x=view.x+left*vs,y=view.y+(1080-cy-th/2)*vs,w=tw*vs,h=th*vs}
            end
            local function badge(key,kx,cy,size)
                if not key then return end
                local bw=Style.width(key,size)+11
                makeRect(inkRoot,kx-bw,cy-10,bw,21,0xff292119)
                makeRect(inkRoot,kx-bw,cy-10,bw,2,0xffa78556)
                text(key,size,kx-bw/2,cy,.5,bw-3,Style.gold)
                return bw
            end
            if v.quick then
                if meta.key then
                    local bw=Style.width(meta.key,17)+11
                    badge(meta.key,x+w/2+bw/2,yy+12,17)
                end
                text(meta.caption or v.label,22,x+w/2,yy+(meta.key and 34 or 24),.5,w-12)
            elseif meta.item then
                if meta.empty then makeRect(inkRoot,x+w/2-6,y+h/2,12,2,0x66977958)
                else
                    text(meta.caption,22,x+w/2,y+31,.5,w-14)
                    text(meta.quantity and ("×"..meta.quantity),18,x+w-11,y+12,1,w-15,Style.gold)
                    if meta.equipped then text("已装",16,x+9,y+h-13,0,w-12,Style.jade) end
                end
            elseif meta.compact then
                text(v.label,18,x+w/2+10,y+h/2,.5,20,Style.moon)
            elseif meta.zone then
                local statusW=Style.width(meta.status,20)
                local labelW=w-31-statusW
                text(meta.zone,23,x+10,y+h/2+3,0,labelW)
                text(meta.status,20,x+w-10,y+h/2+3,1,w-21,Style.gold)
                Style.segments(inkRoot,x+10,y+6,w-20,meta.fill,meta.alert and 0xffd2845e or 0xffa2a27b)
            else
                local caption,hotkey=keyFrom(v.label)
                local bw=badge(hotkey,x+w-8,y+h/2,16) or 0
                local rows={}
                for line in (caption.."\n"):gmatch("(.-)\n") do
                    if line~="" then rows[#rows+1]=line end
                end
                local lines=#rows
                local start=x+(id and 51 or 10)
                local width=x+w-11-bw-(bw>0 and 6 or 0)-start
                local size=math.min(25,math.max(17,(h-(lines>1 and 8 or 10))/math.max(1,lines)*.83))
                for j,line in ipairs(rows) do
                    local cy=y+h/2+(lines/2+.5-j)*(size+3)
                    local left=v.left or id~=nil or bw>0
                    text(line,size,left and start or x+w/2,cy,left and 0 or .5,
                        left and width or w-15)
                end
            end
        end
        for i=used+1,#inkLabels do inkLabels[i].visible=false end
        -- Sparse icon indices do not contribute reliably to the Lua length operator.
        for i,sp in pairs(inkSprites) do if i>#visible then sp.node.visible=false end end
    end

    local previousButtons,previousScale,previousX,previousY
    local function sameButtons(a,b)
        if not b or #a~=#b then return false end
        for i,v in ipairs(a) do
            local old=b[i]
            if v.id~=old.id or v.x~=old.x or v.y~=old.y or v.w~=old.w or v.h~=old.h or v.hot~=old.hot
                or v.pressed~=old.pressed or v.selected~=old.selected or v.left~=old.left or v.quick~=old.quick then return false end
            local ma,mb=v.meta,old.meta
            if not not ma~=not not mb then return false end
            if ma then for k,value in pairs(ma) do if value~=mb[k] then return false end end end
        end
        return true
    end
    local function inkButtons(state)
        local view=state.view
        local visible=state.buttonInk or {}
        if view.k==previousScale and view.x==previousX and view.y==previousY and sameButtons(visible,previousButtons) then
            for i,v in ipairs(visible) do v.drawn=previousButtons[i].drawn end
        else
            paintButtons(visible,view)
            previousButtons=visible;previousScale,previousX,previousY=view.k,view.x,view.y
        end
        local active={};cooldownInk:clear()
        for i,v in ipairs(state.inlineIcons or {}) do
            local key=v.id..i
            local sprite=inlinePool[key]
            if not sprite then sprite=art.add(inkLayer,v.id,32);inlinePool[key]=sprite end
            active[key]=true;sprite.visible=true
            sprite.scaleX=v.size/sprite.width;sprite.scaleY=sprite.scaleX
            sprite.color=D.Color(v.tint or 0xffffffff)
            sprite.position=D.Vec2(v.x+v.size/2,1080-v.y-v.size/2)
            if v.cooldown and v.cooldown>0 then
                makeRect(cooldownInk,v.x,1080-v.y-v.size,v.size,v.size*math.min(1,v.cooldown),0x65403730)
            end
        end
        for key,sprite in pairs(inlinePool) do if not active[key] then sprite.visible=false end end
        local ink=state.inkText or {}
        for i,v in ipairs(ink) do
            labelAt(textLabels,i,v.text,v.px,v.x,v.y,0,v.color)
        end
        for i=#ink+1,#textLabels do textLabels[i].visible=false end
    end

    local bearingPlaque = D.Node()
    canvas:addChild(bearingPlaque, 29, "top-hud-bearing")
    bearingPlaque.visible = false
    local bearingInk = D.DrawNode()
    bearingPlaque:addChild(bearingInk)
    local bearing = outlined(topText(bearingPlaque, "", 28, 960, 1022, COL.moon, "target", .5))
    local questPlaque, updateQuest = questTracker(canvas, g)
    local villageHUD=VillageHUD.new(canvas,g)
    local lastKey = ""
    local lastPage = ""
    local talkAge = 1.0
    local warmKey,warmJobs,warmIndex,warmLabel,warmSize
    -- A detached label puts a few glyphs per frame into Dora's font cache.
    local function warmBattleText(view,tactics,name)
        local battle=tactics.b
        if not battle then return end
        local heading=boardFontSize(view,27)
        local stamina=boardFontSize(view,25)
        local control=boardFontSize(view,19)
        local jade=boardFontSize(view,18)
        local zones=table.concat(battle.zones)
        local key=("%d/%d/%d/%d/%s/%s"):format(heading,stamina,control,jade,name,zones)
        if warmKey~=key then
            warmKey,warmJobs,warmIndex,warmLabel,warmSize=key,{},1,nil,nil
            local numbers="0123456789"
            local function queue(size, sample)
                local seen,chunk,length={},"",0
                for _,cp in utf8.codes(sample) do
                    if not seen[cp] then
                        seen[cp]=true
                        chunk,length=chunk..utf8.char(cp),length+1
                        if length==6 then
                            warmJobs[#warmJobs+1]={size,chunk}
                            chunk,length="",0
                        end
                    end
                end
                if length>0 then warmJobs[#warmJobs+1]={size,chunk} end
            end
            queue(heading,"第 / 波 · 回溯交战击退敌情"..zones..numbers)
            queue(stamina,"战术观察 · 体力"..name..numbers)
            queue(control,"Shift 闪步·空格跳跃·Alt 操作界面")
            queue(jade,"残时玉 [Y]")
            queue(40,"众志成城启用守具切换视角援护查看主角派遣到防区战略图调动所选队伍压力门破敌占MTabVHomeFGQ. ·%…s"..zones..name..numbers)
        end
        local job=warmJobs[warmIndex]
        if not job then return end
        if warmSize~=job[1] then
            warmSize=job[1]
            warmLabel=D.Label(Style.font,warmSize)
        end
        if warmLabel then warmLabel.text=job[2] end
        warmIndex=warmIndex+1
        if warmIndex>#warmJobs then warmLabel=nil end
    end

    local portraitSp = nil
    local vPillarNode = nil
    local talkIsHero = false

    local function rebuild(s, area, uiState, w, h)
        staticNode:removeAllChildren()
        exploreStatic.visible=false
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
            Style.plate(dn,(1920-mw)/2,(1080-mh)/2,mw,mh,0xff3d2e24,COL.honey,6)
            return
        end
        if ov=="first_display" then
            makeRect(dn,0,0,1920,1080,0xb7251c16)
            Style.plate(dn,493,194,934,698,0xfa3c2e24,COL.honey,6)
            makeRect(dn,512,218,4,650,COL.cinnabar)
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
            Style.plate(dn,992,263,700,548,0xe83c2d22,0xd2ac8054,6)
            return
        elseif ov == "settings" or ov == "inventory" or ov == "codex" then
            makeRect(dn, 0, 0, 1920, 1080, (ov=="codex" and 0xfff3efe4 or 0xD41B1510))
            -- 顶部与底部细木界线（无厚重外框，与 HTML 1:1 一致）
            makeRect(dn, 56, 956, 1808, 2, 0x68C89B63)
            makeRect(dn, 56, 114, 1808, 1, 0x48C89B63)
            local title = ov == "settings" and "设置" or (ov == "inventory" and "行囊" or "典籍录")
            local sub = ov == "settings" and "画面 · 声音 · 操作 · 游戏 · 辅助"
                or (ov == "inventory" and "随身物品" or "兵书 · 图鉴 · 任务日志 · 人物")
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
                Style.plate(dn,129,121,1662,808,0xf13b2b21,0xffaa8157,6)
                Style.plate(dn,1206,264,552,571,Style.paper,0xffffedc3,5)
                makeRect(dn,137,849,1614,1,0xff896a4a)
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
        if ov=="estate" and g.chapterHost.homeMenu=="formation" then for _,r in ipairs({{105,88,395,885},{507,88,787,885},{1300,88,516,885}}) do Style.plate(dn,r[1],r[2],r[3],r[4],0xf03c2e24,0xbbad8355,5) end;return end
        if ov=="estate" and g.chapterHost.homeMenu=="decor" then Style.plate(dn,165,15,1590,176,0xef3c2e24,0xbbad8355,5);return end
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
            addLabel(staticNode,uiState.credits and ("《%s》制作组　　浮风 · 泠朔与协作成员"):format(Style.gameTitle) or ("堡墙合拢　·　木石入库 %d 批　·　文化图鉴 %d / 1"):format(s.materials,s.optional.folk and 1 or 0),26,960,548,COL.moon,.5,.5)
            addLabel(staticNode,s.optional.directEntry and "章节选读 · 数值汇总本次旅程" or "自水乡启程　　于今日重逢",22,960,495,COL.honey,.5,.5)
            return
        elseif ov=="cover" then
            if uiState.titleConfirm then
                local ch=(uiState.titleConfirm=="select" and 568) or (uiState.titleConfirm=="slots" and 548) or 360
                local cy=684-ch
                drawSteppedBox(dn,190,cy,556,ch,0xe42e2924,0x666b5747)
            end
            local names=splitChars(Style.gameTitle)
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
            topStatus(staticNode, s, area, art)

            local name=s.name~="" and s.name or "顾溯川"
            if name~=plaqueName then
                if playerPlaque then playerPlaque:removeFromParent() end
                playerPlaque=playerNameplate(exploreStatic,art,name,0,0)
                plaqueName=name
            end
            playerPlaque.position=D.Vec2(0,0)
            exploreStatic.visible=true
        elseif (s.page == "交谈" or uiState and uiState.roadText) then
            local speaker,body=Dialogue.resolve(g)
            local context=require("CampaignBook").years[s.day].." · "..area.label
            talkIsHero=speaker and (speaker.hero or speaker.name==s.name or speaker.name=="顾溯川") or false
            local target=Story.nodes[s.step]
            local listener
            if talkIsHero then
                if uiState.roadDialogue then listener={name=uiState.roadDialogue.name,road=uiState.roadDialogue.id,portrait=uiState.roadDialogue.portrait}
                elseif target then listener=Dialogue.named(s,g:target(target[2]).name) end
            else
                listener=Dialogue.named(s,"hero")
            end
            local pillar,portrait=M.drawDialogue(staticNode,dn,speaker,body or "",context,listener)
            vPillarNode,portraitSp=pillar,portrait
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
        if (ov=="pause" or ov=="settings" or ov=="inventory" or ov=="codex" or ov=="map") and uiState.screen and (uiState.screen.toastT or 0)>0 and (uiState.screen.toast or "")~="" then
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
            local previewZone=(tactics.orderPrompt and not tactics.orderPrompt.jade and tactics.orderPrompt.zone)
                or (tactics.unitChosen and not tactics.dispatchHero and u and u.eta==0 and tactics.zone~=u.zone and tactics.zone)
            local path=tactics.unitChosen and u and (u.eta>0 and u.path or (previewZone and require("march")[u.zone] and require("march")[u.zone][previewZone]))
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
            VillageHUD.markers(g,animNode,makeRect)
        elseif s.page=="交谈" or uiState.roadText then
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

            -- 5. 右侧选项悬停体素轮转 + 点击朱砂压印闪框
            local ox,oy,ow,oh=table.unpack(uiState.optRect or {1508,220,340,58})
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
            local navPt = updateQuest(s, target, uiState)
            local ov = uiState and uiState.overlay or ""
            local exploring = s.page=="探索" and ov=="" and not uiState.modal and not uiState.roadText
            local key = table.concat({
                g.chapterHost.tactics and g.chapterHost.tactics.b and (ov=="deploy" or ov=="intermission") and math.floor((g.chapterHost.tactics.b.units[g.chapterHost.tactics.b.selected].eta or 0)*4) or "",
                g.chapterHost.tactics.folded and 1 or 0,g.chapterHost.tactics.tutorial or 0,s.page, ov, tostring(uiState.modal), tostring(uiState.credits), uiState.titleConfirm or "", uiState.screen and uiState.screen.codexIdx or 1, uiState.screen and uiState.screen.person or 1, uiState.screen and uiState.screen.codexTab or "", g.chapterHost.tactics and g.chapterHost.tactics.b and table.concat({g.chapterHost.tactics.zone,g.chapterHost.tactics.b.selected,g.chapterHost.tactics.b.orders,g.chapterHost.tactics.b.wave,math.floor(g.chapterHost.tactics.b.hero.hp),g.chapterHost.tactics.b.kills,g.chapterHost.tactics.b:threat(),g.chapterHost.tactics.b.heroMode and 1 or 0},"/") or "", uiState and uiState.mapDest or "",
                g.chapterHost.homeMenu or "",tostring(s.step), tostring(s.day), tostring(s.ap), tostring(s.grain),
                uiState.nav or "", tostring(s.carrying), s.name, s.last, area and area.label or "", #(uiState.bingshuRows or {}), #(uiState.mapBtnIcons or {}),
                g.chapterHost.h.dir.active and g.chapterHost.h.dir.i or "",tostring(g.chapterHost.h.dir.waiting),uiState.roadText or "", uiState.roadDialogue and uiState.roadDialogue.id or "", tostring(g.chapterHost.mix.showQuest), exploring and "" or math.floor(g.map.x), exploring and "" or math.floor(g.map.y), math.floor(vs.width), math.floor(vs.height)
            }, "|")
            if key ~= lastKey then
                lastKey = key
                rebuild(s, area, uiState, vs.width, vs.height)
            end
            staticLayer.opacity=uiState.talkOpacity or 1
            inkLayer.opacity=uiState.talkOpacity or 1
            bearingPlaque.visible=s.page=="探索" and not uiState.overlay and not uiState.modal and not uiState.roadText and
                (navPt~=nil or (not not g.route and target~=nil and not s.optional.atHome))
            if bearingPlaque.visible then
                local p=navPt or g:target(target[2]).point
                local bName=navPt and (uiState.navName or uiState.nav) or g:target(target[2]).name
                local a=math.atan(p[1]-g.map.x,p[2]-g.map.y)-g.chapterHost.h.r.yaw-math.pi
                local compass={"前方","左前","左侧","左后","后方","右后","右侧","右前"}
                local text=compass[math.floor((a%(2*math.pi))/(math.pi/4)+.5)%8+1].."  ·  "..bName
                if text~=bearing.text then
                    bearing.text=text
                    local textWidth=math.min(470,bearing.width)
                    local scale=textWidth/math.max(1,bearing.width)
                    bearing.scaleX,bearing.scaleY=scale,scale
                    bearing.x=978
                    bearingInk:clear()
                    local x=960-textWidth/2-14
                    bearingInk:drawPolygon({D.Vec2(x,1030),D.Vec2(x-7,1022),D.Vec2(x,1014),D.Vec2(x+7,1022)},
                        D.Color(COL.honey),1.5,D.Color(0xd9382a20))
                end
            end
            inkButtons(uiState)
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
            staticLayer.opacity=(uiState.talkOpacity or 1)*reveal
            inkLayer.opacity=(uiState.talkOpacity or 1)*reveal
            bearingPlaque.opacity=staticNode.opacity
            questPlaque.opacity=staticNode.opacity
            if transitionAge<.24 then local f=progress
                for j=0,7 do local phase=math.min(1,math.max(0,(f-j*.035)*1.35))
                    local w=(1-phase)^2*190;makeRect(curtain,0,135*j,w+.1,135,(math.floor(135*(1-f))<<24)|0x382c24)
                    makeRect(curtain,w,135*j,3,135,(math.floor(160*(1-f))<<24)|0xc89b63)
                end
            end
            g.transitionPhase=transitionAge
            villageHUD:update(dt,s.page=="探索" and not uiState.overlay and not uiState.roadText,uiState)
            if (ov=="deploy" or ov=="intermission") and not uiState.modal and transitionAge>=.24 then
                warmBattleText(vs,tac,s.name)
            end
        end,
        replayTalk = function() talkAge = 0 end,
        close = function() root:removeFromParent() end,
    }
end

return M
