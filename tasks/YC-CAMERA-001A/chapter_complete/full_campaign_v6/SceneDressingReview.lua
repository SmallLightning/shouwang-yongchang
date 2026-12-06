-- Benchmarks use the live V6 scene installer and leave its other content enabled.
return function(out,probeOnly)
local D=require("Dora")
local A=D.App
local evidence={}
local rows={"scene,stage,frame,wall_ms,draw_calls,triangles,actors,projected,clock,x,z"}
local input={right=0,forward=0,dx=0,dy=0,wheel=0}
local start={47.10,57.46}
local views={
 {"dock",{47.85,2.52,65.92,51.2,.65,62.36},50.28,63.44},
 {"market",{73.65,5.8,85.7,66.6,.34,80.4},68.11,76.55},
 {"lanes",{63.8,3.1,70.8,57.0,.35,65.9},59.12,65.78},
 {"hall",{108.3,6.8,40.65,115.2,.85,31.65},112.4,36.5},
}
local function record(line)
 evidence[#evidence+1]=line
 print(line)
 if out then D.Content:save(out.."/checks.txt",table.concat(evidence,"\n")) end
end
local function merge(name)
 D.Content:save(out.."/"..name..".csv",table.concat(rows,"\n"))
end
local function shot(name)
 if not out then return end
 A:saveScreenshot(out.."/"..name..".tga")
 D.sleep(.22)
end
local function tick(c,dt)
 c:tick(dt,input,true)
 D.sleep()
end
local function resetMap(c,x,z)
 local g=c.g
 g.map.x,g.map.y=x,z
 g.map.z=g.map:elevation(x,z)
 g.vx,g.vz=0,0
 g.route,c.heldRoute=nil,nil
 local rig=c.h.r
 rig.followX,rig.followZ,rig.safeDist,rig.blendFrom=nil,nil,nil,nil
end
local function setupExplore(c)
 c:selectChapter("chapter1")
 local g,s=c.g,c.g.story
 s.page="探索";s.step=2;s.day=1;s.name="顾溯川";s.optional.spotSkip=true
 g.uiState.titleConfirm=nil;g.root.visible=true;c.h.s.root.visible=false;c.played.bridge=true
 c.calendar.active=false;c.calendar.root.visible=false;c.calendarDay=1;c.calendarStory=s
 resetMap(c,table.unpack(start))
 local rig=c.h.r
 rig.yaw,rig.goal.yaw=2.94,2.94
 rig.pitch,rig.goal.pitch=.39,.39
 for _=1,20 do tick(c,1/60) end
end
local function signature(g)
 local snapshots={}
 for _,p in ipairs({start,{47.30,59.62},{48.25,63.80},{56.47,66.05},{59.77,69.75},
                      {65.52,73.44},{67.96,76.35},{70.04,71.02},{77.25,70.05},{52.20,53.18}}) do
  local x,z=table.unpack(p)
  snapshots[#snapshots+1]=("%.5f,%s,%s"):format(g.map:elevation(x,z),
   tostring(g.map:waterAt(x,z)),tostring(g.map:clear(x,z)))
 end
 local route,found=g:planGuide("merchant")
 assert(found and route and #route.points>0,"guide query from the dock")
 for _,p in ipairs(route.points) do snapshots[#snapshots+1]=("%.5f,%.5f"):format(p[1],p[2]) end
 return table.concat(snapshots,";")
end
local function sampleStats(scene,enabled,frame,actors,projected,clock,x,z)
 local stats=D.Director.entry.stats
 local wall=A.deltaTime*1000
 rows[#rows+1]=("%s,%s,%d,%.5f,%d,%d,%d,%d,%.4f,%.3f,%.3f"):format(scene,
  enabled and "dressed" or "base",frame,wall,stats.drawCalls,stats.triangles or 0,
  actors or 0,projected or 0,clock or 0,x or 0,z or 0)
 return wall,stats.drawCalls
end
local function result(label,elapsed,sumDraws)
 local n=#elapsed;local total=0
 for _,ms in ipairs(elapsed) do total=total+ms end
 table.sort(elapsed)
 record(("%s %d frames %.2f FPS P95 %.2f ms %.2f draws"):format(label,n,
  n*1000/total,elapsed[math.ceil(n*.95)],sumDraws/n))
end
local function explorePass(c,stage,enabled)
 setupExplore(c);stage:set(enabled)
 local g=c.g
 assert(g:guide("merchant"))
 local target=g:target("merchant").point
 local elapsed,total,arrived={},0,false
 local rig=c.h.r
 for i=1,1600 do
  rig.goal.yaw=2.94+math.sin(i*.019)*.57+math.sin(i*.009)*.26
  tick(c,1/60)
  local ms,draws=sampleStats("explore",enabled,i,nil,nil,nil,g.map.x,g.map.y)
  elapsed[#elapsed+1]=ms;total=total+draws
  if not g.route then arrived=true;break end
 end
 assert(arrived,("dock route still active at %.2f/%.2f"):format(g.map.x,g.map.y))
 local distance=((g.map.x-target[1])^2+(g.map.y-target[2])^2)^.5
 assert(distance<1.26,"dock-to-market route must reach the merchant")
 assert(g:interact() and g.story.page=="交谈","merchant interaction")
 assert(g:interact() and g.story.step==3,"merchant dialogue completion")
 result("explore "..(enabled and "dressed" or "base"),elapsed,total)
 record(("explore arrival %.3f/%.3f; %d route frames; story step %d"):format(g.map.x,g.map.y,#elapsed,g.story.step))
 return g.map.x,g.map.y,#elapsed
end

local function visibleShots(c,rich)
 setupExplore(c)
 D.Director.ui.visible=false
 for _,view in ipairs(views) do
  local name,cam,x,z=table.unpack(view)
  resetMap(c,x,z)
  for _,enabled in ipairs({false,true}) do
   rich:set(enabled)
   for _=1,44 do
    c:tick(1/60,input,true)
    c.h.r:look(cam)
    D.View.fieldOfView=46
    rich:update(D.Vec3(cam[1],cam[2],cam[3]),false)
    D.sleep()
   end
   shot(name..(enabled and "-dressed" or "-base"))
  end
 end
 D.Director.ui.visible=true
end

local probes=require("scene_dressing.probes")
local function marchLines()
 local lines={}
 for _,matrix in ipairs({require("march"),require("FortMarch")}) do
  for _,origins in ipairs(matrix) do
   for _,route in ipairs(origins) do
    for j,a in ipairs(route.points) do
     local b=route.points[j+1] or a
     lines[#lines+1]={a[1],a[2],b[1],b[2]}
    end
   end
  end
 end
 return lines
end

local function distanceSquared(line,x,z)
 local ax,az,bx,bz=table.unpack(line)
 local dx,dz=bx-ax,bz-az
 local denom=dx*dx+dz*dz
 local t=denom>0 and math.max(0,math.min(1,((x-ax)*dx+(z-az)*dz)/denom)) or 0
 return (x-ax-t*dx)^2+(z-az-t*dz)^2
end

local function dialogueClearance(c)
 local checks=0
 for _,case in ipairs({{1,"boat","boatman"},{2,"merchant","vendor"},{5,"pei","pei"}}) do
  setupExplore(c)
  local step,who,key=table.unpack(case)
  local g=c.g
  g.story.step=step
  local actor=assert(c.dressing.actors[key]).root
  local function available(x,z)
   return g.map:clear(x,z,g.map:elevation(x,z)) and not g.map:waterAt(x,z)
  end
  local positions={}
  for _,d in ipairs({{1.22,0},{-1.22,0},{0,1.22},{0,-1.22}}) do
   local x,z=actor.x+d[1],actor.z+d[2]
   if available(x,z) then positions[#positions+1]={x,z} end
  end
  assert(#positions>0,"missing dialogue approach "..who)
  assert(g.story:act(who))
  for _,point in ipairs(positions) do
   resetMap(c,table.unpack(point))
   local camera=assert(c:contactPose(step==1),"missing dialogue camera "..who)
   for _,focus in ipairs({{actor.x,actor.y+.86,actor.z},{g.map.x,g.map.z+.88,g.map.y}}) do
    local dx,dz=focus[1]-camera[1],focus[3]-camera[3]
    local denom=dx*dx+dz*dz
    for _,r in ipairs(probes) do
     local _,kind,x,y,z,radius,height=table.unpack(r)
     if kind~="lily" then
      local t=denom>0 and ((x-camera[1])*dx+(z-camera[3])*dz)/denom or -1
      if t>=0 and t<=1 then
       local heightAt=camera[2]+t*(focus[2]-camera[2])
       local distance=(x-camera[1]-t*dx)^2+(z-camera[3]-t*dz)^2
       assert(heightAt>=y+height+.045 or heightAt<=y-.045 or distance>(radius+.07)^2,
           ("%s camera occluded by %s at %.2f,%.2f"):format(who,kind,x,z))
      end
     end
    end
    checks=checks+1
   end
  end
 end
 record(("%d actor/hero sightlines clear in native boatman, merchant and Wang Pei dialogue cameras"):format(checks))
end

local function audit(c)
 local lines=marchLines()
 local rejects={"zone,key,x,z,reason"}
 local doorCount=0
 for _,chapter in ipairs({"chapter1","chapter4"}) do
  if chapter=="chapter1" then setupExplore(c) else
   c:selectChapter(chapter)
   c.calendar.active=false;c.calendar.root.visible=false;c.calendarDay=c.g.story.day
   c.calendarStory=c.g.story
   for _=1,30 do tick(c,1/60) end
  end
  local g=c.g
  local map=g.map
  for _,row in ipairs(probes) do
   local zone,key,x,y,z,r=table.unpack(row)
   local error
   for _,line in ipairs(lines) do
    if distanceSquared(line,x,z)<(r+1.14)^2 then error="march";break end
   end
   for _,door in pairs(g.doorwork.byId) do
    if (x-door.x)^2+(z-door.z)^2<(r+door.cornerRadius+.14)^2 then error="door-sweep";break end
   end
   for _,offset in ipairs({{0,0},{r,0},{-r,0},{0,r},{0,-r},{r*.707,r*.707},{-r*.707,-r*.707}}) do
    local ax,az=x+offset[1],z+offset[2]
    if key=="lily" then
     if not map:waterAt(ax,az) then error="water-shelf";break end
    else
     local foot=map:elevation(ax,az)
     if math.abs(foot-y)>.032 then error="ground-height";break end
     if map:waterAt(ax,az) or not map:clear(ax,az,foot) then error="map-clear";break end
    end
   end
   if error then rejects[#rejects+1]=("%s,%s,%.5f,%.5f,%s:%s"):format(zone,key,x,z,chapter,error) end
  end
 end
 setupExplore(c)
 local g=c.g
 for _,id in ipairs({"north-house-01","market-row-01","ancestral-main","granary-main"}) do
  local door=assert(g.doorwork.byId[id],id)
  g.doorwork:reset({})
  assert(g.doorwork:request(id,false))
  for _=1,40 do g.doorwork:update(1/60) end
  assert(door.phase>.999,id.." did not open")
  assert(not g.doorwork:request(id,false))
  for _=1,40 do g.doorwork:update(1/60) end
  assert(door.phase<.001,id.." did not close")
  doorCount=doorCount+1
 end
 D.Content:save(out.."/placement-rejects.csv",table.concat(rejects,"\n"))
 dialogueClearance(c)
 record(("%d placements, two world phases, %d march segments, %d real door cycles, %d rejects"):format(
  #probes,#lines,doorCount,#rejects-1))
 return #rejects-1
end

local function battlePose(t,view)
 local p=t.field.pads[2]
 local v=require("CombatPeople").bearing[2]
 local x,z=p[1]+v[1],p[2]+v[2]
 if view=="near" then
  return {x-v[1]*13,5.4,z-v[2]*13,x,.65,z}
 end
 if view=="facing" then
  local a=math.rad(315)
  return {x+16*math.sin(a),6,z+16*math.cos(a),x,.65,z}
 end
 local minx,minz,maxx,maxz=1e4,1e4,-1e4,-1e4
 for _,pad in ipairs(t.field.pads) do
  minx,maxx=math.min(minx,pad[1]),math.max(maxx,pad[1])
  minz,maxz=math.min(minz,pad[2]),math.max(maxz,pad[2])
 end
 x,z=(minx+maxx)/2,(minz+maxz)/2
 return {x,94,z+58,x,.65,z}
end
local function setupBattle(c,view)
 c:selectChapter("chapter4")
 local s=c.g.story
 s.optional.spotSkip=true;s.step=29;s.day=8
 c.calendar.active=false;c.calendar.root.visible=false;c.calendarDay=8;c.calendarStory=s
 local roster=require("Battalions")
 roster.init(s)
 for id=1,3 do assert(roster.assign(s,1,id,id,true)) end
 assert(s:act("uncle") and s:finishTalk())
 for _=1,8 do tick(c,1/60) end
 local t,b=c.tactics,s.battle
 assert(b:order(1,2) and b:order(4,2))
 b.wave=3
 t.reviewPose=battlePose(t,view)
 assert(t:command("start"))
 return t,b
end
local function density(b,p)
 local dx,dy,dz=p[4]-p[1],p[5]-p[2],p[6]-p[3]
 local l=math.sqrt(dx*dx+dy*dy+dz*dz)
 local fx,fy,fz=dx/l,dy/l,dz/l
 local run=math.sqrt(fx*fx+fz*fz)
 local rx,rz=-fz/run,fx/run
 local ux,uz=-fy*fx/run,-fy*fz/run
 local half=math.tan(math.rad(D.View.fieldOfView)*.5)
 local total,visible=0,0
 for _,army in ipairs({b.enemies,b.allies}) do
  for _,a in ipairs(army) do
   if a.hp>0 then
    total=total+1
    local x,y,z=a.x-p[1],(a.floorY or 0)+.5-p[2],a.z-p[3]
    local depth=x*fx+y*fy+z*fz
    if depth>0 and math.abs(x*rx+z*rz)<depth*half*16/9
     and math.abs(x*ux+y*run+z*uz)<depth*half then visible=visible+1 end
   end
  end
 end
 return total,visible
end
local function battlePass(c,stage,enabled,view)
 math.randomseed(155603)
 local wide=view=="high"
 stage:set(enabled)
 local t,b=setupBattle(c,view)
 local elapsed,draws,actors,projected,qualifying={},0,0,0,0
 local modeName="battle-"..view
 local label=modeName.."-"..(enabled and "dressed" or "base")
 for _=1,110 do tick(c,1/60) end
 for i=1,390 do
  tick(c,1/60)
  assert(t.simScale==1 and t.lod.active==wide,"unmatched combat camera")
  local n,m=density(b,t.reviewPose)
  actors=math.max(actors,n);projected=math.max(projected,m)
  if n>=100 and m>=65 then qualifying=qualifying+1 end
  local ms,d=sampleStats(modeName,enabled,i,n,m,b.clock)
  elapsed[#elapsed+1]=ms;draws=draws+d
 end
 if view~="facing" then
  assert(qualifying>=195,
         ("%s did not sustain dense combat: %d dense frames; %d alive; %d projected"):format(modeName,qualifying,actors,projected))
 end
 result(label,elapsed,draws)
 record(("%s peak %d alive %d projected; %d dense frames"):format(label,actors,projected,qualifying))
 shot(label)
end

A.fullScreen=false;A.winSize=D.Size(1920,1080)
D.sleep(.57)
assert(A.bufferSize.width==1920 and A.bufferSize.height==1080,"expected FHD render buffer")
local c=require("CamCampaign").new(function() end,out.."/dressing-test.sav")
local rich=c.v6Scene.rich
assert(#rich.batches==8,"missing scene dressing batch")
local ok,why=xpcall(function()
 record(("Dora %s %dx%d; %d regions"):format(A.version,A.bufferSize.width,A.bufferSize.height,#rich.batches))
 local rejects=audit(c)
 if probeOnly then
  record("PASS placement audit recorded")
  return
 end
 assert(rejects==0,"see placement-rejects.csv")
 setupExplore(c)
 rich:set(false)
 local route=signature(c.g)
 rich:set(true)
 assert(route==signature(c.g),"base path changed")
 for _,enabled in ipairs({false,true}) do explorePass(c,rich,enabled) end
 merge("frametimes")
 visibleShots(c,rich)
 for _,view in ipairs({"near","facing","high"}) do
  for _,enabled in ipairs({false,true}) do
   battlePass(c,rich,enabled,view)
   merge("frametimes")
  end
 end
 record("PASS native scene dressing evidence")
end,debug.traceback)
c:close()
if not ok then record(why);error(why) end
end
