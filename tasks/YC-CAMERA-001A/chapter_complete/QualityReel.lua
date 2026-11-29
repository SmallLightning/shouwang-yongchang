local D=require("Dora")
-- Posed architectural plates are independent of the uninterrupted walk test.
local sites={
 {"dock",{55,6,70},{50,.5,58},{51,1.50,65.9},{49,.7,63.6}},
 {"market",{72,7,87},{64,.9,76},{65,1.65,82.4},{64,.75,78.6}},
 {"farm",{159,6,108},{151,.2,100},{145,1.7,108},{141.4,.65,106}},
 {"granary",{94,5.8,101},{104,1.2,94},{98.5,1.65,99.3},{101.1,.75,97.1}},
 {"smith",{129,6,58},{123,1.2,50},{125,1.55,55.4},{122.8,.7,53.75}},
 {"ancestral",{123,7,43},{115.4,1.8,30.4},{113.4,1.65,39.5},{111.6,.74,37.6}},
 {"yard",{151,6.2,47},{144,.8,38},{146.1,1.7,46.6},{143.8,.72,44.2}},
 {"main_bridge",{93,7.8,70},{83,.65,61},{86.7,3.4,64.8},{84.1,1.3,61.1}},
 {"second_bridge",{33.6,6.2,74.5},{26.6,.63,66.1},{29.1,2.7,68.7},{26.6,1.0,66.1}},
 {"skiff",{55,3.6,59},{50,.42,54},{51.3,1.34,55.6},{49.9,.40,53.8}},
 {"forge-work",{122,2.0,50.5},{124.25,.78,47.9},{123,1.40,49.4},{124.27,.78,47.95}},
 {"granary-store",{106,1.85,96.3},{108.7,.54,94.0},{107.1,1.16,95.5},{108.6,.47,94.0}},
 {"hall-table",{115,1.83,31.9},{115.3,.86,27.6},{115,1.32,29.9},{114.9,.95,27.6}},
 {"crop-row",{150,1.9,103.1},{150.2,.20,99.8},{149.8,.88,101.25},{150.1,.20,100}},
 {"market-trade",{69,3.3,84},{66.8,.85,79.3},{67.9,1.43,82},{66.85,.75,79.5}},
 {"survey",{40,6.4,96},{31,.8,87},{32.1,1.7,89.4},{30,.75,86.5}}}
return function(c,dir,note)
 local g,h=c.g,c.h;local s=g.story;local A=D.App
 s:advanceIntro();s:advanceIntro();s:advanceIntro("浮风顾溯川")
 local function neutral()return {right=0,forward=0,dx=0,dy=0,wheel=0} end
 local function stage(x,z)
  g.map.x,g.map.y,g.map.z=x,z,g.map:elevation(x,z);g.vx,g.vz=0,0;g.route=nil
  c:tick(.016,neutral(),false)
 end
 local poses={"site,view,eye_x,eye_y,eye_z,at_x,at_y,at_z"}
 for _,p in ipairs(sites) do
  local side=({["crop-row"]=1.6,["granary-store"]=-.75,["hall-table"]=.86,["forge-work"]=-.70,skiff=-1.2})[p[1]] or 0
  stage(p[5][1]+side,p[5][3]+.85)
  if h.dir.active then h.dir:finish("plate");c:finishScene() end
  for _,j in ipairs({2,4}) do
   local v=j==2 and "wide" or "close";local eye,at=p[j],p[j+1]
   h.r:look({eye[1],eye[2],eye[3],at[1],at[2],at[3]});D.sleep(.12)
   A:saveScreenshot(dir.."/"..p[1].."-"..v..".tga");D.sleep(.1)
   poses[#poses+1]=p[1]..","..v..","..table.concat(eye,",")..","..table.concat(at,",")
  end
 end
 D.Content:save(dir.."/plates.csv",table.concat(poses,"\n"))
 local function film(id,update,done)
  local rows={"index,wall_s,shot,hero_clip,yaw,pitch,dist"};local begin=A.totalTime;local last=begin;local due=0
  repeat
   D.sleep();local now=A.totalTime;local dt=math.min(.1,now-last);last=now;local elapsed=now-begin
   local i=neutral();update(i,elapsed,dt);c:tick(dt,i,false)
   if h.dir.active and h.dir.shot[1]=="11" and h.dir.elapsed>.06 then
    local actor=h.s.actors.boatman;local aim=h.r.pose
    assert((aim[4]-actor.x)^2+(aim[6]-actor.z)^2<.05,"reverse shot lost boatman")
   end
   if elapsed>=due then
    due=elapsed+.12;local n=#rows;A:saveScreenshot(("%s/%s%04d.tga"):format(dir,id,n))
    rows[#rows+1]=("%d,%.6f,%s,%s,%.4f,%.4f,%.4f"):format(n,elapsed,h.dir.active and h.dir.shot[1] or "-",c.avatar.clip or "-",h.r.yaw,h.r.pitch,h.r.dist)
   end
   assert(elapsed<60,"reel stalled "..id)
  until done(A.totalTime-begin)
  D.Content:save(dir.."/"..id..".csv",table.concat(rows,"\n"))
 end
 stage(48.02,61.09);c:scene(7,12)
 film("boatman",function(i)i.interact=h.dir.waiting end,function()return not h.dir.active end)
 stage(111.6,37.6);c:scene(14,17)
 film("hall",function()end,function()return not h.dir.active end)
 stage(48.02,61.09)
 film("orbit",function(i,t,dt)
  if t<4 then i.drag=true;i.dx=dt*289;i.dy=dt*37*math.sin(t*1.4);i.wheel=dt*2*math.cos(t*1.4)
  elseif t>5.2 then i.forward=1 end
 end,function(t)return t>10 end)
 note("32 fixed viewpoint plates and three wall-clock Dora sequences; camera/foot placement only for documentary views")
end