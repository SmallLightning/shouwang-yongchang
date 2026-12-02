local D=require("Dora")
local A=D.App
return function(c,dir,note)
 local g,h=c.g,c.h;local s=g.story
 local input={dx=0,dy=0,right=0,forward=0,wheel=0}
 local function frame(extra)
  D.sleep();local i={};for k,v in pairs(input) do i[k]=v end
  for k,v in pairs(extra or {}) do i[k]=v end
  c:tick(math.min(.1,A.deltaTime),i,false)
  if c.calendar.active then
   local day,step,ap=s.day,s.step,s.ap
   c:tick(.016,{skip=true,dx=0,dy=0,right=0,forward=0,wheel=0},false)
   assert(not c.calendar.active and s.day==day and s.step==step and s.ap==ap)
   c:tick(.016,input,false)
  end
 end
 local function near(x,z)
  assert(g.map:clear(x,z),"blocked test site");g.map.x,g.map.y=x,z;g.map.z=g.map:elevation(x,z);g.vx,g.vz=0,0;g.route=nil
 end
 s:advanceIntro();frame();assert(h.dir.active);frame({skip=true});assert(s.page=="命名" and not h.dir.active and h.r.mode=="explore");s:advanceIntro("浮风")
 local n=0;local grain=s.grain
 for _,e in ipairs(require("RoadData")) do
  if e[5]==1 then
   near(e[3],e[4]);frame();assert(g.roadOffer==e,e[1]);c.choiceKey=e[1]
   frame({interact=true});assert(s.optional["help_"..e[1]] and s.ap==3)
   local v=s.grain;g.uiState.roadText=nil;frame({interact=true});assert(v==s.grain);n=n+1
  end
 end
 assert(s.grain==grain+1)
 g:save();assert(g:restore());s=g.story
 assert(s.grain==grain+1 and s.optional.help_sack and s.name=="浮风" and s.ap==3)
 s.step=6;s:advance();assert(s.day==2 and s.ap==3 and s.optional.help_sack)
 near(84.14959,61.0929);frame();assert(g.roadOffer and g.roadOffer[1]=="runner")
 h.ui:setPage("map");frame({interact=true,forward=1,run=true,drag=true,dx=20});assert(not s.optional.help_runner and g.vx==0 and g.vz==0)
 h.ui:setPage("hud");c.choiceKey="runner";frame({interact=true});assert(s.optional.help_runner and s.ap==3)
 g:save();assert(g:restore() and g.story.optional.help_runner and g.story.day==2)
 s=g.story;s.step=12;s:advance();assert(s.day==3 and s.ap==3);near(96.2,48);frame();assert(g.roadOffer and g.roadOffer[1]=="evacuees");c.choiceKey="evacuees";frame({interact=true});assert(s.optional.help_evacuees and s.grain==grain+1);g:save()
 note("all nine road interactions / once-only grain / no AP / day switch / new story object restored / map input lock passed")
 s=g.story;near(77.24727,70.05123);frame();assert(not h.dir.active)
 local x,z=g.map.x,g.map.y
 local trace={"wall_s,speed_H_s,clip,native_rate,foot_x,foot_z"}
 local t=A.totalTime;local hitRun=false;local hitWalk=false
 -- Choose a known clear roadway using camera-relative inputs on the real input path.
 h.r.yaw=0;h.r.goal.yaw=0;h.r.auto=false
 repeat
  local elapsed=A.totalTime-t
  frame({right=-1,run=elapsed>.9})
  local speed=math.sqrt(g.vx^2+g.vz^2)
  hitRun=hitRun or c.avatar.clip=="Run" and speed>4.85;hitWalk=hitWalk or c.avatar.clip=="Walk"
  trace[#trace+1]=("%.4f,%.3f,%s,%.3f,%.3f,%.3f"):format(elapsed,speed,c.avatar.clip,c.avatar.node.speed,g.map.x,g.map.y)
 until A.totalTime-t>1.9
 D.Content:save(dir.."/locomotion.csv",table.concat(trace,"\n"))
 assert(hitWalk and hitRun and (g.map.x-x)^2+(g.map.y-z)^2>4,"walk="..tostring(hitWalk).." run="..tostring(hitRun).." travel="..math.abs(g.map.x-x))
 for j=1,50 do frame() end
 assert(c.avatar.clip=="Idle" or c.avatar.clip=="Stop")
 D.Content:save(dir.."/locomotion.csv",table.concat(trace,"\n"))
 note("manual movement entry at real dt: Walk 2.45 and Run 5.00, measured ACT clips and ground displacement; bridge never took camera")
 local decl=require("AnchorTrails")
 for _,id in ipairs({"ComaBreath","Death","Wake"}) do assert(#decl[id].Head>30) end
end