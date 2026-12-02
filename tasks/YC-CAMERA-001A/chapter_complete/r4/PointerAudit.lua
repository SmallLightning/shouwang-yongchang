local D=require("Dora")
return function(dir)
 local A=D.App;A.fullScreen=false;A.winSize=D.Size(1280,720);A.winPosition=D.Vec2(80,80);D.sleep(.6)
 local logs={};local function note(s)logs[#logs+1]=s;D.Content:save(dir.."/pointer.log",table.concat(logs,"\n"))end
 local c=require("CamCampaign").new(note,D.Path(dir,"pointer.sav"))
 local g=c.g;local s=g.story
 s:advanceIntro();s:advanceIntro();s:advanceIntro("测试")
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
  click(1,"行囊 B",function()return c.h.ui.page=="inventory" end)
  click(2,"  返回 [Esc]  ",function()return c.h.ui.page=="hud" end)
  click(3,"暂停 Esc",function()return c.h.ui.page=="pause" end)
  click(4,"游戏设置（五分类）",function()return c.h.ui.page=="settings" end)
  click(5,"声音设置",function()return g.uiState.screen.setTab=="声音设置" end)
  click(6,"  返回 [Esc]  ",function()return c.h.ui.page=="pause" end)
  click(7,"读取最近存档",function()return g.uiState.screen.confirm~=nil end)
  click(8,"取消",function()return g.uiState.screen.confirm==nil end)
  click(9,"继续游戏   [Esc]",function()return c.h.ui.page=="hud" end)
 end,debug.traceback)
 c:close();if not ok then error(err) end
end