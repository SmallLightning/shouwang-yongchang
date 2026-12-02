local D=require("Dora")
local A=D.App
return function(mode,dir,h,note)
 local idle={drag=false,dx=0,dy=0,wheel=0,right=0,forward=0}
 local csv={"i,elapsed_s,frame_ms,draw_calls,triangles,mode,shot"}
 local function tick(i,dt)h:tick(dt or 1/60,i or idle) end
 local function frames(n,i)for _=1,n do tick(i) end end
 local function snap(name)
  D.sleep(.12);local path=dir.."/"..name..".tga";A:saveScreenshot(path);D.sleep(.06)
  note(("%s %s yaw=%.4f pitch=%.4f orbit=%.3f safe=%.3f eye=%.3f,%.3f,%.3f"):format(name,h.r.mode,h.r.yaw,h.r.pitch,h.r.dist,h.r.safeDist or 0,table.unpack(h.r.pose,1,3)))
 end
 local prev=A.runningTime
 local function sample(i)
  local s=D.Director.entry.stats
  csv[#csv+1]=("%d,%.5f,%.4f,%s,%s,%s,%s"):format(i,A.runningTime,(A.runningTime-prev)*1000,tostring(s.drawCalls),tostring(s.triangles),h.r.mode,h.dir.active and h.dir.shot[1] or "-");prev=A.runningTime
 end
 if mode=="film" then
  local grid={"i,time_s,shot"};local start=A.runningTime;local nextShot=0;local i=0
  local phase="orbit";local untilTime=4;local lastTime=A.runningTime
  while phase~="done" do
   D.sleep();if not h.ui.focused then h.ui:focus(true) end;local now=A.runningTime;local t=now-start;local dt=math.min(.1,now-lastTime);lastTime=now
   local input=idle
   if phase=="orbit" then
    input={drag=true,dx=dt*220,dy=0,wheel=0,right=0,forward=0}
    if t>=untilTime then phase="walk";untilTime=t+3.3 end
   elseif phase=="walk" then
    input={drag=false,dx=0,dy=0,wheel=0,right=1,forward=0}
    if t>=untilTime then h:action("movie");phase="movie" end
   elseif phase=="movie" then
    if h.dir.waiting then h:action("interact") end
    if not h.dir.active then h:action("observe");phase="observer";untilTime=t+5 end
   elseif phase=="observer" then
    input={drag=true,dx=dt*150,dy=dt*4,wheel=-dt*1.0,right=.24,forward=.22}
    if t>=untilTime then phase="done" end
   end
   tick(input,dt)
   if t>=nextShot then
    i=i+1;nextShot=t+.19;A:saveScreenshot(("%s/f%04d.tga"):format(dir,i))
    grid[#grid+1]=("%d,%.4f,%s"):format(i,t,h.dir.active and h.dir.shot[1] or phase);sample(i)
   end
  end
  D.sleep(.3);D.Content:save(dir.."/frames.csv",table.concat(grid,"\n"));D.Content:save(dir.."/perf.csv",table.concat(csv,"\n"));return
 end
 local function check(ok,label)note((ok and "PASS " or "FAIL ")..label);assert(ok,label)end
 frames(10);snap("01-dock");prev=A.runningTime;local base=h.r:snapshot();local heading=h.s.hero.heading
 for i=1,120 do tick({drag=true,dx=10,dy=0,wheel=0,right=0,forward=0});D.sleep();sample(i) end
 check(heading==h.s.hero.heading,"orbit over 360 degrees leaves avatar stationary")
 frames(240);local yaw=h.r.yaw;frames(180);check(math.abs(h.r.yaw-yaw)<.001,"stationary orbit held")
 local fx,fz=h.r:axis(0,1);check(math.abs(fx+math.sin(yaw))<.001 and math.abs(fz+math.cos(yaw))<.001,"camera-relative forward")
 h.s.hero.heading=yaw;h.r.inactive=0;h.r:tick(.01,true,0,0,false);check(math.abs(h.r.goal.yaw-yaw)<.001,"recenter delayed")
 for _=1,240 do h.r:tick(1/60,true,0,0,false) end
 check(math.cos(h.r.yaw-h.s.hero.heading)<-.95,"moving-only recenter converges")
 h.ui:setPage("map");local gy=h.r.goal.yaw;frames(8,{drag=true,dx=40,dy=4,wheel=3,right=1,forward=1})
 check(h.r.goal.yaw==gy,"map consumes drag and wheel")
 h.ui:setPage("hud");tick({drag=true,dx=500,dy=0,wheel=4,right=0,forward=0});check(h.r.goal.yaw==gy,"closing-frame input discarded");tick()
 local hero=h.s.hero;hero.x,hero.z=9,-1.18;h.r:restore(base);h.r.goal.yaw=math.pi;h.r.goal.pitch=.11
 frames(120);D.sleep(.15);frames(20);snap("02-door")
 check(h.s:walkable(9,-1.7) and not h.s:walkable(10.8,-1.7),"open doorway and solid side wall")
 for i=1,68 do local z=-1.18-i*.034;assert(h.s:walkable(9,z),"blocked at threshold sample "..i);hero.z=z;tick() end
 h.r.goal.yaw=math.pi*.5;frames(160);local faded=0
 for _,b in ipairs(h.s.blocks) do if b.alpha<.9 then faded=faded+1 end end
 check(h.r.rayHits>0 and h.r.safeDist<h.r.dist-.1 and faded>0,"native rays shorten orbit; local material fades "..faded)
 snap("03-interior")
 if mode=="FHD" then
  local pose=h.r.pose
  h.r:look({hero.x+5.7,2.15,hero.z+.6,hero.x,.65,hero.z})
  snap("material-local-blend")
  for _,b in ipairs(h.s.blocks) do if b.alpha<.99 then
   local mat=b.node:getMaterial(0);mat.alphaMode=0;mat.baseColor=D.Color(0xff000000|b.rgb)
  end end
  snap("material-local-opaque-control")
  for _,b in ipairs(h.s.blocks) do if b.alpha<.99 then
   local mat=b.node:getMaterial(0);mat.alphaMode=2;mat.baseColor=D.Color((math.floor(b.alpha*255)<<24)|b.rgb)
  end end
  h.r:look(pose)
 end
 hero.x,hero.z=-6,2.75;h.r:restore(base);frames(180)
 for _,b in ipairs(h.s.blocks) do assert(b.alpha>.99,"unrecovered material") end
 local px,pz=hero.x,hero.z;local ax,az=h.r:axis(1,0)
 frames(23,{drag=false,dx=0,dy=0,wheel=0,right=1,forward=0})
 check((hero.x-px)*ax+(hero.z-pz)*az>.35,"avatar moved along camera-right")
 hero.x,hero.z=px,pz;h.vx,h.vz=0,0;h.r:restore(base);frames(120)
 h.ui:focus(false);local pos=hero.x;frames(12,{drag=true,dx=10,dy=1,wheel=1,right=1,forward=1})
 check(hero.x==pos,"focus loss blocks movement");h.ui:focus(true);tick()
 local before=h.r:snapshot();h:action("movie");local seen={}
 while h.dir.active do
  local q=h.dir.shot
  if not seen[q[1]] and h.dir.elapsed>.6 then seen[q[1]]=true
   if mode=="FHD" and ({["01"]=1,["05"]=1,["07"]=1,["09"]=1,["12"]=1,["13"]=1,["15"]=1,["16"]=1,["19"]=1})[q[1]] then snap("shot-"..q[1]) end
  end
  if h.dir.waiting then local p=h.r.pose[1];frames(30);check(h.r.pose[1]==p,"dialogue hold");h:action("interact") end
  tick(nil,.08)
 end
 check(h.dir.finishes==1 and h.r.goal.yaw==before.goal.yaw and hero.x==-6,"natural completion restores pose and foot")
 h:action("movie");tick();h:action("skip");check(h.dir.finishes==2 and not h.dir.active,"skip shares cleanup")
 h:action("observe");frames(200);snap("04-observe-mid")
 h.r:input(1150,-120,30);frames(150);snap("05-observe-low")
 h.r:input(-1370,200,-40);for _=1,600 do h.r:tick(.016,false,1,1,false) end
 check(h.r.obsX==181 and h.r.obsZ==16 and h.r.pose[2]<=45,"observer pan and altitude bounded");h.r.obsX,h.r.obsZ=160,0;frames(120);snap("06-observe-high")
 h:action("observe");frames(120);check(h.r.mode=="explore" and h.r.goal.dist==before.goal.dist,"observer exit")
 D.Content:save(dir.."/perf.csv",table.concat(csv,"\n"))
end