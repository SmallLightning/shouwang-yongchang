local D = require("Dora")

return function(path)
 local c = require("CamCampaign").new(function() end,D.Path(path,"isolated.sav"))
 local g = c.g
 local rows = {"page,first_s,mid_s,completion_wall_s,rendered_frames"}
 local function frame()
  D.sleep()
  c:tick(D.App.deltaTime,{right=0,forward=0,dx=0,dy=0,wheel=0},true)
 end
 local function transition(name,action)
  for _=1,4 do frame() end
  action()
  frame()
  local start = D.App.totalTime
  local first = assert(g.transitionPhase)
  local mid,frames = first,1
  assert(first < .20,name.." failed to enter")
  repeat
   frame()
   frames=frames+1
   if g.transitionPhase < .24 then mid=g.transitionPhase end
   assert(D.App.totalTime-start < 1,name.." did not finish")
  until g.transitionPhase >= .24
  assert(mid>first and frames>=3,name.." missed intermediate samples")
  rows[#rows+1]=("%s,%.4f,%.4f,%.4f,%d"):format(name,first,mid,D.App.totalTime-start+first,frames)
 end
 for _=1,24 do frame() end
 transition("chapter select",function()g.uiState.titleConfirm="select" end)
 c:selectChapter("homestead")
 for _=1,24 do frame() end
 for _,id in ipairs({"map","inventory","codex","pause","settings","hud"}) do
  transition(id,function()c.h.ui:setPage(id) end)
 end
 for _,id in ipairs({"restaurant","shop","decor"}) do
  transition(id,function()c:openEstate(id) end)
 end
 transition("return to world",function()c.homeMenu=nil end)
 c:selectChapter("battle")
 for _=1,38 do frame() end
 local t=c.tactics;t:command("guideSkip")
 transition("3D tactical board",function()assert(t:command("fold")) end)
 transition("confirm march",function()t:command("squad",4);assert(t:deployHere(1)) end)
 transition("cancel march",function()assert(t:command("cancel")) end)
 D.Content:save(D.Path(path,"transitions.csv"),table.concat(rows,"\n"))
 c:close()
end
