-- Two validated slots retain the previous confirmed choice if a new write is interrupted.
local Dora = require("Dora")
local content = Dora.Content
local Store = {}
Store.__index = Store

function Store.new(absoluteDirectory)
    assert(content:isAbsolutePath(absoluteDirectory), "Display settings require an absolute app data path")
    return setmetatable({directory=absoluteDirectory}, Store)
end

function Store:path(slot)
    return self.directory .. "/display-v1-" .. slot .. ".txt"
end

function Store:load()
    local latest, found
    for slot=1,2 do
        local path = self:path(slot)
        if content:exist(path) then
            found = true
            local raw = content:load(path)
            if raw and #raw <= 80 then
                local number, id, mode = raw:match("^YC%-DISPLAY 1 (%d+) (%u+) ([a-z%-]+)\n$")
                local serial = tonumber(number)
                local valid = (id == "QHD" and mode == "desktop-fullscreen")
                    or ((id == "FHD" or id == "HD") and mode == "windowed")
                if valid and serial and serial >= 1 and serial <= 2147483647 and serial % 2 == slot % 2
                    and (not latest or serial > latest.serial) then
                    latest = {serial=serial,id=id,mode=mode}
                end
            end
        end
    end
    return latest, found and not latest and "保存的显示设置已损坏" or nil
end

function Store:save(option)
    local previous = self:load()
    local serial = previous and previous.serial + 1 or 1
    if serial > 2147483647 then return false end
    if not content:isdir(self.directory) and not content:mkdir(self.directory) then return false end
    local slot = serial % 2 == 1 and 1 or 2
    local path = self:path(slot)
    local raw = ("YC-DISPLAY 1 %d %s %s\n"):format(serial, option.id, option.mode)
    return content:save(path, raw) and content:load(path) == raw
end

return Store
