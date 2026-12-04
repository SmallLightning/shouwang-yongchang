local Type=require("ReadableType")
-- 《守望·永昌》Dora SSR 1.10.2 完整实机 UI 面板（探索 HUD + 升级 1 精修对话 60fps 动效 + 暂停/五分类设置/舆图/行囊/典籍）
local D = require("Dora")
local UI = require("ImGui")
local Story = require("story")
local C = require("registry_data")
local VoxelUI = require("voxel_ui_layer")
local Screens = require("ui_screens")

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

    local function styledBtn(text, isPrimary, f, w, h, leftAlign)
        local bg = isPrimary and D.Color(0xFFB5402F) or D.Color(0xC8342E28)
        local glow=math.floor(8*(1+math.sin(D.App.totalTime*3)))
        local hov=D.Color((isPrimary and 0xffbc4d3a or 0xe84b4137)+glow*0x010100)
        local act = D.Color(0xFF8E2B1E)
        local brd = isPrimary and D.Color(0xFF7A251A) or D.Color(0x88C89B63)
        if not (w and h) then
            local sc=math.min(D.App.visualSize.width/1920,D.App.visualSize.height/1080)
            local width=18
            for _,cp in utf8.codes(text:match("^(.-)##") or text) do width=width+(cp<128 and 14 or 24) end
            w=math.min(width*sc,UI.GetContentRegionAvail().x);h=42*sc
        end
        local canvasText=true
        local face=canvasText and ("##paint_"..text) or text
        if canvasText then bg=D.Color(0);hov=bg;act=bg;brd=bg end
        local clicked = false
        UI.PushStyleVar("FrameRounding", 0, function()
            UI.PushStyleVar("FrameBorderSize", 1, function()
                UI.PushStyleVar("ButtonTextAlign", D.Vec2(leftAlign and 0.06 or 0.5, 0.5), function()
                    UI.PushStyleColor("Border", text:find("残时玉") and D.Color(0xff6fa597) or brd, function()
                        UI.PushStyleColor("Button", bg, function()
                            UI.PushStyleColor("ButtonHovered", hov, function()
                                UI.PushStyleColor("ButtonActive", act, function()
                                    UI.PushStyleColor("Text", D.Color(0xFFF1EEE4), function()
                                        local hit = false
                                        if w and h then hit = UI.Button(face, D.Vec2(w, h))
                                        else hit = UI.Button(text) end
                                        if uiState.backgroundPointer then hit=require("BackgroundPointer").hit(uiState,text,false) or hit end
                                        if canvasText then
                                            local a,b=UI.GetItemRectMin(),UI.GetItemRectMax()
                                            local list=uiState.buttonInk
                                            list[#list+1]={id=text,label=text:match("^(.-)##") or text,x=a.x,y=a.y,w=b.x-a.x,h=b.y-a.y,hot=UI.IsItemHovered(),selected=isPrimary,left=leftAlign}
                                        end
                                        if uiState.auditRects or text:find("壹") or text:find("贰") then
                                            local a,b=UI.GetItemRectMin(),UI.GetItemRectMax()
                                            if uiState.auditRects then uiState.auditRects[text]={a.x,a.y,b.x,b.y} end
                                            if uiState.auditActions then uiState.auditActions[text]=f end
                                            if (text:find("壹") or text:find("贰")) and UI.IsItemHovered() then
                                                local k=D.App.visualSize.height/1080
                                                uiState.optRect={a.x/k,1080-b.y/k,(b.x-a.x)/k,(b.y-a.y)/k}
                                                uiState.optHovered=true
                                            end
                                        end
                                        if UI.IsItemHovered() then
                                            uiState.hoverNow=text
                                            if uiState.hoverPrevious~=text then require("ChapterAudioRouter").dispatch(g.chapterHost,"UI_HOVER") end
                                        end
                                        if hit then clicked=true;uiState.consumed=true;require("ChapterAudioRouter").dispatch(g.chapterHost,"UI_PRESS"); f() end
                                    end)
                                end)
                            end)
                        end)
                    end)
                end)
            end)
        end)
        return clicked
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
        local sc=vs.height/1080
        local size=math.max(12,math.floor(38*math.max(.75,sc)+.5))
        if font~=size then UI.SetDefaultFont("sarasa-mono-sc-regular",size);font=size end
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
        if s.page~="命名" then uiState.nameFocus=nil;uiState.confirmName=nil end
        Type.begin(uiState);uiState.buttonInk={}
        uiState.largeButtons=true -- all explicit hit rectangles share their ink
        -- (s.page=="声明" and not overlay) or overlay=="settings" or overlay=="inventory" or overlay=="codex" or (host.tactics.b and host.tactics.b.phase=="交战" and not overlay)
        local t=host.tactics
        local function pane(id,x,y,w,h,f)
            UI.SetNextWindowPos(D.Vec2(x*sc,y*sc),"Always",D.Vec2(0,0))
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
            if overlay or uiState.settings.pending then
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
                    pane("talk_opt",1508,802,340,146,function()
                        local function advance(reply)
                            uiState.stampTimer=.28
                            if uiState.roadText then uiState.roadText=nil;uiState.roadDialogue=nil
                            elseif host.h.dir.waiting then host:advanceDialogueChoice(reply)
                            elseif not host.h.dir.active then g:interact() end
                        end
                        if host.h.dir.active and not host.h.dir.waiting then return end
                        styledBtn(host.h.dir.waiting and "  壹   问去街市的路" or "  壹   继续对话  [E]",true,function()
                            advance(host.h.dir.waiting and "沿岸走，到石桥就是街市。" or nil)
                        end,320*sc,58*sc,true)
                        -- Particle bounds are read from the actual ImGui item.
                        if host.h.dir.waiting then
                            styledBtn("  贰   谢过船家",false,function() advance("船家点了点头，把船缆系紧。") end,320*sc,58*sc,true)
                        end
                        if uiState.roadText then
                            if input.interact or input.back then advance() end
                            uiState.consumed=true
                        end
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
                pane("military_desk",1252,967,257,84,function()styledBtn("军务 · 编队",false,function()host:openEstate("formation") end,218*sc,54*sc)end)
                pane("hud_action",693,961,540,115,function()
                    for j,link in ipairs({{"舆图 M","map"},{"行囊 B","inventory"},{"典籍 T","codex"},{"暂停 Esc","pause"},{"引路 H","guide"}}) do
                        if j>1 then UI.SameLine() end
                        styledBtn(link[1],false,function()
                            if link[2]=="guide" then if g.route then g.route=nil else g:guide() end
                            else uiState.overlay=link[2] end
                        end,92*sc,92*sc)
                    end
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
                pane("chapter_cover",200,366,530,585,function()
                    Type.color(D.Color(0xffdfbc8b),uiState.titleConfirm=="intro" and "序章 · 历史虚构声明" or "守望 · 永昌　全篇")
                    UI.Separator()
                    if s.page=="声明" then
                        if uiState.titleConfirm=="slots" then
                            styledBtn("继续自动检查点",false,function() if g:restore() then uiState.titleConfirm=nil end end,510*sc,48*sc)
                            for i,summary in ipairs(uiState.slotCards) do
                                styledBtn(("槽位 %d  %s"):format(i,summary),false,function()
                                    if require("SaveSlots").use(g,i,false) then uiState.titleConfirm=nil end
                                end,510*sc,58*sc)
                            end
                            styledBtn("返回封面",false,function()uiState.titleConfirm=nil end,315*sc,52*sc)
                        elseif uiState.titleConfirm=="select" then
                            for _,v in ipairs({{"chapter1","第一章 · 乡土初识"},{"chapter2","第二章 · 烽火乡关"},{"chapter3","第三章 · 石筑永昌"},{"chapter4","第四章 · 百年守望"},{"epilogue","尾声 · 记忆长存"},{"homestead","通关后自由家园"},{"battle","战场演练"}}) do
                                styledBtn(v[2],false,function() uiState.titleConfirm=nil;host:selectChapter(v[1]) end,420*sc,48*sc)
                            end
                            styledBtn("返回封面",false,function()uiState.titleConfirm=nil end,420*sc,45*sc)
                        elseif not uiState.titleConfirm then
                            styledBtn("开始新章",true,function() uiState.titleConfirm="intro" end,330*sc,60*sc)
                            styledBtn("继续存档",false,function() uiState.slotCards=require("SaveSlots").cards(g);uiState.titleConfirm="slots" end,330*sc,60*sc)
                            styledBtn("章节选择",false,function() uiState.titleConfirm="select" end,330*sc,60*sc)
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
