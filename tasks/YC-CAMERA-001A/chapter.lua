local D=require("Dora")
return function(options)
 local probe=type(options)=="table" and options.cameraEntryProbe
 local c=D.Content;local f=c:getFullPath("tasks/YC-CAMERA-001A/chapter.lua")
 if not c:isAbsolutePath(f) then f=c:getFullPath("chapter.lua") end
 local root=D.Path:getPath(f);local dep=D.Path(D.Path:getPath(root),"YC-012A")
 assert(c:exist(D.Path(dep,"registry_data.lua")),"YC-012A sibling package required")
 local old=c.searchPaths;c:insertSearchPath(1,dep);c:insertSearchPath(1,root)
 D.thread(function()
  local ok,msg=xpcall(function()require("CamCampaignRun")("chapter",nil,root,probe) end,debug.traceback)
  c.searchPaths=old;if probe then probe.done=true;probe.error=not ok and msg or nil;return end;if not ok then error(msg) end
  local dev=package.loaded["Script.Dev.Entry"];if dev then dev.stop() end
 end)
end