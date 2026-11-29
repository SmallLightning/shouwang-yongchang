local D=require("Dora")
return function(dir,root)
 local A=D.App;local log={};local function note(s)log[#log+1]=s;D.Content:save(dir.."/ending.log",table.concat(log,"\n")) end
 A.fullScreen=false;D.sleep(.22);A.winSize=D.Size(1920,1080);D.sleep(.9)
 local c=require("CamCampaign").new(note,D.Path(root,"journey-test.sav"))
 local ok,err=xpcall(function()
  local g=c.g;assert(g:restore());local s=g.story
  assert(s.step==33 and s.page=="结尾" and s.kills>0 and s.rescued>0 and not s.optional.directEntry and s.optional.folk)
  for _,w in ipairs({1920,2560}) do
   if w==2560 then A.fullScreen=true else A.fullScreen=false;D.sleep(.2);A.winSize=D.Size(1920,1080) end;D.sleep(.9)
   note(("requested %d actual %dx%d"):format(w,A.bufferSize.width,A.bufferSize.height))
   assert(A.bufferSize.width==w and A.bufferSize.height==w*9/16)
   for i=1,45 do D.sleep();c:tick(A.deltaTime,{dx=0,dy=0,wheel=0,right=0,forward=0},true) end
   A:saveScreenshot(dir.."/chronicle-"..w..".tga");D.sleep(.4)
  end
  note(("full journey ending readback kills=%d rescued=%d materials=%d culture=%s"):format(s.kills,s.rescued,s.materials,tostring(s.optional.folk)))
 end,debug.traceback)
 c:close();if not ok then error(err) end
end
