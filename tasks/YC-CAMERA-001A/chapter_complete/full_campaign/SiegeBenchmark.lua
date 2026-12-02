local D=require("Dora")
local A=D.App
return function(dir)
 A.fullScreen=false;A.winSize=D.Size(1920,1080);D.sleep(.75);assert(A.bufferSize.width==1920 and A.bufferSize.height==1080)
 local q={dx=0,dy=0,right=0,forward=0,wheel=0};local rows={"view,wall_ms,draw_calls,enemies,allies,clock"}
 local logs={};local function note(s)logs[#logs+1]=s;D.Content:save(dir.."/benchmark.log",table.concat(logs,"\n")) end
 local c=require("CamCampaign").new(note,D.Path(dir,"isolated.sav"))
 local function render()
  D.sleep();c.g.uiState.auditRects={};c.g.uiState.auditActions={};c:tick(math.min(.1,A.deltaTime),q,true)
 end
 local ok,err=xpcall(function()
  for i=1,38 do render() end
  for _,view in ipairs({"low","high"}) do
   c:selectChapter("chapter4");local s=c.g.story;s.step=29;s.day=8;c.calendarDay=8
   q.skip=true;render();q.skip=false;assert(s:act("uncle") and s:finishTalk());render()
   local b,t=s.battle,c.tactics
   for w=1,2 do assert(t:command("start"));while b.phase=="交战" do c:tick(.08,q,false) end end
   assert(b.wave==3 and b.phase=="间歇")
   t:command("squad",3);t.tyaw=-1.0;t.tdist=view=="low" and 11 or 51;t.tpitch=view=="low" and .5 or .94
   for n=1,42 do render() end
   assert(t:command("start"));local last=A.totalTime;local n=0
   repeat
    render();local now=A.totalTime;local ms=1000*(now-last);last=now
    local ne,na=0,0;for _,u in ipairs(b.enemies) do if u.hp>0 then ne=ne+1 end end
    for _,u in ipairs(b.allies) do if u.hp>0 then na=na+1 end end
    rows[#rows+1]=("%s,%.5f,%d,%d,%d,%.3f"):format(view,ms,D.Director.entry.stats.drawCalls,ne,na,b.clock);n=n+1
   until b.phase~="交战"
   assert(t.report);note(("%s complete wave samples=%d clock=%.2f"):format(view,n,b.clock))
   assert(t:acceptReport());c:title()
  end
 end,debug.traceback)
 c:close();D.Content:save(dir.."/frametimes.csv",table.concat(rows,"\n"));if not ok then error(err) end
end
