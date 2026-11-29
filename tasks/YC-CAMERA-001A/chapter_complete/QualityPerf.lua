local D=require("Dora")
local Battle=require("battle")
return function(c,dir,note,size)
 local A=D.App
 assert(A.bufferSize.width==size[1] and A.bufferSize.height==size[2],"buffer mismatch")
 local rows={"view,frame,wall_ms,draw_calls,triangles,visible_enemy,defenders,wave,sim_clock"}
 local input={right=0,forward=0,dx=0,dy=0,wheel=0}
 local t=c.tactics
 for _,wave in ipairs({1,3}) do
 for _,view in ipairs({"low","middle","high"}) do
  local b=Battle.new(3)
  c.g.story.battle=b;c.g.story.page="演练"
  c:tick(.016,input,false)
  for w=1,wave-1 do
   assert(t:command("start"))
   while b.phase=="交战" do c:tick(.075,input,false) end
  end
  assert(t:command("start") and b.wave==wave)
  local p=t.field.pads[b:threat()]
  t.tx,t.tz=p[1],p[2];t.tdist=view=="low" and 9 or 32;t.tpitch=view=="low" and .44 or .72
  if view=="high" then t:command("overview") end
  for j=1,60 do c:tick(.024,input,true);D.sleep() end
  local last=A.runningTime
  for j=1,120 do
   c:tick(.018,input,true);D.sleep()
   local now=A.runningTime;local st=D.Director.entry.stats;local visible,men=0,0
   for _,s in ipairs(t.field.zones) do for _,enemy in ipairs(s.hostile) do if enemy.visible then visible=visible+1 end end end
   for _,u in ipairs(b.units) do men=men+u.count end
   rows[#rows+1]=("%s,%d,%.4f,%d,%d,%d,%d,%d,%.4f"):format(view,j,(now-last)*1000,st.drawCalls,st.triangles,visible,men,b.wave,b.clock);last=now
  end
  c:tick(.018,input,true);A:saveScreenshot(dir.."/"..(wave==1 and "opening-" or "")..view..".tga")
  for j=1,8 do D.sleep();c:tick(.018,input,true) end
  note(("wave %d %s %dx%d camera %s"):format(wave,view,size[1],size[2],table.concat(c.h.r.pose,",")))
  t:finish();c.g.story.battle=nil
 end
 end
 D.Content:save(dir.."/perf.csv",table.concat(rows,"\n"))
end