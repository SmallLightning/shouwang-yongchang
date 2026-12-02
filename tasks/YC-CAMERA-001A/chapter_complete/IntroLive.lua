local D=require("Dora")
return function(c,dir,note)
 local g,h=c.g,c.h;local i={right=0,forward=0,dx=0,dy=0,wheel=0}
 g.story:advanceIntro()
 local records={"index,wall_s,shot,clip,clip_s"};local start=D.App.totalTime;local last=start;local due=0
 while g.story.page~="命名" do
  D.sleep();local now=D.App.totalTime;local dt=math.min(.1,now-last);last=now
  c:tick(dt,i,false)
  if now-start>=due then
   due=now-start+.11;local n=#records
   D.App:saveScreenshot(("%s/live%04d.tga"):format(dir,n))
   records[#records+1]=("%d,%.5f,%s,%s,%.5f"):format(n,now-start,h.dir.active and h.dir.shot[1] or "-",c.avatar.clip,c.avatar.node.elapsed)
  end
  assert(now-start<95,"intro timeline stalled")
 end
 D.Content:save(dir.."/intro.csv",table.concat(records,"\n"))
 local held=false
 for _,line in ipairs(records) do local shot,clip,time=line:match(",(0[78]),(%a+),([%d.]+)$");if shot then assert(clip=="Wake" and tonumber(time)<.12,"actor rose before wake shot");held=true end end
 assert(held,"missing pre-wake samples")
 assert(c.cueCounts.SFX_REWIND_RELEASE and c.cueCounts.SFX_EYES_OPEN,"missing actual GLB F41 or Wake event")
 note("real-time Dora intro reached naming, ACT-R1 Rewind release F41 and Wake eyes open F39 dispatched")
end