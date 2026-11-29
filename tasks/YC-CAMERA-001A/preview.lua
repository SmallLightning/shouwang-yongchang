local D=require("Dora")
return function()
 local c=D.Content;local file=c:getFullPath("tasks/YC-CAMERA-001A/preview.lua")
 if not c:isAbsolutePath(file) then file=c:getFullPath("preview.lua") end
 local root=D.Path:getPath(file);assert(c:exist(D.Path(root,"CamHost.lua")),"camera package missing")
 local prior=c.searchPaths;c:insertSearchPath(1,root)
 D.thread(function()
  local ok,msg=xpcall(function()require("CamRun")("play",nil,root)end,debug.traceback)
  c.searchPaths=prior;if not ok then error(msg) end
  local dev=package.loaded["Script.Dev.Entry"];if dev then dev.stop() end
 end)
end