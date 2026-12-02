local D=require("Dora")
local function empty()return {right=0,forward=0,drag=false,dx=0,dy=0,wheel=0} end
return function(c,dir,note)
 local t=c.tactics;local s=c.g.story;local b=s.battle
 local clock,nextFrame,index=0,0,0
 local film={"frame,time_s,wave,phase,orders,aid,loss"};local perf={"frame,elapsed_s,ms,draw_calls,triangles"}
 local function draw()if t.b then t:panel() end end
 local function tick(dt,input)
  c:tick(dt,input or empty(),false);clock=clock+dt
  if clock>=nextFrame then
   nextFrame=clock+.24;D.sleep();draw();D.sleep();draw()
   index=index+1;D.App:saveScreenshot(("%s/f%04d.tga"):format(dir,index))
   film[#film+1]=("%d,%.4f,%d,%s,%d,%d,%d"):format(index,clock,b.wave,b.phase,b.orders,b.aid,b.loss)
  end
 end
 local function still(name)
  for _=1,5 do D.sleep();draw() end
  D.App:saveScreenshot(dir.."/"..name..".tga");D.sleep(.06);note("capture "..name.." wave="..b.wave.." phase="..b.phase.." eyeHeight="..c.h.r.pose[2])
 end
 local function settle(n)for _=1,n do tick(.05) end end
 tick(.02);settle(12);still("01-deploy")
 assert(t.b==b and c.h.r.mode=="battle" and b.phase=="部署")
 local beforeYaw=t.tyaw;local blocked=empty();blocked.drag=true;blocked.dx=240;blocked.wheel=8
 c.h.ui:setPage("map");tick(.02,blocked);assert(t.tyaw==beforeYaw and t.tdist==82)
 c.h.ui:setPage("hud");tick(.02,blocked);assert(t.tyaw==beforeYaw);tick(.02)
 for i=1,4 do assert(t:command("squad",i) and b.selected==i);settle(4) end
 for i=1,3 do assert(t:command("zone",i));settle(3) end
 local function clickSquad(k)
  local target=t.field.squads[k];local win=D.App.visualSize;local size=D.View.size
  local input=empty();input.mx=target.screenX*win.width/size.width
  input.my=target.screenY*win.height/size.height;input.left=true;tick(.01,input)
  input.left=false;tick(.01,input);assert(b.selected==k,"click did not select projected squad")
 end
 clickSquad(2);assert(t:command("focus"));settle(20);still("02-formation")
 assert(t:command("squad",4) and t:command("zone",1) and t:command("move"));local eta=b.units[4].eta
 assert(eta>0 and b.units[4].zone==4 and t:command("squad",1) and t:command("zone",2) and t:command("move"))
 assert(b.orders==0 and not t:command("move"));t:command("overview");settle(22);still("03-routes")
 assert(b.units[4].eta==eta and t.field.routes[4]);assert(t:command("start") and not t:command("start"))
 tick(.04);assert(b.force[1]==0 and b.units[4].eta>0 and b.units[4].zone==4)
 note(("two orders; reserve ETA %.2f; initial route frozen pre-wave; zone 1 force %.2f while reserve travelling"):format(eta,b.force[1]))
 local arrived=false;local waves=1;local aided=false;local low=false;local mid=false
 while s.battle do
  if b.phase=="间歇" then
   still("interval-"..b.wave);local et=b.units[4].eta;local seconds=b.clock;settle(8)
   assert(b.clock==seconds and b.units[4].eta==et and b.orders==2)
   waves=waves+1;assert(t:command("start"));t:command("overview")
  end
  if b.wave==1 and b.clock>1 and not aided then
   t:command("zone",b:threat());local p=b.pressure[t.zone]
   assert(t:command("aid") and b.pressure[t.zone]<p and not t:command("aid"));aided=true;still("04-aid")
  end
  if b.wave==2 and b.clock>3 and not low then
   t:command("squad",2);t:command("focus");local i=empty();i.wheel=12;tick(.04,i);settle(14);still("05-low");low=true
  end
  if b.wave==3 and b.clock>2 and not mid then
   t:command("squad",1);t:command("focus");local i=empty();i.wheel=-4;tick(.04,i)
   i=empty();i.drag=true;i.dx=40;for _=1,30 do tick(.04,i) end
   settle(15);still("06-mid");mid=true
  end
  tick(.075)
  if not arrived and b.units[4].eta==0 then arrived=true;note("reserve arrived in zone "..b.units[4].zone.." wave "..b.wave) end
  if b.clock<.1 and b.wave==3 then note("third wave running") end
 end
 assert(waves==3 and arrived and aided and t.report and #t.waveRows==3)
 assert(s.step==14 and s.wounded==b.wounded and s.rescued==b.rescued and s.suppliesLost==b.suppliesLost and s.loss==b.loss)
 still("07-report");settle(14)
 local encoded=s:encode(c.g.map.x,c.g.map.y);assert(t:command("exit") and not t:command("exit"));assert(s:encode(c.g.map.x,c.g.map.y)==encoded)
 assert(c.g:restore() and c.g.story.step==14);note(("settlement once, reload step 14: loss=%d wounded=%d supplies=%d rescued=%d aid=%d"):format(b.loss,b.wounded,b.suppliesLost,b.rescued,b.aid))
 D.Content:save(dir.."/film.csv",table.concat(film,"\n"))
 -- Collect consecutive native frame intervals, independent of capture throughput.
 local B=require("battle");c.g.story.battle=B.new(3);c.g.story.page="演练";c:tick(.01,empty(),false)
 t:command("start");local last=D.App.totalTime
 for i=1,151 do c:tick(.016,empty(),false);draw();D.sleep();local now=D.App.totalTime;local stats=D.Director.entry.stats
  if i>1 then perf[#perf+1]=("%d,%.6f,%.4f,%d,%d"):format(i,now,(now-last)*1000,stats.drawCalls,stats.triangles) end;last=now
 end
 local reopened=c.g.story.battle
 local esc=empty();esc.back=true;c:tick(.015,esc,false)
 assert(t.leavePrompt and t.b==reopened);c:tick(.015,empty(),false);c:tick(.015,esc,false);assert(not t.leavePrompt)
 c:tick(.015,esc,false);t.pendingTitle=true;c:tick(.015,empty(),false);assert(not t.b and c.g.story.page=="声明")
 assert(c.g:restore() and c.g.story.step==14 and c.g.story.wounded==b.wounded)
 note("leave observation cancelled; confirmed return to title; previous saved chapter state restored")
 D.Content:save(dir.."/perf.csv",table.concat(perf,"\n"));note("actual buffer "..D.App.bufferSize.width.."x"..D.App.bufferSize.height.." Dora "..D.App.version)
end