local D=require("Dora")
return function(dir)
 local A=D.App;A.fullScreen=false;A.winSize=D.Size(1280,720);A.winPosition=D.Vec2(80,80);D.sleep(.6)
 local logs={};local function note(s)logs[#logs+1]=s;D.Content:save(dir.."/pointer.log",table.concat(logs,"\n"))end
 local c=require("CamCampaign").new(note,D.Path(dir,"pointer.sav"))
 local g=c.g;local s=g.story
 local original=g.savePath;D.Content:save(original,"R5 practice isolation sentinel")
 local function frame()
  D.sleep();g.uiState.auditRects={};c:tick(A.deltaTime,{dx=0,dy=0,right=0,forward=0,wheel=0},true)
 end
 local function click(step,label,done)
  local layoutReady=A.totalTime+.45;repeat frame() until A.totalTime>=layoutReady
  local limit=A.totalTime+5;local rect
  repeat frame();rect=g.uiState.auditRects[label] until rect or A.totalTime>=limit
  assert(rect,label);D.Content:save(dir.."/pointer-request.txt",("%d,%d,%d"):format(step,math.floor((rect[1]+rect[3])*.5),math.floor((rect[2]+rect[4])*.5)))
  limit=A.totalTime+9;repeat frame() until done() or A.totalTime>=limit
  assert(done(),"native button timed out "..label);note("native click "..label)
 end
 local ok,err=xpcall(function()
  click(1,"退出游戏",function()return g.uiState.titleConfirm=="quit" end)
  click(2,"返回",function()return g.uiState.titleConfirm==nil end)
  click(3,"开始新章",function()return g.uiState.titleConfirm=="intro" end)
  click(4,"返回",function()return g.uiState.titleConfirm==nil end)
  click(5,"战场演练",function()return c.tactics.b~=nil end)
  click(6,"侧翼  ·  6 人驻防",function()return c.tactics.zone==2 end)
  click(7,"调动所选队伍 [G]",function()return c.tactics.b.units[1].eta>0 end)
  click(8,"开始本波 [Enter]",function()return c.tactics.b.phase=="交战" end)
  click(9,"V 切换视角",function()return c.tactics.b.heroMode end)
  assert(D.Content:load(original)=="R5 practice isolation sentinel")
  c:title();assert(g.savePath==original)
  note("practice preserved chapter slot and restored title")
 end,debug.traceback)
 c:close();if not ok then error(err) end
end