local D=require("Dora")
return function(mode,path,root)
 local A=D.App
 local film=mode=="v2Film";local timestamps={"frame,wall_s"};local due=0
 local w=(film or mode=="v2Pointer") and 1280 or mode=="v2QHD" and 2560 or mode=="v2HD" and 1280 or 1920
 A.fullScreen=w==2560
 if not A.fullScreen then A.winSize=D.Size(w,w*9/16) end
 D.sleep(.85)
 local lines={};local function log(m) lines[#lines+1]=m;D.Content:save(path.."/test.log",table.concat(lines,"\n")) end
 local c=require("CamCampaign").new(log,D.Path(path,"test.sav"));local g=c.g
 local function frame(input)
  D.sleep();g.uiState.auditActions={};g.uiState.auditRects={}
  c:tick(D.App.deltaTime,input or {dx=0,dy=0,wheel=0,right=0,forward=0},true)
  if film and A.totalTime>=due then
   due=A.totalTime+.11;local idx=#timestamps;timestamps[idx+1]=("%d,%.6f"):format(idx,A.totalTime)
   A:saveScreenshot(("%s/f%05d.tga"):format(path,idx))
  end
 end
 local function frames(n)for i=1,n do frame() end end
 frames(24);c:selectChapter("chapter3");local s=g.story;s.step=22
 local p=g:target("smith").point;g.map.x,g.map.y=p[1],p[2]
 frame({skip=true,dx=0,dy=0,wheel=0,right=0,forward=0});frames(4);assert(s:act("smith"));frames(3)
 frame({skip=true,dx=0,dy=0,wheel=0,right=0,forward=0});frames(25)
 local advance
 for label,f in pairs(g.uiState.auditActions) do if label:find("继续对话") then advance=f end end
 assert(advance,"smith continue callback")
 if mode=="v2Pointer" then
  local function nativeClick(step,done)
   local rect
   for label,v in pairs(g.uiState.auditRects) do if label:find("继续对话") then rect=v end end
   assert(rect,"dialogue button rect")
   D.Content:save(path.."/pointer-request.txt",("%d,%d,%d"):format(step,(rect[1]+rect[3])//2,(rect[2]+rect[4])//2))
   local deadline=A.totalTime+12
   repeat frame() until done() or A.totalTime>deadline
   assert(done(),"native mouse event timed out")
  end
  nativeClick(1,function()return s.step==23 end);frames(45)
  assert(s.materials>=2);log("PASS native pointer advanced smith/carriage dialogue 22 to 23")
  g.map.x,g.map.y=94.9,48.98;g.map.z=g.map:elevation(g.map.x,g.map.y);frames(30)
  local carter
  for _,action in ipairs(require("FieldActions").options(c)) do if action.key=="carter" then carter=action end end
  assert(carter and carter.perform());frames(25);nativeClick(2,function()return not g.uiState.roadText end)
  assert(s.optional.help_carter);log("PASS carter roadside talk closed by native pointer; single reward")
  c:close();return
 end
 advance();frames(45)
 assert(s.step==23 and s.materials>=2);log("PASS smith dialogue button, materials toast and stage raised")
 require("V2Cases")(c,mode,path,log,frame,frames);if mode=="v2Test" then D.Content:save(D.Path(root,"home-acceptance.sav"),D.Content:load(path.."/home-check.sav")) end;if film then D.Content:save(path.."/frames.csv",table.concat(timestamps,"\n")) end;c:close()
end