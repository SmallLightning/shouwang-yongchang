-- Reusable display transaction. No scene, UI, or developer settings dependencies.
local Dora = require("Dora")
local app, view = Dora.App, Dora.View
local WindowsDisplay = require("Script.Settings.WindowsDisplay")
local Store = require("Script.Settings.ConfirmedDisplayStore")

local DisplaySettings = {}
DisplaySettings.__index = DisplaySettings

local presets = {
    {id="QHD", width=2560, height=1440, mode="desktop-fullscreen"},
    {id="FHD", width=1920, height=1080, mode="windowed"},
    {id="HD", width=1280, height=720, mode="windowed"},
}

local function sameSize(a, b)
    return a.width == b.width and a.height == b.height
end

local function samePosition(a, b)
    return a.x == b.x and a.y == b.y
end

local function contains(area, rect)
    return rect.width > 0 and rect.height > 0 and rect.x >= area.x and rect.y >= area.y
        and rect.x + rect.width <= area.x + area.width and rect.y + rect.height <= area.y + area.height
end

local function measure()
    return {
        window=app.winSize, position=app.winPosition, fullscreen=app.fullScreen,
        buffer=app.bufferSize, logical=view.size, visual=app.visualSize,
        dpiRatio=app.devicePixelRatio, safeArea=app.safeArea,
    }
end

local function aligned(live, metrics)
    return live and live.dpi == 96 and math.abs(metrics.dpiRatio - 1) <= .005
        and live.normal and sameSize(live.client, metrics.window)
        and samePosition(live.client, metrics.position)
end

local function fillsDesktop(live)
    return sameSize(live.desktop, live.mode) and sameSize(live.client, live.desktop)
        and sameSize(live.outer, live.desktop) and samePosition(live.client, live.desktop)
        and samePosition(live.outer, live.desktop)
end

local function plan(option, live, metrics, reason)
    if not live then return nil, reason or "正在查询显示器" end
    if not live.normal then return nil, "请先还原已最大化或最小化的窗口" end
    if live.dpi ~= 96 or math.abs(metrics.dpiRatio - 1) > .005 then
        return nil, "当前 Windows 缩放比例尚未验证"
    end
    if not aligned(live, metrics) then return nil, "当前窗口尺寸或位置尚未确认" end
    if option.mode == "desktop-fullscreen" then
        if sameSize(live.desktop, option) and sameSize(live.mode, option) then
            return {fullscreen=true}
        end
        return nil, "当前显示器桌面模式需要为 2560×1440"
    end
    local frame = live.frame
    local outerWidth = option.width + frame.left + frame.right
    local outerHeight = option.height + frame.top + frame.bottom
    local work = live.work
    if outerWidth > work.width or outerHeight > work.height then
        return nil, "当前屏幕工作区放不下窗口"
    end
    return {fullscreen=false, position=Dora.Vec2(
        math.floor(work.x + (work.width - outerWidth) / 2 + frame.left),
        math.floor(work.y + (work.height - outerHeight) / 2 + frame.top))}
end

local function waitFor(test, seconds)
    local deadline = app.runningTime + seconds
    repeat
        coroutine.yield()
        if test() then return true end
    until app.runningTime >= deadline
    return false
end

local function settle(seconds)
    local deadline = app.runningTime + seconds
    repeat coroutine.yield() until app.runningTime >= deadline
end

function DisplaySettings.new(options)
    local self = setmetatable({
        adapter=options.adapter or WindowsDisplay.new(options.helperPath),
        store=options.store or Store.new(options.dataDirectory),
        phase="idle", message="正在查询显示器", refreshAt=0,
        confirmationSeconds=options.confirmationSeconds or 12,
        onLayout=options.onLayout,
    }, DisplaySettings)
    self.saved, self.savedWarning = self.store:load()
    if self.savedWarning then self.message = self.savedWarning end
    return self
end

function DisplaySettings:readLive()
    self.live, self.probeReason = self.adapter:read()
    return self.live
end

function DisplaySettings:choices()
    local metrics, choices = measure(), {}
    for index, option in ipairs(presets) do
        local target, reason = plan(option, self.live, metrics, self.probeReason)
        choices[index] = {
            id=option.id, width=option.width, height=option.height, mode=option.mode,
            available=target ~= nil, reason=reason,
            current=sameSize(metrics.window, option) and sameSize(metrics.buffer, option)
                and metrics.fullscreen == (option.mode == "desktop-fullscreen"),
        }
    end
    return choices
end

function DisplaySettings:getState()
    local choices = self:choices()
    local recommended, savedAvailable
    for _, option in ipairs(choices) do
        if option.available then
            recommended = recommended or option.id
            if self.saved and self.saved.id == option.id then savedAvailable = true end
        end
    end
    return {
        phase=self.phase, options=choices, recommended=recommended, message=self.message,
        saved=self.saved and self.saved.id, savedAvailable=savedAvailable == true,
        remaining=self.deadline and math.max(0, math.ceil(self.deadline-app.runningTime)),
        pending=self.pending and self.pending.id, metrics=measure(), live=self.live,
        canRestore=self.initial ~= nil and self.didChange == true and self.phase == "idle",
    }
end

function DisplaySettings:finish(message)
    self.phase, self.message = "idle", message
    self.previous, self.pending, self.action, self.deadline = nil, nil, nil, nil
    self.refreshAt = app.runningTime + 3
end

function DisplaySettings:onAppChange(setting)
    if setting == "Size" or setting == "Position" or setting == "FullScreen" then
        self.refreshAt = app.runningTime + .18
        self.nativeCheckAt = 0
    end
end

function DisplaySettings:update()
    local metrics = measure()
    local key = ("%s/%s/%s/%s/%s/%s/%s/%s/%s/%s/%s"):format(
        metrics.logical.width,metrics.logical.height,metrics.window.width,metrics.window.height,
        metrics.buffer.width,metrics.buffer.height,tostring(metrics.fullscreen),metrics.safeArea.x,
        metrics.safeArea.y,metrics.safeArea.width,metrics.safeArea.height)
    if key ~= self.layoutKey then
        self.layoutKey = key
        if self.onLayout then self.onLayout(metrics) end
    end

    if not self.job and app.runningTime >= self.refreshAt then
        self.job = coroutine.create(function()
            self:readLive()
            if self.message == "正在查询显示器" then
                self.message = self.probeReason or "选择档位后试用"
            end
            self.refreshAt = app.runningTime + 3
        end)
    end
    if not self.job then return end
    local ok, errorMessage = coroutine.resume(self.job)
    if not ok then
        self.adapter:cancel()
        print("[DisplaySettings] " .. tostring(errorMessage))
        local previous = self.previous
        if previous and self.phase ~= "rollingBack" then
            self.job = coroutine.create(function() self:rollback("显示切换遇到错误", previous) end)
        else
            self.job = nil
            self:finish("显示操作异常，请检查窗口")
        end
    elseif coroutine.status(self.job) == "dead" then
        self.job = nil
    end
end

function DisplaySettings:capture(live, metrics)
    if not aligned(live, metrics) or metrics.buffer.width < 1 or metrics.buffer.height < 1 then return nil end
    if metrics.fullscreen and not fillsDesktop(live) then return nil end
    if not metrics.fullscreen and not contains(live.work, live.outer) then return nil end
    metrics.monitor = live.monitor
    return metrics
end

function DisplaySettings:validate(expected, monitor, exactPosition)
    local live = self:readLive()
    local metrics = measure()
    if not live or live.monitor ~= monitor or live.dpi ~= 96 or not live.normal
        or math.abs(metrics.dpiRatio - 1) > .005 or metrics.fullscreen ~= expected.fullscreen
        or not sameSize(live.client, expected.window) or not sameSize(metrics.window, expected.window)
        or not sameSize(metrics.buffer, expected.buffer) then
        return false
    end
    if expected.fullscreen then return aligned(live, metrics) and fillsDesktop(live) end
    if not contains(live.work, live.outer) then return false end
    local positionMatches = samePosition(live.client, metrics.position)
        and (not exactPosition or samePosition(live.client, expected.position))
    return positionMatches, not positionMatches and live or nil
end

function DisplaySettings:apply(expected, monitor, exactPosition)
    if expected.fullscreen then
        app.fullScreen = true
    else
        if app.fullScreen then
            app.fullScreen = false
            if not waitFor(function() return not app.fullScreen end, 2) then return false end
            settle(.12)
            -- Recheck when leaving the desktop mode before moving/resizing the window.
            local live = self:readLive()
            if live and live.monitor ~= monitor then return false end
        end
        app.winSize = expected.window
    end
    if not waitFor(function()
        return app.fullScreen == expected.fullscreen and sameSize(app.winSize, expected.window)
            and sameSize(app.bufferSize, expected.buffer)
    end, 2) then return false end
    settle(.12)
    if not expected.fullscreen then
        app.winPosition = expected.position
        settle(.12)
    end
    local valid, misplaced = self:validate(expected, monitor, exactPosition)
    if valid or not misplaced then return valid end

    -- SDL can report the requested position while Win32 is still at its fullscreen-exit center.
    -- Submit a distinct in-bounds position once, then require exact native readback again.
    local x, y = expected.position.x, expected.position.y
    local frame, work = misplaced.frame, misplaced.work
    local right = work.x + work.width
    local offset = x + expected.window.width + frame.right < right and 1 or -1
    if x + offset - frame.left < work.x then return false end
    app.winPosition = Dora.Vec2(x + offset,y)
    settle(.16)
    app.winPosition = expected.position
    settle(.16)
    return self:validate(expected, monitor, exactPosition)
end

function DisplaySettings:rollback(message, previous)
    self.phase, self.deadline, self.message = "rollingBack", nil, "正在恢复窗口"
    local live = self:readLive()
    local sameMonitor = not live or live.monitor == previous.monitor
    local fullscreenPossible = live and sameSize(live.desktop,previous.window)
        and sameSize(live.mode,previous.window) and live.dpi == 96
    local frameFits = not live or (live.dpi == 96 and contains(live.work, {
        x=previous.position.x-live.frame.left,y=previous.position.y-live.frame.top,
        width=previous.window.width+live.frame.left+live.frame.right,
        height=previous.window.height+live.frame.top+live.frame.bottom,
    }))
    if sameMonitor and ((previous.fullscreen and (fullscreenPossible or not live))
        or (not previous.fullscreen and frameFits)) then
        if self:apply(previous, previous.monitor, true) then
            self:finish(message .. "，已恢复")
            return
        end
        if not self.live and app.fullScreen == previous.fullscreen and sameSize(app.winSize,previous.window)
            and sameSize(app.bufferSize,previous.buffer)
            and (previous.fullscreen or samePosition(app.winPosition,previous.position)) then
            self:finish(message .. "，窗口已恢复，显示器待核对")
            return
        end
    end

    live = self:readLive()
    local option = presets[3]
    local target = plan(option, live, measure())
    if target then
        local size = Dora.Size(option.width, option.height)
        if self:apply({fullscreen=false, window=size, buffer=size, position=target.position}, live.monitor, true) then
            self:finish(message .. "，已回退到 720p 窗口")
            return
        end
    end
    -- When no geometry is trustworthy, leave the OS in windowed mode without forcing new dimensions.
    if app.fullScreen then app.fullScreen = false end
    self:finish(message .. "，请检查当前窗口")
end

function DisplaySettings:trial(option)
    self.phase, self.message = "checking", "正在检查当前显示器"
    local live = self:readLive()
    local metrics = measure()
    local target, reason = plan(option, live, metrics, self.probeReason)
    if not target then self:finish(reason) return end
    if self.action == "cancel" then self:finish("已取消") return end
    local previous = self:capture(live, metrics)
    if not previous then self:finish("当前窗口无法安全恢复，请先还原窗口") return end
    self.initial = self.initial or previous
    self.previous, self.pending, self.didChange = previous, option, true
    self.phase, self.message = "applying", "正在切换并核对画面"

    local size = Dora.Size(option.width, option.height)
    local expected = {window=size, buffer=size, fullscreen=target.fullscreen, position=target.position}
    if not self:apply(expected, previous.monitor, true) then
        self:rollback("尺寸校验失败",previous)
        return
    end
    self.phase = "confirming"
    self.deadline = app.runningTime + self.confirmationSeconds
    self.nativeCheckAt = app.runningTime + .8
    repeat
        if self.action == "cancel" then self:rollback("已撤销",previous) return end
        if app.runningTime >= self.deadline then self:rollback("确认超时",previous) return end
        if app.fullScreen ~= expected.fullscreen or not sameSize(app.winSize,expected.window)
            or not sameSize(app.bufferSize,expected.buffer) then
            self:rollback("检测到窗口变化",previous)
            return
        end
        if self.action == "confirm" or app.runningTime >= self.nativeCheckAt then
            if not self:validate(expected,previous.monitor,true) then
                self:rollback("显示环境已变化",previous)
                return
            end
            self.nativeCheckAt = app.runningTime + .8
            if self.action == "confirm" and app.runningTime < self.deadline then
                if not self.store:save(option) then self:rollback("显示设置保存失败",previous) return end
                self.saved, self.savedWarning = self.store:load(), nil
                self:finish("已确认并保存")
                return
            end
        end
        coroutine.yield()
    until false
end

function DisplaySettings:request(id)
    if self.phase ~= "idle" then return false end
    for _, option in ipairs(presets) do
        if option.id == id then
            self.adapter:cancel()
            self.phase = "checking"
            self.job = coroutine.create(function() self:trial(option) end)
            return true
        end
    end
    return false
end

function DisplaySettings:confirm()
    if self.phase ~= "confirming" or self.action == "cancel" or app.runningTime >= self.deadline then return false end
    self.action = "confirm"
    return true
end

function DisplaySettings:cancel()
    if self.phase ~= "checking" and self.phase ~= "applying" and self.phase ~= "confirming" then return false end
    self.action = "cancel"
    return true
end

function DisplaySettings:restoreInitial()
    if self.phase ~= "idle" or not self.initial or not self.didChange then return false end
    self.adapter:cancel()
    self.phase = "rollingBack"
    self.job = coroutine.create(function()
        self:rollback("退出显示测试",self.initial)
        if self.message == "退出显示测试，已恢复" then self.didChange = false end
    end)
    return true
end

function DisplaySettings:close(restoreInitial)
    self.adapter:cancel()
    self.job = nil
    local state = (restoreInitial and self.didChange and self.initial) or self.previous
    if not state then return end
    -- A host should await cancellation before unmounting, since cleanup cannot wait for readback.
    app.fullScreen = state.fullscreen
    if not state.fullscreen then
        app.winSize = state.window
        app.winPosition = state.position
    end
end

return DisplaySettings
