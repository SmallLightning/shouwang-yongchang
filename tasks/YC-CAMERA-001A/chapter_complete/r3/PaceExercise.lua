local D=require("Dora")
local A=D.App
local Story=require("story")
return function(mode,dir,root)
 A.fullScreen=false;A.winSize=mode=="routeHD" and D.Size(1280,720) or D.Size(768,432);D.sleep(.4)
 local log={}
 local function note(v) log[#log+1]=v;D.Content:save(dir.."/chapter.log",table.concat(log,"\n")) end
 local c=require("CamCampaign").new(note,D.Path(root,mode.."-audit.sav"))
 local g,h=c.g,c.h
 c.audioTrace={"engine_s,op,id,gain"}
 D.Content:save(dir.."/epoch.txt",tostring(A.totalTime))
 if mode=="inputLive" then require("ForegroundReview")(c,dir,note);c:close();return end
 if mode=="checks" then require("R2Checks")(c,dir,note);c:close();return end
 local now=function()return A.totalTime end
 local rows={"step,day,target,start_x,start_z,end_x,end_z,distance_H,walking_s,cinema_s,interaction_s,battle_s,wait_s,content_contacts,longest_unmarked_walk_s,repeat_destination"}
 local stamps={"frame,wall_s,step,category,shot,clip,clip_s,x,z"}
 local lens={"wall_s,step,shot,shot_s,duration_s,eye_x,eye_y,eye_z,target_x,target_y,target_z,actor_x,actor_floor,actor_z,clip,clip_s,boatman_x,boatman_z,silent_cue"}
 local contacts={"step,wall_s,event_id,foot_x,foot_z"}
 local nextLens=0
 local neutral={dx=0,dy=0,right=0,forward=0,wheel=0}
 local t0=now();local last=t0;local due=t0;local n=0;local step=0;local metrics;local seen={}
 local function begin(k)
  step=k;metrics={x=g.map.x,z=g.map.y,len=0,walking=0,cinema=0,interaction=0,battle=0,wait=0,contacts=0,gap=0,longest=0}
 end
 local function finish()
  local node=Story.nodes[step] or {1,"intro"};local m=metrics
  rows[#rows+1]=("%d,%d,%s,%.3f,%.3f,%.3f,%.3f,%.3f,%.3f,%.3f,%.3f,%.3f,%.3f,%d,%.3f,%d"):format(step,node[1],node[2],m.x,m.z,g.map.x,g.map.y,m.len,m.walking,m.cinema,m.interaction,m.battle,m.wait,m.contacts,m.longest,seen[node[2]] or 0)
  seen[node[2]]=(seen[node[2]] or 0)+1
  D.Content:save(dir.."/pace.csv",table.concat(rows,"\n"))
 end
 local function frame(cat,keys)
  D.sleep();local t=now();local dt=t-last;last=t
  local x,z=g.map.x,g.map.y;local before=g.roadSignal
  local i={};for k,v in pairs(neutral) do i[k]=v end;for k,v in pairs(keys or {}) do i[k]=v end
  c:tick(math.min(.1,dt),i,false)
  if h.dir.active and t>=nextLens then
   nextLens=t+.12;local q=h.dir.shot;local p=h.r.pose;local a=c.avatar.anchor.position;local b=h.s.actors.boatman
   lens[#lens+1]=("%.4f,%d,%s,%.3f,%.3f,%.4f,%.4f,%.4f,%.4f,%.4f,%.4f,%.4f,%.4f,%.4f,%s,%.4f,%.4f,%.4f,%s"):format(t-t0,step,q[1],h.dir.elapsed,q[5],p[1],p[2],p[3],p[4],p[5],p[6],a.x,a.y,a.z,c.avatar.clip,c.avatar.node.elapsed,b.x,b.z,q[10])
  end
  if g.roadSignal~=before then contacts[#contacts+1]=("%d,%.4f,%s,%.4f,%.4f"):format(step,t-t0,g.roadSignal,g.map.x,g.map.y) end
  local m=metrics;m[cat]=m[cat]+dt
  if cat=="walking" then
   m.len=m.len+math.sqrt((g.map.x-x)^2+(g.map.y-z)^2);m.gap=m.gap+dt;m.longest=math.max(m.gap,m.longest)
   if g.roadSignal~=before or h.dir.active then m.contacts=m.contacts+1;m.gap=0 end
  end
  if mode~="paceTiming" and (mode~="paceOld" and step<=5 or step==0) and t>=due then
   due=t+(step==0 and .12 or .16);n=n+1
   if not h.dir.active then if c.tactics.b then c.tactics:panel() else c.panel() end end
   A:saveScreenshot(("%s/f%05d.tga"):format(dir,n))
   stamps[#stamps+1]=("%d,%.4f,%d,%s,%s,%s,%.4f,%.4f,%.4f"):format(n,t-t0,step,cat,h.dir.active and h.dir.shot[1] or "-",c.avatar.clip or "-",c.avatar.node.elapsed,g.map.x,g.map.y)
  end
  assert(t-t0<1100,"audit timeout "..step)
 end
 local function movie()
  while h.dir.active do frame("cinema",{interact=h.dir.waiting}) end
 end
 local function hold(cat,seconds)
  local untilT=now()+seconds;repeat frame(cat) until now()>=untilT
 end
 begin(0);local s=g.story;s:advanceIntro();frame("cinema");movie()
 assert(s.page=="命名");hold("interaction",1.3);s:advanceIntro("");g:save();finish()
 local waves=0
 while s.page~="结尾" do
  begin(s.step);local node=Story.nodes[step]
  local who,d=g:nearest()
  if who~=node[2] or d>1.15 then
   assert(g:guide(),"missing route "..step);local start=now()
   repeat
    frame("walking");if h.dir.active then movie() end
    who,d=g:nearest()
    assert(now()-start<155,"stalled walk "..step.." "..g.map.x.." "..g.map.y)
   until (who==node[2] and d<1.15) or not g.route
   g.route=nil
  end
  who,d=g:nearest();assert(who==node[2] and d<1.65,"wrong destination "..step.." "..tostring(who).." "..d)
  frame("interaction",{interact=true});assert(s.page=="交谈","talk "..step)
  frame("interaction");movie()
  hold("interaction",math.max(1.5,utf8.len(node[4])/7))
  frame("interaction",{interact=true})
  while s.battle do
   local b=s.battle
   if b.phase~="交战" then
    hold("battle",1.1);b:order(1,(b.units[1].zone or 0)%3+1);assert(b:start());waves=waves+1
   end
   b:intent(b:threat());frame("battle")
  end
  if c.tactics.report then assert(c.tactics:command("exit")) end
  assert(s.step==step+1);finish()
  D.Content:save(dir.."/mix.csv",table.concat(c.audioTrace,"\n"))
  D.Content:save(dir.."/frames.csv",table.concat(stamps,"\n"))
  D.Content:save(dir.."/shots.csv",table.concat(lens,"\n"))
  D.Content:save(dir.."/perception.csv",table.concat(contacts,"\n"))
  if mode=="routeHD" and step==6 then note("HD native route capture reached day two");c:close();return end
  if mode=="filmFinal" and step==1 then
   assert(c.cueCounts.SFX_BODY_STILL and c.cueCounts.SFX_STAND_SETTLED and c.cueCounts.SFX_PALM_BRACE)
   note("final visually reviewed set / native full intro and first dialogue / control restored");c:close();return
  end
 end
 assert(s.step==15 and waves==5)
 c:title();assert(g:restore() and g.story.page=="结尾");note("normal-speed completion 14 steps / 5 waves / no optional errands / ending restored")
 if mode=="paceFinal" then
  assert(c.cueCounts.SFX_STAND_SETTLED and c.cueCounts.SFX_KNEEL_TRANSFER and c.cueCounts.SFX_BODY_STILL,"missing R2 native events")
 end
 c:close()
end
