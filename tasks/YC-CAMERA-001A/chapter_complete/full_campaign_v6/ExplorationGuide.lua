local D=require("Dora")
local Path=require("VillagePath")
local Guide={}
local budget=.002

function Guide.cancel(c)
 c.g.guideQuery=nil
 c.g.guideBlockedUntil=nil
end

function Guide.request(c,id,point)
 local g=c.g
 if g.story.page~="探索" then return end
 Guide.cancel(c)
 g.route,c.heldRoute=nil,nil
 local query={story=g.story,step=g.story.step,id=id,point=point,home=g.story.optional.atHome}
 query.worker=coroutine.create(function()
  local function slice()
   if D.App.runningTime>=query.deadline then
    query.sliced=true
    coroutine.yield()
   end
  end
  local m=g.map
  for attempt=1,2 do
   local route,found
   if point then
    if m:clear(point[1],point[2]) then route=Path.walkingRoute(m,{point},nil,slice) end
    found=route~=nil
   else
    route,found=g:planGuide(id,slice)
   end
   if not route then return nil,found end
   if not query.sliced then return route,true end
   local nextPoint=route.points[route.i]
   if Path.walkingSegment(m,m.x,m.y,nextPoint[1],nextPoint[2],slice) then return route,true end
  end
  return nil,false
 end)
 g.guideQuery=query
end

function Guide.toggle(c)
 local g=c.g
 if g.guideQuery or g.route or c.heldRoute then
  Guide.cancel(c)
  g.route,c.heldRoute=nil,nil
 else
  Guide.request(c)
 end
end

function Guide.update(c,dx,dz,world)
 local g=c.g
 local q=g.guideQuery
 if not q then return end
 local s=g.story
 if q.story~=s or q.step~=s.step or q.home~=s.optional.atHome
  or s.page~="探索" or dx~=0 or dz~=0 or (g.dashTime or 0)>0 then
  Guide.cancel(c)
  return
 end
 if not world or c.stagePending then return end
 if q.stage and q.stage~=c.worldStage then
  Guide.request(c,q.id,q.point)
  q=g.guideQuery
 end
 q.stage=c.worldStage
 q.deadline=D.App.runningTime+budget
 local ok,route,found=coroutine.resume(q.worker)
 if not ok then
  g.log("GUIDE "..tostring(route))
  g.guideBlockedUntil=D.App.totalTime+2.4
  g.guideQuery=nil
 elseif coroutine.status(q.worker)=="dead" then
  g.route=route
  g.guideQuery=nil
  if not found then g.guideBlockedUntil=D.App.totalTime+2.4 end
 end
end

return Guide
