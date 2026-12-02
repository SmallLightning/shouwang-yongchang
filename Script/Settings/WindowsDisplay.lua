-- Read-only Windows geometry. The helper is a direct child of Dora, never a shell command.
local Dora = require("Dora")
local app, process = Dora.App, Dora.Process
local WindowsDisplay = {}
WindowsDisplay.__index = WindowsDisplay

local function decode(output)
    if #output > 512 then return nil end
    local monitor, payload = output:match("^YC%-DISPLAY%-1 (DISPLAY%d+) ([%d%-%s]+)$")
    if not monitor then return nil end
    local values = {}
    for word in payload:gmatch("%S+") do
        if not word:match("^%-?%d+$") then return nil end
        local number = tonumber(word)
        if not number or math.abs(number) > 1000000 then return nil end
        values[#values + 1] = number
    end
    if #values ~= 24 then return nil end
    local function rect(i)
        return {x=values[i], y=values[i+1], width=values[i+2], height=values[i+3]}
    end
    return {
        monitor=monitor, dpi=values[1], normal=values[2] == 1,
        desktop=rect(3), work=rect(7), outer=rect(11), client=rect(15),
        mode={width=values[19], height=values[20]},
        frame={left=values[21], top=values[22], right=values[23], bottom=values[24]},
    }
end

function WindowsDisplay.new(helperPath)
    return setmetatable({helperPath=helperPath}, WindowsDisplay)
end

function WindowsDisplay:cancel()
    if not self.handle then return end
    process:stop(self.handle, "kill")
    process:destroy(self.handle)
    self.handle = nil
end

-- Called from the settings update coroutine. Process.read polls without blocking the render thread.
function WindowsDisplay:read()
    if app.platform ~= "Windows" or not process then
        return nil, "当前平台无法查询显示器"
    end
    if not Dora.Content:isAbsolutePath(self.helperPath) or not Dora.Content:exist(self.helperPath) then
        return nil, "缺少 Windows 显示查询组件"
    end
    local started, handle = pcall(process.spawn, process, {program=self.helperPath, args={app.executablePath}})
    if not started or not handle then return nil, "无法启动显示查询" end
    self.handle = handle
    local deadline = app.runningTime + 1.5
    repeat
        coroutine.yield()
        local ok, result = pcall(process.read, process, handle, 0, 0)
        if not ok or not result then break end
        if not result.running then
            process:destroy(handle)
            self.handle = nil
            local reading = result.exit.exitCode == 0 and decode(result.stdout)
            if reading then return reading end
            return nil, "无法确认当前显示器和窗口"
        end
    until app.runningTime >= deadline
    self:cancel()
    return nil, "显示查询超时"
end

return WindowsDisplay
