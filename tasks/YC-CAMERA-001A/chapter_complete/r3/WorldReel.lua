local D=require("Dora")
local A=D.App
return function(dir,root)
 A.fullScreen=false;A.winSize=D.Size(960,540);D.sleep(.45)
 local log={};local function note(s)log[#log+1]=s;D.Content:save(dir.."/chapter.log",table.concat(log,"\n")) end
 local c=require("CamCampaign").new(note,D.Path(root,"world-film-test.sav"))
 local g,h=c.g,c.h
 local frames={"frame,wall_s,step,category,shot,clip,clip_s,x,z"}
 c.audioTrace={"engine_s,op,id,gain"};local epoch=A.totalTime
 D.Content:save(dir.."/epoch.txt",tostring(epoch))
 local due=0;local frameId=0;local shot="road"
 local function frame(keys)
  D.sleep();local t=A.totalTime-epoch
  local i={dx=0,dy=0,right=0,forward=0,wheel=0}
  for k,v in pairs(keys or {}) do i[k]=v end
  c:tick(math.min(.1,A.deltaTime),i,true)
  if t>=due then
   due=t+.115;frameId=frameId+1;A:saveScreenshot(("%s/f%05d.tga"):format(dir,frameId))
   frames[#frames+1]=("%d,%.5f,%d,%s,-,%s,%.4f,%.3f,%.3f"):format(frameId,t,g.story.step,shot,c.avatar.clip,c.avatar.node.elapsed,g.map.x,g.map.y)
  end
 end
 local function hold(seconds)
  local stop=A.totalTime+seconds;repeat frame() until A.totalTime>=stop
 end
 local function place(x,z)
  assert(g.map:clear(x,z));g.map.x,g.map.y=x,z;g.map.z=g.map:elevation(x,z);g.vx,g.vz=0,0;g.route=nil
 end
 local function walk(x,z)
  local start=A.totalTime
  repeat
   local dx,dz=x-g.map.x,z-g.map.y;local len=(dx*dx+dz*dz)^.5
   if len<.12 then break end
   local yaw=h.r.yaw
   frame({right=(dx*math.cos(yaw)-dz*math.sin(yaw))/len,forward=(-dx*math.sin(yaw)-dz*math.cos(yaw))/len})
   assert(A.totalTime-start<12,"walk blocked")
  until false
 end
 local ok,err=xpcall(function()
  local s=g.story;s:advanceIntro();s:advanceIntro();s:advanceIntro("顾溯川");s.step=3
  place(90.7582,76.21926);hold(1);walk(89.8,76.26);frame({inspect=true});hold(2)
  assert(s.optional.help_sack and s.grain==1)
  shot="farm";place(144,105);hold(1);walk(146.5,105);hold(.8);assert(c.soundZone=="FARMLAND")
  shot="hall";local id="ancestral-main";local b=g.map.byId[id]
  local p=require("registry_data").buildings[id].doorStand
  place(p[1],p[2]);hold(2);assert(g:operate("door"));local x,z=g.map:entry(b,-.8)
  walk(x,z);hold(2);assert(g.inside==id)
  walk(p[1],p[2]);hold(1);assert(not g.inside);assert(g:operate("door"));hold(1.5)
  note("road optional collected once; outside -> hall interior -> outside; open then close")
 end,debug.traceback)
 D.Content:save(dir.."/frames.csv",table.concat(frames,"\n"));D.Content:save(dir.."/mix.csv",table.concat(c.audioTrace,"\n"))
 c:close();if not ok then error(err) end
end