local D=require("Dora")
local A=D.App
return function(dir,wide,capture,proof)
 A.fullScreen=false;A.winSize=D.Size(1920,1080);D.sleep(.6)
 assert(A.bufferSize.width==1920 and A.bufferSize.height==1080)
 local c=require("CamCampaign").new(function()end,dir.."/test.sav")
 local q={right=0,forward=0,dx=0,dy=0,wheel=0}
 local function frame()D.sleep();c:tick(math.min(.1,A.deltaTime),q,true)end
 local rows={"view,wall_ms,draw_calls,enemies,allies,clock,inside_camera_frustum"}
 local ok,err=xpcall(function()
  c:selectChapter("chapter4");local s=c.g.story;s.optional.spotSkip=true;s.step=29;s.day=8
  c.calendar.active=false;c.calendar.root.visible=false;c.calendarDay=8;c.calendarStory=s
  local roster=require("Battalions");roster.init(s)
   for id=1,3 do assert(roster.assign(s,1,id,id,true)) end
   assert(s:act("uncle") and s:finishTalk());for j=1,8 do frame() end
  local t,b=c.tactics,s.battle
  assert(b:order(1,2) and b:order(4,2));b.wave=3
  local p=t.field.pads[2];local v=require("CombatPeople").bearing[2]
  local x,z=p[1]+v[1],p[2]+v[2]
  local eyeX,eyeY,eyeZ=x-v[1]*13,5.4,z-v[2]*13
  local horizontal=13
  if wide then
   local x0,z0,x1,z1=1e4,1e4,-1e4,-1e4
   for _,pad in ipairs(t.field.pads) do x0=math.min(x0,pad[1]);x1=math.max(x1,pad[1]);z0=math.min(z0,pad[2]);z1=math.max(z1,pad[2]) end
   x,z=(x1+x0)/2,(z1+z0)/2;v={0,-1};horizontal=58
   eyeX,eyeY,eyeZ=x,94,z+horizontal
  end
  t.reviewPose={eyeX,eyeY,eyeZ,x,.65,z}
  local dy=.65-eyeY;local length=math.sqrt(horizontal^2+dy^2);local fy=dy/length;local fh=horizontal/length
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
  if proof then
   local w=assert(c.dressing.staticWorld);assert(#w.groups==4)
   A.winSize=D.Size(2560,1440);D.sleep(.65)
   assert(A.bufferSize.width==2560 and A.bufferSize.height==1440)
   for j=1,15 do frame() end -- update HUD and weather to the actual QHD viewport
   local function snap(key)
    for j=1,5 do D.sleep() end
    A:saveScreenshot(dir.."/"..key..".tga");D.sleep(.12)
   end
   w:originals(true);snap("overview-source")
   w:originals(false);snap("overview-batched")
   local stats=D.Director.entry.stats
   local lines={"metric,value"}
   for _,k in ipairs({"drawCalls","triangles","collectMicros","sortMicros","submitMicros","uploadBytes"}) do
    lines[#lines+1]=k..","..tostring(stats[k])
   end
   t.field.root.visible=false -- Isolate static pixels from the separate troop LOD.
   t.lod:set(false);snap("fixed-low-mode");t.lod:set(true);snap("fixed-high-mode")
   t.field.root.visible=true
   local market=c.g:target("merchant").point
   for _,distance in ipairs({45,55.9,56.1,50,48.9}) do
    local far=distance==56.1 or distance==50
    t.reviewPose={market[1],.65+.8*distance,market[2]+.6*distance,market[1],.65,market[2]}
    frame();assert(t.lod.active==far)
    for _,group in ipairs(w.groups) do
     assert(group.mesh.visible and group.intact)
     for _,n in ipairs(group.nodes) do assert(not n.visible) end
    end
    lines[#lines+1]=("range_%g_%s,4"):format(distance,far and "far" or "near")
   end
   t.reviewPose={market[1]+4,7,market[2]+12,market[1],.65,market[2]}
   for j=1,10 do frame() end
   w:originals(true);snap("near-source");w:originals(false);snap("near-batched")
   local item=c.g.registry.items["ancestral-main_floor"]
   local collision=c.g.map:clear(item.node.x,item.node.z)
   local oldPath=item.path
   assert(c.g.registry:replace("ancestral-main_floor",oldPath)==oldPath)
   assert(item.node.visible and not w.byId["ancestral-main_floor"].mesh.visible)
   assert(c.g.map:clear(item.node.x,item.node.z)==collision)
   lines[#lines+1]="rebind_fallback,1"
   D.Content:save(dir.."/stats.csv",table.concat(lines,"\n"))
   return
  end
  local start=A.totalTime;local last=start;local qualifying=0;local captured=0;local peakProjected=0
  repeat
   frame();local now=A.totalTime;local ms=1000*(now-last);last=now
   local e,ev=count(b.enemies);local a,av=count(b.allies)
   assert(t.simScale==1 and (wide or not t.lod.active))
   rows[#rows+1]=("%s,%.5f,%d,%d,%d,%.3f,%d"):format(wide and "dense-high" or "dense-low",ms,D.Director.entry.stats.drawCalls,e,a,b.clock,av+ev)
   if e+a>=100 and av+ev>=65 then qualifying=qualifying+1 end
   if capture then
    captured=captured+1;peakProjected=math.max(peakProjected,av+ev)
    A:saveScreenshot(("%s/f%05d.tga"):format(dir,captured));D.sleep()
   end
   if #rows==120 then A:saveScreenshot(dir.."/dense-fhd.tga") end
  until capture and captured>=120 or not capture and A.totalTime-start>=15
  if capture then D.Content:save(dir.."/crowd.txt",("120 native frames; projected peak %d"):format(peakProjected)) end
  assert(qualifying>=(capture and 60 or 240),"insufficient native near-camera samples: "..qualifying)
  D.Content:save(dir.."/run.log","PASS 1x FHD near camera; three battalions garrison the flank. Frames with >=100 alive and >=65 projected: "..qualifying)
 end,debug.traceback)
 D.Content:save(dir.."/frametimes.csv",table.concat(rows,"\n"));c:close();assert(ok,err)
end
