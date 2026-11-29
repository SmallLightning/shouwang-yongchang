local D=require("Dora")
local function input()return {right=0,forward=0,dx=0,dy=0,wheel=0,drag=false}end
return function(c,dir,note,size)
 local g,h=c.g,c.h
 local i=input()
 local Story=require("story")
 if not size then
  local s=g.story;s:advanceIntro();s:advanceIntro();s:advanceIntro("浮风");s.day=2;s.step=7
  for _,id in ipairs({"merchant","farmer","smith"}) do assert(s:side(id) and not s:side(id)) end
  assert(s.ap==0 and not s:side("boat"))
  for _=7,11 do local n=Story.nodes[s.step];assert(s:act(n[2]) and s:finishTalk() and s.ap==0) end
  assert(s.step==12)
  s.step=13;s.day=3;local before=s:encode(g.map.x,g.map.y)
  assert(s:act("pei") and s:finishTalk())
  local b=s.battle;c:tick(.03,i,false)
  while s.battle do
   if b.phase~="交战" then assert(c.tactics:command("start")) end
   c:tick(.1,i,false)
  end
  assert(c.tactics.report and c.tactics:command("rewind"))
  assert(g.story:encode(g.map.x,g.map.y)==before and g:restore() and g.story.step==13)
  assert(not Story.decode("YC12v1|A|4|3|0|0|0|0||10|10|0|0|0"))
  note("0 AP mainline passed; one-time side rewards; final battle rewind rolled back all counters and persisted briefing")
  return
 end
 g.story:advanceIntro();g.story:advanceIntro();g.story:advanceIntro("踏查")
 assert(c.avatar and c.avatar.node.animationCount==28)
 local function snap(id)
  D.sleep(.06);D.App:saveScreenshot(dir.."/"..id..".tga");D.sleep(.06)
 end
 local record={"id,x,z,height,sim_seconds,walk_h,zoom,eye_y,zone"}
 local frames,dist,elapsed=0,0,0
 local function tick()
  local x,z=g.map.x,g.map.y;c:tick(.035,i,false);elapsed=elapsed+.035;dist=dist+math.sqrt((g.map.x-x)^2+(g.map.y-z)^2)
  if h.dir.active then h.dir:finish("audit continuity");c:finishScene() end
  frames=frames+1;if frames%95==0 then D.sleep() end
 end
 for _,leg in ipairs(require("AuditRoute")) do
  for _,point in ipairs(leg.pts) do
   local stuck=0
   for n=1,2400 do
    local dx,dz=point[1]-g.map.x,point[2]-g.map.y;local len=math.sqrt(dx*dx+dz*dz);if len<.13 then break end
    local y=h.r.yaw;i.right=(dx*math.cos(y)-dz*math.sin(y))/len;i.forward=(-dx*math.sin(y)-dz*math.cos(y))/len
    local d=dist;tick();stuck=dist-d<.001 and stuck+1 or 0
    assert(stuck<35 and n<2400,("blocked %s foot %.3f %.3f target %.2f %.2f"):format(leg.id,g.map.x,g.map.y,point[1],point[2]))
   end
  end
  i=input();for _=1,12 do tick() end
  local zone=g.map:zone();local z=zone and zone.id or "-"
  if leg.id:find("bridge") then assert(g.map:bridgeHeight(g.map.x,g.map.y)>0) else assert(z==leg.id,leg.id.." reached "..z) end
  record[#record+1]=("%s,%.4f,%.4f,%.3f,%.2f,%.2f,%.2f,%.2f,%s"):format(leg.id,g.map.x,g.map.y,g.map.z,elapsed,dist,h.r.dist,h.r.pose[2],z)
  if size[1]==1920 or leg.id=="dock" or leg.id=="main_bridge" then
   snap(leg.id.."-follow")
   local was=h.r:snapshot();h.r.goal.dist=9;h.r.goal.pitch=.70;for _=1,35 do tick() end;snap(leg.id.."-overview");h.r:restore(was)
  end
 end
 D.Content:save(dir.."/walk.csv",table.concat(record,"\n"))
 note(("continuous walk %.2f H, %.2f simulation seconds; buffer %d x %d"):format(dist,elapsed,D.App.bufferSize.width,D.App.bufferSize.height))
 local samples={"frame,ms,draw_calls,triangles"};local last=D.App.totalTime
 for j=1,126 do D.sleep();local t=D.App.totalTime;c:tick(math.min(.1,t-last),input(),false)
  if j>6 then local stats=D.Director.entry.stats;samples[#samples+1]=("%d,%.4f,%d,%d"):format(j,(t-last)*1000,stats.drawCalls,stats.triangles) end;last=t
 end
 D.Content:save(dir.."/perf.csv",table.concat(samples,"\n"));assert(D.App.bufferSize.width==size[1] and D.App.bufferSize.height==size[2],"actual render target differs")
end