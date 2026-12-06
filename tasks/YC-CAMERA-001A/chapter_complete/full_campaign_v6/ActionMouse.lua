local D=require("Dora")
local M={}
function M.follow(c)
 local t,s=c.tactics,c.g.story
 if not c.h.ui:ownsWorld() or c.h.dir.active or c.calendar.active or c.homeMenu or c.menu or c.buildMode or c.g.uiState.modal or c.g.uiState.roadText or c.g.uiState.settings.pending or c.g.uiState.settings.firstDisplay or t.orderPrompt or t.leavePrompt or t.report then return false end
 if t.b then return t.b.heroMode and t.b.phase=="交战" and not t.liveMap end
 return s.page=="探索" and not s.film
end
function M.update(c,alt)
 local lock=M.follow(c) and not alt or false
 local changed=c.mouseLocked~=lock
 if changed then D.Mouse.relativeMode=lock;c.mouseLocked=lock end
 return lock,changed
end
return M