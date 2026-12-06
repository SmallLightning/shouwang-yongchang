local Type=require("ReadableType")
local Style=require("VoxelStyle")
-- Dora SSR 1.10.2 完整实机 UI 面板（探索 HUD + 升级 1 精修对话 60fps 动效 + 暂停/五分类设置/舆图/行囊/典籍）
local D = require("Dora")
local UI = require("ImGui")
local Story = require("story")
local C = require("registry_data")
local VoxelUI = require("voxel_ui_layer")
local Screens = require("ui_screens")
local Guide = require("ExplorationGuide")

return function(g)
    local font=math.max(12,math.floor(38*math.max(.75,D.App.visualSize.height/1080)+.5))
    UI.SetDefaultFont("sarasa-mono-sc-regular",font)
    local editor=require("NameEditor").new();g.nameEditor=editor
    local last = ""
    local uiState = {
        overlay = nil, prevOverlay = nil,
        mapDest = "hall",
        optHovered = false, stampTimer = 0, rewindTimer = 0, reduceAnim = false,
    }
    g.uiState = uiState

    local vxLayer = VoxelUI.new(g)
    local spotlight=require("Spotlight").new()
    local origClose = g.close
    g.close = function(self)
        editor:close();vxLayer.close();spotlight.node:removeFromParent()
        if origClose then origClose(self) end
    end

    local function styledBtn(text, isPrimary, f, w, h, leftAlign, quick, meta)
        local label=text:match("^(.-)##") or text
        local view=uiState.view
        if not (w and h) then
            w=math.min((Style.width(label,24)+30)*view.k,UI.GetContentRegionAvail().x)
            h=45*view.k
        end
        local hit,hot,pressed
        UI.PushStyleColor("Button",D.Color(0),function()
            UI.PushStyleColor("ButtonHovered",D.Color(0),function()
                UI.PushStyleColor("ButtonActive",D.Color(0),function()
                    UI.PushStyleColor("Border",D.Color(0),function()
                        if meta and meta.empty then UI.Dummy(D.Vec2(w,h))
                        else
                            hit=UI.Button("##paint_"..text,D.Vec2(w,h))
                            if uiState.backgroundPointer then
                                hit=require("BackgroundPointer").hit(uiState,text,false) or hit
                            end
                        end
                        hot,pressed=UI.IsItemHovered(),UI.IsItemActive()
                    end)
                end)
            end)
        end)
        local a,b=UI.GetItemRectMin(),UI.GetItemRectMax()
        local pos,size=UI.GetWindowPos(),UI.GetWindowSize()
        local visible=UI.IsItemVisible() and a.x>=pos.x-1 and a.y>=pos.y-1
           and b.x<=pos.x+size.x+1 and b.y<=pos.y+size.y+1
        if uiState.auditClipped and not visible then
            uiState.auditClipped[text]={a.x,a.y,b.x,b.y,pos.x,pos.y,pos.x+size.x,pos.y+size.y}
        end
        if visible then
            local list=uiState.buttonInk
            list[#list+1]={id=text,label=label,x=a.x,y=a.y,w=b.x-a.x,h=b.y-a.y,hot=hot,
                selected=isPrimary,left=leftAlign,quick=quick,pressed=pressed,meta=meta}
            if (text:find("壹") or text:find("贰")) and hot then
                local k=view.k
                uiState.optRect={(a.x-view.x)/k,1080-(b.y-view.y)/k,(b.x-a.x)/k,(b.y-a.y)/k}
                uiState.optHovered=true
            end
            if uiState.auditRects then uiState.auditRects[text]={a.x,a.y,b.x,b.y} end
            if uiState.auditActions then uiState.auditActions[text]=f end
        end
        if hot and not (meta and meta.empty) then
            uiState.hoverNow=text
            if uiState.hoverPrevious~=text then require("ChapterAudioRouter").dispatch(g.chapterHost,"UI_HOVER") end
        end
        if hit and visible and f then
            uiState.consumed=true
            require("ChapterAudioRouter").dispatch(g.chapterHost,"UI_PRESS")
            f();return true
        end
        return false
    end

    local drawScreens = Screens.new(g, uiState, styledBtn)

    local function withWarmTheme(fn)
        UI.PushStyleVar("WindowRounding", 0, function()
            UI.PushStyleVar("FrameRounding", 0, function()
                UI.PushStyleVar("WindowBorderSize", 0, function()
                    UI.PushStyleColor("WindowBg", D.Color(0xD82E2924), function()
                        UI.PushStyleColor("Border", D.Color(0x88C89B63), function()
                            UI.PushStyleColor("TitleBgActive", D.Color(0xFF8A5A3B), function()
                                UI.PushStyleColor("Text", D.Color(0xFFF1EEE4), fn)
                            end)
                        end)
                    end)
                end)
            end)
        end)
    end

    local host=g.chapterHost
    return function(dt,input)
        dt=dt or D.App.deltaTime;input=input or {}
        local vs=D.App.visualSize
        local view=Style.viewport(vs);uiState.view=view
        local sc=view.k
        -- The visible type is drawn by Dora labels at viewport scale. Keep
        -- ImGui's font atlas stable while the screen previews a new size.
        if not font then UI.SetDefaultFont("sarasa-mono-sc-regular",32);font=true end
        uiState.hoverPrevious=uiState.hoverNow;uiState.hoverNow=nil
        uiState.consumed=false
        uiState.optHovered=false
        host.hudDoorId=nil
        uiState.stampTimer=math.max(0,uiState.stampTimer-dt)
        uiState.reduceAnim=uiState.settings.reduce
        local page=host.h.ui.page
        local overlay=page~="hud" and page or nil
        uiState.overlay=overlay
        local s=g.story
        if s.page~="命名" or overlay then editor:focus(false) end
        local campEdit=host.estateScene and host.estateScene.formationEdit
        if host.homeMenu=="formation" and (input.back or host.tactics.b and not host.tactics:canEditFormation()) then
            host.homeMenu=nil;input.back=false;uiState.consumed=true
        end
        if campEdit and campEdit.editor and (overlay or host.homeMenu~="formation") then campEdit.editor:focus(false) end
        if s.page~="命名" then uiState.nameFocus=nil;uiState.confirmName=nil end
        Type.begin(uiState);uiState.buttonInk={}
        uiState.largeButtons=true -- all explicit hit rectangles share their ink
        -- (s.page=="声明" and not overlay) or overlay=="settings" or overlay=="inventory" or overlay=="codex" or (host.tactics.b and host.tactics.b.phase=="交战" and not overlay)
        local t=host.tactics
        local function pane(id,x,y,w,h,f)
            UI.SetNextWindowPos(Style.pos(view,x,y),"Always",D.Vec2(0,0))
            UI.SetNextWindowSize(D.Vec2(w*sc,h*sc),"Always")
            UI.SetNextWindowBgAlpha(0)
            local flags={"NoDecoration","NoMove","NoSavedSettings"}
            if g.chapterHost and g.chapterHost.mouseLocked then flags[#flags+1]="NoInputs" end
            UI.Begin("###"..id,flags,function()
                uiState.fontHeight=UI.GetTextLineHeight()
                f()
                if UI.IsWindowHovered() or UI.IsAnyItemActive() then g.panelHover=true end
            end)
        end
        g.panelHover=false
        local talk=require("R6Presentation").dialogue(host,dt)
        uiState.talkOpacity=(s.page=="交谈" and talk and not overlay) and host.talkFade or nil
        local decor=overlay
        local screen=uiState.screen
        if overlay~="pause" then screen.confirm=nil end
        if uiState.lastScreenPage=="pause" and overlay~="pause" then screen.slotMode=nil end
        uiState.lastScreenPage=overlay
        if input.back and (screen.confirm or uiState.settings.pending) then
            screen.confirm=nil;uiState.settings:finish(false);input.back=false;uiState.consumed=true
        end
        uiState.modal=nil
        local function drawContent()
            local prefs=uiState.settings
            if prefs.firstDisplay then
                decor="first_display";uiState.consumed=true
                if prefs.pending and prefs.pending.deadline<=D.App.totalTime then prefs:finish(false) end
                pane("first_display",520,224,890,653,function()
                    Type.color(D.Color(0xffdfbc8b),"画面分辨率适配")
                    Type.wrap("选一个档位预览。15 秒内未确认将恢复上一档，之后可在设置中调整。")
                    local current=prefs:currentResIndex()
                    if prefs.pending then
                        local p=prefs.pending
                        Type.text(("预览中 · %d 秒后自动恢复"):format(math.ceil(p.deadline-D.App.totalTime)))
                    else
                        Type.text("当前画面　"..prefs.resLabels[current])
                    end
                    for idx,label in ipairs(prefs.resLabels) do
                        styledBtn(label..(idx==prefs:defaultResIndex() and "　推荐" or "").."##display"..idx,
                            idx==current,function()
                                if prefs.pending then prefs:finish(false) end
                                prefs:request(idx)
                            end,756*sc,51*sc,true)
                    end
                    styledBtn("确认并进入游戏",true,function()prefs:acceptDisplay() end,490*sc,58*sc)
                    if prefs.pending then
                        UI.SameLine()
                        styledBtn("恢复上一档",false,function()prefs:finish(false) end,254*sc,58*sc)
                    end
                end)
                return
            end
            if overlay or prefs.pending then
                if overlay=="codex" then UI.PushStyleColor("Text",D.Color(0xff2e2924),function() drawScreens(dt) end)
                else drawScreens(dt) end
                if uiState.modal then uiState.consumed=true end
                return
            end
            if host.calendar and host.calendar.active then decor="hidden";return end
            if (host.echoTime or 0)>0 and not host.homeMenu and not overlay then
                pane("echo_voice",480,743,980,90,function()Type.color(D.Color(0xffa4dbca),host.echoText)end)
            end
            if host.homeMenu then
                decor="estate";uiState.consumed=true;require("EstatePanel")(host,pane,styledBtn,sc);return
            end
            if s.optional.atHome and s.estate and s.estate.raid==1 and not overlay then
                pane("raid_notice",1290,285,595,118,function()
                    Type.text("城外哨报 · 乡兵候命");styledBtn("查看哨报",false,function()host:openEstate("raid")end,340*sc,43*sc)
                end)
            end
            if t and t.b then
                decor=t.report and "settle" or (t.b.phase=="交战" or (t.field.effects and (t.field.effects.jadeTime or 0)>0)) and "live" or t.b.phase=="间歇" and "intermission" or "deploy"
                if t.liveMap and not t.report then decor="intermission" end
                if t.orderPrompt then decor="order" end
                require("BattleHUD")(t,pane,styledBtn,sc)
            elseif (s.page=="交谈" and not talk) or (host.h.dir.active and s.page~="交谈" and not host.h.dir.waiting) then
                decor="hidden"
            elseif s.page=="交谈" or uiState.roadText or host.h.dir.waiting then
                UI.PushStyleVar("WindowPadding",D.Vec2(0,0),function()
                    pane("talk_opt",1508,802,356,146,function()
                        local advanced=false
                        local function advance(reply)
                            if advanced then return end
                            advanced=true
                            uiState.consumed=true
                            input.interact=false;input.start=false
                            uiState.stampTimer=.28
                            if uiState.roadText then uiState.roadText=nil;uiState.roadDialogue=nil
                            elseif host.h.dir.waiting then host:advanceDialogueChoice(reply)
                            elseif not host.h.dir.active then g:interact() end
                        end
                        if host.h.dir.active and not host.h.dir.waiting then return end
                        styledBtn(host.h.dir.waiting and "  壹   问去街市的路" or "  壹   继续对话  [F / E]",true,function()
                            advance(host.h.dir.waiting and "沿岸走，到石桥就是街市。" or nil)
                        end,340*sc,58*sc,true)
                        -- Particle bounds are read from the actual ImGui item.
                        if host.h.dir.waiting then
                            styledBtn("  贰   谢过船家",false,function() advance("船家点了点头，把船缆系紧。") end,340*sc,58*sc,true)
                        end
                        if input.interact or uiState.roadText and input.back then advance() end
                        if uiState.roadText then uiState.consumed=true end
                    end)
                end)
            elseif s.page=="探索" then
                local choices=require("FieldActions")
                local opts=choices.options(host);local selected=choices.selected(host,opts)
                if #opts>1 then
                    local wstep = (input.wheel or 0)>0.1 and -1 or (input.wheel or 0)<-0.1 and 1 or 0
                    if input.cycle then wstep = 1 end
                    if wstep ~= 0 then
                        selected = ((selected - 1 + wstep) % #opts) + 1
                        host.choiceKey = opts[selected].key
                        input.wheel = 0
                    end
                end
                host.hudDoorId=opts[selected] and opts[selected].doorId
                if #opts>0 then pane("world_actions",1390,581,468,#opts*58+16,function()
                    for j,o in ipairs(opts) do
                        styledBtn((j==selected and "[F]  " or "      ")..o.label,j==selected,function() host.choiceKey=nil;o.perform() end,445*sc,52*sc,true)
                    end
                end) end
                UI.PushStyleVar("WindowPadding", D.Vec2(0,0), function()
                    local q=Style.quest
                    local target=Story.nodes[s.step]
                    if target and host.mix.showQuest and not s.optional.atHome then
                        pane("hud_guide",q.x+15,q.guideY,q.w-30,46,function()
                            local busy=g.guideQuery or g.route or host.heldRoute
                            local label=g.guideQuery and "寻路中 [H]" or (busy and "停止引路 [H]" or "引路 [H]")
                            if g.guideBlockedUntil and D.App.totalTime<g.guideBlockedUntil then
                                local door=g.inside and g.doorwork.byId[g.inside]
                                label=door and door.phase==0 and "先开门再引路 [H]" or "暂时无路 [H]"
                            end
                            styledBtn(label,not not busy,function()
                                Guide.toggle(host)
                            end,(q.w-30)*sc,43*sc,true,false,{icon="guide"})
                        end)
                    end
                    local width, wide, gap, height=94,138,10,91
                    local total=4*width+wide+4*gap
                    pane("hud_action",(1920-total)/2,965,total,height,function()
                        for j,link in ipairs({{"舆图 M","map","舆图","M"},{"行囊 B","inventory","行囊","B"},
                                             {"典籍 T","codex","典籍","T"},{"暂停 Esc","pause","暂停","Esc"}}) do
                            if j>1 then UI.SameLine(0,gap*sc) end
                            styledBtn(link[1],false,function()uiState.overlay=link[2] end,
                                width*sc,height*sc,nil,true,{caption=link[3],key=link[4]})
                        end
                        UI.SameLine(0,gap*sc)
                        styledBtn("军务 · 编队",false,function()host:openEstate("formation") end,
                            wide*sc,height*sc,nil,true,{caption="军务 · 编队",icon="unit_shield"})
                    end)
                end)
            elseif s.page=="命名" then
                decor="naming"
                pane("answer_name",570,503,780,220,function()
                    if not uiState.nameFocus then editor.value="";editor.cursor=0;uiState.nameFocus=true end
                    editor:focus(true)
                    UI.InvisibleButton("##player_name",D.Vec2(754*sc,80*sc))
                    local a,b=UI.GetItemRectMin(),UI.GetItemRectMax()
                    uiState.nameRect={a.x,a.y,b.x,b.y}
                    if UI.IsItemClicked() and uiState.nameGlyphs then
                        local at=(D.Mouse.position.x-a.x)/sc-24;local i=0
                        for j,v in ipairs(uiState.nameGlyphs) do if at<v then break end;i=j end
                        editor.cursor=math.min(i,utf8.len(editor.value))
                    end
                    D.Keyboard:updateIMEPosHint(D.Vec2(a.x+24*sc,b.y))
                    local enter=editor:tick()
                    uiState.namePrefix,uiState.nameSuffix=editor:parts()
                    uiState.nameValue=uiState.namePrefix..uiState.nameSuffix;uiState.nameActive=editor.active
                    local function confirm()editor:focus(false);s:advanceIntro(editor.value);g:save();uiState.nameFocus=nil end
                    UI.Dummy(D.Vec2(1,14*sc))
                    uiState.confirmName=confirm
                    if enter then confirm() else styledBtn("应声上岸",true,confirm,754*sc,74*sc) end
                end)
            elseif s.page=="结尾" then
                decor="chronicle"
                pane("last_leaf",438,685,1100,115,function()
                    styledBtn("继续留在永昌堡",true,function()uiState.credits=nil;host:enterEstate(false) end,320*sc,58*sc);UI.SameLine();styledBtn("翻阅致谢",false,function()uiState.credits=not uiState.credits end,315*sc,58*sc);UI.SameLine()
                    styledBtn("返回封面",true,function()uiState.credits=nil;host:title() end,315*sc,58*sc)
                end)
            elseif s.page=="序章" then decor="hidden"
            else
                decor="cover"
                pane("chapter_cover",200,404,540,610,function()
                    Type.color(D.Color(0xffdfbc8b),uiState.titleConfirm=="intro" and "序章 · 历史虚构声明" or Style.gameTitle.."　全篇")
                    UI.Separator()
                    if s.page=="声明" then
                        if uiState.titleConfirm=="slots" then
                            styledBtn("继续自动检查点",false,function() if g:restore() then uiState.titleConfirm=nil end end,504*sc,48*sc)
                            for i,summary in ipairs(uiState.slotCards) do
                                styledBtn(("槽位 %d  %s"):format(i,summary),false,function()
                                    if require("SaveSlots").use(g,i,false) then uiState.titleConfirm=nil end
                                end,504*sc,52*sc)
                            end
                            styledBtn("返回封面",false,function()uiState.titleConfirm=nil end,315*sc,48*sc)
                        elseif uiState.titleConfirm=="select" then
                            for _,v in ipairs({{"chapter1","第一章 · 乡土初识"},{"chapter2","第二章 · 烽火乡关"},{"chapter3","第三章 · 石筑永昌"},{"chapter4","第四章 · 百年守望"},{"epilogue","尾声 · 记忆长存"},{"homestead","通关后自由家园"},{"battle","战场演练"}}) do
                                styledBtn(v[2],false,function() uiState.titleConfirm=nil;host:selectChapter(v[1]) end,440*sc,46*sc)
                            end
                            styledBtn("返回封面",false,function()uiState.titleConfirm=nil end,440*sc,46*sc)
                        elseif not uiState.titleConfirm then
                            styledBtn("开始新章",true,function() uiState.titleConfirm="intro" end,330*sc,60*sc)
                            styledBtn("继续存档",false,function() uiState.slotCards=require("SaveSlots").cards(g);uiState.titleConfirm="slots" end,330*sc,60*sc)
                            styledBtn("章节选择",false,function() uiState.titleConfirm="select" end,330*sc,60*sc)
                            styledBtn("设　置",false,function() uiState.prevOverlay=nil;uiState.overlay="settings" end,330*sc,60*sc)
                            styledBtn("退出游戏",false,function() uiState.titleConfirm="quit" end,330*sc,60*sc)
                        else
                            local intro=uiState.titleConfirm=="intro"
                            Type.wrap(intro and "历史为依据，虚构为表达。1556 年聚落尚未筑堡。未来城破与战役分波为虚构；残时玉只能挽救局部生者。" or "退出本次试玩？")
                            styledBtn(intro and "进入序章" or "确认退出",true,function()
                                uiState.titleConfirm=nil
                                if intro then s:advanceIntro() else host.exitRequested=true end
                            end,330*sc,60*sc)
                            styledBtn("返回",false,function()uiState.titleConfirm=nil end,330*sc,60*sc)
                        end
                    else
                        Type.wrap("全剧终 · 守望纪事　"..s.name)
                        Type.wrap(("总击退 %d　筑堡合拢　文化图鉴 %d / 1"):format(s.kills,s.optional.folk and 1 or 0))
                        Type.wrap("致谢　谨献给守护乡土、保存记忆的人们。")
                        Type.text(("伤员 %d   物资损失 %d   救援 %d"):format(s.wounded,s.suppliesLost,s.rescued))
                        styledBtn("返回标题",true,function() host:title() end)
                    end
                    if last~="" then Type.text(last) end
                end)
            end
        end
        withWarmTheme(function() drawContent() end)
        if uiState.overlay~=overlay then require("ChapterAudioRouter").dispatch(host,uiState.overlay and "UI_PAGE_OPEN" or "UI_PAGE_CLOSE");host.h.ui:setPage(uiState.overlay or "hud") end
        if s.page=="交谈" and not talk and not overlay and not uiState.modal then
            decor="hidden";uiState.buttonInk={};uiState.inkText={}
        end
        uiState.talkVisible=s.page=="交谈" and talk and not overlay and decor~="hidden"
        uiState.overlay=decor
        vxLayer.update(dt,uiState)
        require("Spotlight").draw(spotlight,host,pane,styledBtn,sc,overlay,input)
    end
end
