-- Dora Web IDE: select this file and run THIS file (not the project).
local D=require("Dora")
return function(argument)
    local c,path=D.Content,D.Path
    local file=c:getFullPath("tasks/YC-012A/preview.lua")
    if not c:isAbsolutePath(file) then file=c:getFullPath("preview.lua") end
    assert(c:isAbsolutePath(file) and c:exist(file),"Cannot locate the YC-012A preview")
    local root=path:getPath(file)
    assert(c:exist(path(root,"ASSET_CONTRACT.json")),"Missing YC-012A package")
    c:insertSearchPath(1,root)
    local state=path(root,"workspace_delivery","local")
    if not c:exist(state) then assert(c:mkdir(state)) end
    -- The isolated acceptance host supplies a separate save slot and a scene observer.
    local test=type(argument)=="table" and argument.acceptance
    local options={sharedHost=true,checkpoint=path(state,"checkpoint.txt")}
    if test then options.checkpoint=test.checkpoint;options.onReady=test.onReady end
    local run=require("entry")
    D.thread(function()
        local ok,err=xpcall(function() run("play",state,options) end,debug.traceback)
        D.Mouse.relativeMode=false
        if not ok then
            c:save(path(state,"launch-error.txt"),tostring(err))
            error(err)
        end
        if test then test.finished=true
        else
            local dev=package.loaded["Script.Dev.Entry"]
            if dev then dev.stop() end
        end
    end)
end
