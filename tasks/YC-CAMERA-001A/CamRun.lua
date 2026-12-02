local D=require("Dora")
local A=D.App
return function(mode,dir,root)
 local log={};local function note(s) log[#log+1]=s;if dir then D.Content:save(dir.."/trace.log",table.concat(log,"\n")) end end
 local band=({HD={1280,720},FHD={1920,1080},QHD={2560,1440},film={640,360}})[mode]
 if band then
  A.fullScreen=mode=="QHD";if not A.fullScreen then A.winSize=D.Size(band[1],band[2]) end
  local t=A.runningTime+5;repeat D.sleep() until (A.bufferSize.width==band[1] and A.bufferSize.height==band[2]) or A.runningTime>t
  note(("Dora %s client %dx%d buffer %dx%d"):format(A.version,A.winSize.width,A.winSize.height,A.bufferSize.width,A.bufferSize.height))
  assert(A.bufferSize.width==band[1] and A.bufferSize.height==band[2],"unsupported framebuffer")
 end
 local h=require("CamHost").new(note)
 local ok,msg=xpcall(function()
  if mode=="chapter" or mode=="campaignTest" or mode=="continueTest" then error("use CamCampaignRun") end
  if mode=="bridge" then
   local link=require("CamBridge").new(root);local deadline=A.runningTime+45
   D.Content:save(dir.."/ready.txt","ready")
   while A.runningTime<deadline do
    D.sleep(.08);link:poll(h);h:tick(.08,{dx=0,dy=0,drag=false,wheel=0,right=0,forward=0})
    if D.Content:exist(dir.."/complete.txt") then note("browser exercise completed");return end
   end
   error("browser exercise timeout")
  end
  if mode~="play" then require("CamExercise")(mode,dir,h,note);return end
  local K,M=D.Keyboard,D.Mouse;local link=require("CamBridge").new(root);local nextRead=0
  while not h.done do
   D.sleep()
   if A.runningTime>=nextRead then
    nextRead=A.runningTime+.12;if D.Content:exist(D.Path(root,"ui-events.txt")) then link:poll(h) end
   end
   for _,b in ipairs({{"F10","exit"},{"Escape","back"},{"M","map"},{"B","inventory"},{"T","codex"},{"L","codex"},
    {"F","interact"},{"Return","interact"},{"1","interact"},{"F5","movie"},{"F6","observe"},{"R","reset"},{"Space","skip"}}) do
    if K:isKeyDown(b[1]) then h:action(b[2]);break end end
   local function axis(p,n)return (K:isKeyPressed(p) and 1 or 0)-(K:isKeyPressed(n) and 1 or 0)end
   h:tick(A.deltaTime,{run=K:isKeyPressed("LeftShift"),drag=M.rightButtonPressed,dx=M.delta.x,dy=M.delta.y,wheel=M.wheel.y,right=axis("D","A"),forward=axis("W","S")})
  end
 end,debug.traceback)
 h:close();note("unmounted: camera, listener, stage, physics world")
 if not ok then error(msg) end
end