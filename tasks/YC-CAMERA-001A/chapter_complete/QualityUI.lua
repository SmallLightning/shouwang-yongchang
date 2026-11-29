local D=require("Dora")
return function(c,dir,note,size)
 local A=D.App;assert(A.bufferSize.width==size[1] and A.bufferSize.height==size[2])
 local s,g,h=c.g.story,c.g,c.h
 local name=string.rep("顾溯川",14)
 s:advanceIntro();s:advanceIntro();s:advanceIntro(name);g:save()
 assert(g:restore() and g.story.name==name);s=g.story
 local neutral={forward=0,right=0,dx=0,dy=0,wheel=0}
 local function frame()D.sleep();c:tick(.02,neutral,true) end
 local function capture(name)
  frame();A:saveScreenshot(dir.."/"..name..".tga")
  for j=1,8 do frame() end
 end
 for _=1,6 do frame() end;capture("hud-long-name")
 for _,page in ipairs({"inventory","map","settings","pause","codex"}) do
  h.ui:setPage(page)
  local x,z,yaw,dist=g.map.x,g.map.y,h.r.goal.yaw,h.r.goal.dist
  for _=1,8 do
   c:tick(.03,{forward=1,right=1,drag=true,dx=45,dy=12,wheel=1,inspect=true},true);D.sleep()
  end
  assert(math.abs(g.map.x-x)+math.abs(g.map.y-z)<.001 and h.r.goal.yaw==yaw and h.r.goal.dist==dist,"world input escaped "..page)
  capture(page);h.ui:setPage("hud");h.ui:flush()
 end
 assert(s:act("boat"));s.last=string.rep("沿着河岸往石桥走，过了桥再问粮仓的位置。",7)
 c.played["交谈"..s.step]=true
 for _=1,6 do frame() end;capture("long-dialogue")
 note("42-codepoint player name survived save/load; map/inventory/settings/pause/codex consumed movement, rotation and wheel; long dialogue fixture shown")
end