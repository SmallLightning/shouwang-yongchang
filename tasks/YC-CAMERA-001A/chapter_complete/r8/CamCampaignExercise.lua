local D=require("Dora");local A=D.App
local Story=require("story")
return function(c,dir,note,record)
 local g,h=c.g,c.h;local i={drag=false,dx=0,dy=0,wheel=0,forward=0,right=0}
 local frames,idx={},0
 local timeline={"frame,simulation_s,page,day,step,shot"};local clock,nextFrame=0,0
 local function capture()
  D.sleep()
  if not h.dir.active then if c.tactics.b then c.tactics:panel() else c.panel() end end
  local number=#timeline
  A:saveScreenshot(("%s/f%04d.tga"):format(dir,number))
  timeline[#timeline+1]=("%d,%.4f,%s,%d,%d,%s"):format(number,clock,g.story.page,g.story.day,g.story.step,h.dir.active and h.dir.shot[1] or "-")
 end
 if record then
  local advance=c.tick
  function c:tick(dt,input,draw)
   advance(self,dt,input,draw);clock=clock+dt
   if clock>=nextFrame then nextFrame=nextFrame+.28;capture() end
  end
 end
 local function shot(name,withUI)
  for _=1,8 do D.sleep();if withUI then if c.tactics.b then c.tactics:panel() else c.panel() end end end
  idx=idx+1;local out=("%03d-%s"):format(idx,name)
  A:saveScreenshot(dir.."/"..out..".tga")
  frames[#frames+1]=("%s,%d,%d,%s,%.3f,%.3f,%s"):format(out,g.story.day,g.story.step,g.story.page,g.map.x,g.map.y,h.dir.active and h.dir.shot[1] or "-")
  D.sleep(.04)
  if record then for _=1,5 do clock=clock+.28;nextFrame=clock+.28;capture() end end
 end
 local function movie()
  local seen={};local x,z,s0=g.map.x,g.map.y,g.story:encode(g.map.x,g.map.y)
  while h.dir.active do
   local q=h.dir.shot
   if not seen[q[1]] and h.dir.elapsed>.65 then
    seen[q[1]]=true;shot("cinema-"..q[1],false)
   end
   i.interact=h.dir.waiting;c:tick(.09,i,false);i.interact=false
  end
  assert(g.map.x==x and g.map.y==z and g.story:encode(g.map.x,g.map.y)==s0,"camera altered chapter state")
 end
 note(("Dora %s actual buffer %dx%d instances %d"):format(A.version,A.bufferSize.width,A.bufferSize.height,g.registry.count))
 shot("title",true);g.story:advanceIntro();c:tick(.025,i,false);assert(h.dir.active);movie()
 assert(g.story.page=="命名");shot("name",true);g.story:advanceIntro("");g:save();assert(g:restore() and g.story.name=="顾溯川")
 local s=g.story;local n=0;local waves=0
 while s.page~="结尾" do
  c:tick(.01,i,false);while c.calendar.active do c:tick(.05,i,false) end
  local step=s.step;assert(g:guide(),"no path "..step)
  local limit=0
  repeat
   c:tick(.025,i,false);if h.dir.active then movie() end
   n=n+1;limit=limit+1;if limit%150==0 then D.sleep() end
   local who,d=g:nearest()
   if who==Story.nodes[step][2] and d<1.15 then g.route=nil;break end
  until not g.route or limit>5500
  local who,d=g:nearest();assert(d<1.65 and who==Story.nodes[step][2],"unreached step "..step)
  note(("day %d step %d %s frames %d foot %.3f,%.3f"):format(s.day,step,who,limit,g.map.x,g.map.y))
  if s.day==1 and s.ap>0 and Story.sides[who] then assert(s:side(who));assert(not s:side(who));g:save() end
  i.interact=true;c:tick(.025,i,false);i.interact=false;assert(s.page=="交谈")
  c:tick(.025,i,false);if h.dir.active then movie() end
  shot("talk-"..step,true);i.interact=true;c:tick(.025,i,false);i.interact=false
  local b=s.battle
  if b then
   while s.battle do
    if b.phase~="交战" then
     local used=b:order(1,(b.units[1].zone or 0)%3+1)
     if not c.tactics.b then c:tick(.001,i,false) end
     assert(c.tactics:command("start"));waves=waves+1;note("wave "..b.wave.."/"..b.waves.." ordered="..tostring(used))
     shot("wave-"..waves,true)
    end
    b:intent(b:threat());c:tick(.05,i,false)
    if g.ticks%60==0 then D.sleep() end
   end
  end
  if c.tactics.report then assert(c.tactics:command("exit")) end
  assert(s.step==step+1)
 end
 assert(s.step==15 and s.day==3 and waves==5)
 shot("ending",true);note(("ending wounded=%d suppliesLost=%d rescued=%d; %d movement ticks; 5 waves played"):format(s.wounded,s.suppliesLost,s.rescued,n))
 c:title();assert(g.story.page=="声明");assert(g:restore() and g.story.page=="结尾" and g.story.step==15);note("title and continue restored chapter ending")
 if record then D.Content:save(dir.."/frames.csv",table.concat(timeline,"\n")) end
 D.Content:save(dir.."/capture.csv","frame,day,step,page,x,z,shot\n"..table.concat(frames,"\n"))
end