local D=require("Dora")
return function(c,dir,note)
 local A,K,M=D.App,D.Keyboard,D.Mouse
 local s,g,h=c.g.story,c.g,c.h
 s:advanceIntro();s:advanceIntro();s:advanceIntro("镜头复验")
 g.map.x,g.map.y=77.24727,70.05123;g.map.z=g.map:elevation(g.map.x,g.map.y);h.r.yaw=math.pi/2;h.r.goal.yaw=h.r.yaw;g.angle=-math.pi/2
 local samples={"wall,dx,dy,wheel,walking,running,yaw,pitch,distance,inactive,foot_x,foot_z,clip"}
 D.Content:save(dir.."/ready.txt","foreground rehearsal")
 local start=A.totalTime;local nextShot=start
 while A.totalTime-start<15 do
  D.sleep()
  local moving=K:isKeyPressed("W");local running=K:isKeyPressed("LShift")
  local i={right=0,forward=moving and 1 or 0,dx=M.delta.x,dy=M.delta.y,drag=M.rightButtonPressed,wheel=M.wheel.y,run=running}
  c:tick(math.min(.1,A.deltaTime),i,false)
  samples[#samples+1]=("%.5f,%.1f,%.1f,%.2f,%s,%s,%.4f,%.4f,%.4f,%.4f,%.4f,%.4f,%s"):format(A.totalTime-start,i.dx,i.dy,i.wheel,tostring(moving),tostring(running),h.r.yaw,h.r.pitch,h.r.dist,h.r.inactive,g.map.x,g.map.y,c.avatar.clip)
  if A.totalTime>=nextShot then nextShot=A.totalTime+.5;A:saveScreenshot(("%s/eye-%04d.tga"):format(dir,math.floor((A.totalTime-start)*10))) end
 end
 D.Content:save(dir.."/input.csv",table.concat(samples,"\n"));note("actual Dora keyboard/mouse input sampled; verify with foreground driver log")
end