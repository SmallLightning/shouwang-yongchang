local D=require("Dora")
local A=D.App
return function(dir)
 A.fullScreen=false;A.winSize=D.Size(1920,1080);D.sleep(.6)
 assert(A.bufferSize.width==1920 and A.bufferSize.height==1080)
 local c=require("CamCampaign").new(function()end,dir.."/test.sav")
 local q={right=0,forward=0,dx=0,dy=0,wheel=0}
 local function frame()D.sleep();c:tick(math.min(.1,A.deltaTime),q,true)end
 local rows={"view,wall_ms,draw_calls,enemies,allies,clock,inside_camera_frustum"}
 local ok,err=xpcall(function()
  c:selectChapter("chapter4");local s=c.g.story;s.optional.spotSkip=true;s.step=29;s.day=8
  c.calendar.active=false;c.calendar.root.visible=false;c.calendarDay=8;c.calendarStory=s
  assert(s:act("uncle") and s:finishTalk());for j=1,8 do frame() end
  local t,b=c.tactics,s.battle
  assert(b:order(1,2) and b:order(4,2));b.wave=3
  local p=t.field.pads[2];local v=require("CombatPeople").bearing[2]
  local x,z=p[1]+v[1],p[2]+v[2]
  local eyeX,eyeY,eyeZ=x-v[1]*13,5.4,z-v[2]*13
  t.reviewPose={eyeX,eyeY,eyeZ,x,.65,z}
  local dy=.65-eyeY;local length=math.sqrt(13^2+dy^2);local fy=dy/length;local fh=13/length
  local tangent=math.tan(math.rad(D.View.fieldOfView/2))
  local function count(list)
   local n,visible=0,0
   for _,a in ipairs(list) do if a.hp>0 then
    n=n+1
    local dx,dz=a.x-eyeX,a.z-eyeZ;local y=(a.floorY or 0)+.5-eyeY
    local ahead=dx*v[1]+dz*v[2];local depth=ahead*fh+y*fy
    if depth>0 and math.abs(dx*v[2]-dz*v[1])<depth*tangent*16/9
     and math.abs(y*fh-ahead*fy)<depth*tangent then visible=visible+1 end
   end end
   return n,visible
  end
  assert(t:command("start"));for j=1,50 do frame() end
  local start=A.totalTime;local last=start;local qualifying=0
  repeat
   frame();local now=A.totalTime;local ms=1000*(now-last);last=now
   local e,ev=count(b.enemies);local a,av=count(b.allies)
   assert(t.simScale==1 and not t.lod.active)
   rows[#rows+1]=("dense-low,%.5f,%d,%d,%d,%.3f,%d"):format(ms,D.Director.entry.stats.drawCalls,e,a,b.clock,av+ev)
   if e+a>=100 and av+ev>=65 then qualifying=qualifying+1 end
   if #rows==120 then A:saveScreenshot(dir.."/dense-fhd.tga") end
  until A.totalTime-start>=15
  assert(qualifying>=240,"insufficient native near-camera samples: "..qualifying)
  D.Content:save(dir.."/run.log","PASS 1x FHD near camera; three battalions garrison the flank. Frames with >=100 alive and >=65 projected: "..qualifying)
 end,debug.traceback)
 D.Content:save(dir.."/frametimes.csv",table.concat(rows,"\n"));c:close();assert(ok,err)
end
