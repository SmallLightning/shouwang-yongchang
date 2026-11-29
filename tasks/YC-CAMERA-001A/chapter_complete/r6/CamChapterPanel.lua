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
    local buf = D.Buffer(192)
    local last = ""
    local uiState = {
        overlay = nil, prevOverlay = nil,
        mapDest = "hall",
        optHovered = false, stampTimer = 0, rewindTimer = 0, reduceAnim = false,
    }
    g.uiState = uiState

    local vxLayer = VoxelUI.new(g)
    local origClose = g.close
    g.close = function(self)
        vxLayer.close()
        if origClose then origClose(self) end
    end

    local function styledBtn(text, isPrimary, f, w, h, leftAlign)
        local bg = isPrimary and D.Color(0xFFB5402F) or D.Color(0xC8342E28)
        local hov = isPrimary and D.Color(0xFFCC5340) or D.Color(0xE84B4137)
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
                                        if canvasText then
                                            local a,b=UI.GetItemRectMin(),UI.GetItemRectMax()
                                            local list=uiState.buttonInk
                                            list[#list+1]={id=text,label=text:match("^(.-)##") or text,x=a.x,y=a.y,w=b.x-a.x,h=b.y-a.y,hot=UI.IsItemHovered(),selected=isPrimary,left=leftAlign}
                                        end
                                        if uiState.auditRects or text:find("壹") or text:find("贰") then
                                            local a,b=UI.GetItemRectMin(),UI.GetItemRectMax()
                                            if uiState.auditRects then uiState.auditRects[text]={a.x,a.y,b.x,b.y} end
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
        uiState.stampTimer=math.max(0,uiState.stampTimer-dt)
        uiState.reduceAnim=uiState.settings.reduce
        local page=host.h.ui.page
        local overlay=page~="hud" and page or nil
        uiState.overlay=overlay
        local s=g.story
        Type.begin(uiState);uiState.buttonInk={}
        uiState.largeButtons=true -- all explicit hit rectangles share their ink
        -- (s.page=="声明" and not overlay) or overlay=="settings" or overlay=="inventory" or overlay=="codex" or (host.tactics.b and host.tactics.b.phase=="交战" and not overlay)
        local t=host.tactics
        local function pane(id,x,y,w,h,f)
            UI.SetNextWindowPos(D.Vec2(x*sc,y*sc),"Always",D.Vec2(0,0))
            UI.SetNextWindowSize(D.Vec2(w*sc,h*sc),"Always")
            UI.SetNextWindowBgAlpha(0)
            UI.Begin("###"..id,{"NoDecoration","NoMove","NoSavedSettings"},function()
                uiState.fontHeight=UI.GetTextLineHeight()
                f()
                if UI.IsWindowHovered() or UI.IsAnyItemActive() then g.panelHover=true end
            end)
        end
        g.panelHover=false
        local talk=require("R6Presentation").dialogue(host,dt)
        uiState.talkOpacity=(s.page=="交谈" and talk and not overlay) and host.talkFade or nil
        local decor=overlay
        withWarmTheme(function()
            if host.calendar and host.calendar.active then decor="hidden";return end
            if overlay then
                if overlay=="codex" then UI.PushStyleColor("Text",D.Color(0xff2e2924),function() drawScreens(dt) end)
                else drawScreens(dt) end
                if input.back and uiState.modal then
                    uiState.screen.confirm=nil;uiState.settings:finish(false);uiState.modal=nil;input.back=false
                end
                return
            end
            if t and t.b then
                decor=t.report and "settle" or (t.b.phase=="交战" or (t.field.effects and (t.field.effects.jadeTime or 0)>0)) and "live" or t.b.phase=="间歇" and "intermission" or "deploy"
                require("BattleHUD")(t,pane,styledBtn,sc)
            elseif (s.page=="交谈" and not talk) or (host.h.dir.active and s.page~="交谈" and not host.h.dir.waiting) then
                decor="hidden"
            elseif s.page=="交谈" or uiState.roadText or host.h.dir.waiting then
                UI.PushStyleVar("WindowPadding",D.Vec2(0,0),function()
                    pane("talk_opt",1508,802,340,146,function()
                        local function advance()
                            uiState.stampTimer=.28
                            if uiState.roadText then uiState.roadText=nil
                            elseif host.h.dir.waiting then host.h.dir:advance()
                            elseif not host.h.dir.active then g:interact() end
                        end
                        if host.h.dir.active and not host.h.dir.waiting then return end
                        styledBtn(host.h.dir.waiting and "  壹   问去街市的路" or "  壹   继续对话  [E]",true,function()
                            if host.h.dir.waiting then host.boatReply="沿岸走，到石桥就是街市。" end
                            advance()
                        end,320*sc,58*sc,true)
                        -- Particle bounds are read from the actual ImGui item.
                        if host.h.dir.waiting then
                            styledBtn("  贰   谢过船家",false,function() host.boatReply="船家点了点头，把船缆系紧。";advance() end,320*sc,58*sc,true)
                        end
                        if uiState.roadText then
                            if input.interact or input.back then advance() end
                            uiState.consumed=true
                        end
                    end)
                end)
            elseif s.page=="探索" then
                local who,d=g:nearest();local trg=Story.nodes[s.step]
                pane("hud_action",498,960,970,98,function()
                    if who==trg[2] and d<=1.65 then styledBtn("[F/E] "..g:target(who).name,true,function() g:interact() end)
                    else styledBtn(g.route and "停止引路" or "[H] 引路",false,function() if g.route then g.route=nil else g:guide() end end) end
                    for _,link in ipairs({{"舆图 M","map"},{"行囊 B","inventory"},{"典籍 T/L","codex"},{"暂停 Esc","pause"}}) do
                        UI.SameLine();styledBtn(link[1],false,function() uiState.overlay=link[2] end)
                    end
                    local e=g.roadOffer
                    if e and input.inspect and not s.optional["help_"..e[1]] then
                        if host.road:use(e) then uiState.roadText=s.last;uiState.roadName=e[2];uiState.consumed=true end
                    end
                    if e and not s.optional["help_"..e[1]] then
                        styledBtn("[I] "..e[9],false,function() if host.road:use(e) then uiState.roadText=s.last;uiState.roadName=e[2] end end)
                    end
                    if d<=1.65 and Story.sides[who] and not s.optional[s.day..who] and s.ap>0 then
                        UI.SameLine();styledBtn(Story.sides[who][1].." · 1 AP",false,function() if s:side(who) then g:save() end end)
                    end
                end)
            elseif s.page=="序章" then decor="hidden"
            else
                decor="cover"
                pane("chapter_cover",200,402,530,485,function()
                    Type.color(D.Color(0xffdfbc8b),uiState.titleConfirm=="intro" and "序章 · 历史虚构声明" or "第一章 · 上金烽烟")
                    UI.Separator()
                    if s.page=="声明" then
                        if not uiState.titleConfirm then
                            styledBtn("开始新章",true,function() uiState.titleConfirm="intro" end,330*sc,60*sc)
                            styledBtn("继续存档",false,function() if not g:restore() then last="尚无可继续的章节检查点" end end,330*sc,60*sc)
                            styledBtn("战场演练",false,function() host:practice() end,330*sc,60*sc)
                            styledBtn("退出游戏",false,function() uiState.titleConfirm="quit" end,330*sc,60*sc)
                        else
                            local intro=uiState.titleConfirm=="intro"
                            Type.wrap(intro and "1556 年永昌堡尚未建成。未来城破、残时玉回溯及三波防守为虚构演绎。" or "退出本次试玩？")
                            styledBtn(intro and "进入序章" or "确认退出",true,function()
                                uiState.titleConfirm=nil
                                if intro then s:advanceIntro() else host.exitRequested=true end
                            end,330*sc,60*sc)
                            styledBtn("返回",false,function()uiState.titleConfirm=nil end,330*sc,60*sc)
                        end
                    elseif s.page=="命名" then
                        Type.text("老船家：孩子，醒了？我该怎么称呼你？")
                        local entered=UI.InputText("姓名",buf,{"EnterReturnsTrue"})
                        local function confirm() s:advanceIntro(buf.text);g:save() end
                        if entered then confirm() else styledBtn("应声上岸",true,confirm) end
                    else
                        Type.wrap(s.name.."已成为王氏义师的骨干。下一章，乡亲们将商议筑堡。")
                        Type.text(("伤员 %d   物资损失 %d   救援 %d"):format(s.wounded,s.suppliesLost,s.rescued))
                        styledBtn("返回标题",true,function() host:title() end)
                    end
                    if last~="" then Type.text(last) end
                end)
            end
        end)
        if uiState.overlay~=overlay then require("ChapterAudioRouter").dispatch(host,uiState.overlay and "UI_PAGE_OPEN" or "UI_PAGE_CLOSE");host.h.ui:setPage(uiState.overlay or "hud");decor=uiState.overlay end
        if s.page=="交谈" and not talk and not overlay then
            decor="hidden";uiState.buttonInk={};uiState.inkText={}
        end
        uiState.talkVisible=s.page=="交谈" and talk and not overlay and decor~="hidden"
        uiState.overlay=decor
        vxLayer.update(dt,uiState)
    end
end
