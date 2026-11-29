local D=require("Dora")
return function(mode,dir)
 local w=({dayHD=1280,dayFHD=1920,dayQHD=2560})[mode]
 D.App.fullScreen=w==2560;if not D.App.fullScreen then D.App.winSize=D.Size(w,w*9/16) end
 D.sleep(.6);assert(D.App.bufferSize.width==w)
 local log={};local function note(v)log[#log+1]=v;D.Content:save(dir.."/calendar.log",table.concat(log,"\n")) end
 local c=require("CamCampaign").new(note,D.Path(dir,"check.sav"))
 local function frame(skip)D.sleep();c:tick(math.min(.1,D.App.deltaTime),{right=0,forward=0,wheel=0,dy=0,dx=0,skip=skip},true)end
 local ok,err=xpcall(function()
  local s=c.g.story;s:advanceIntro();frame();frame(true);assert(c.calendar.active and c.calendar.day==1)
  while c.calendar.age<1.85 do frame() end;D.App:saveScreenshot(dir.."/ui-dawn-day-1.tga");frame(true)
  assert(not c.calendar.active and s.page=="命名");s:advanceIntro("")
  for day=2,3 do
   s.day=day;frame();assert(c.calendar.active);local t=D.App.totalTime
   local before={s.step,s.ap,s.grain,c.g.map.x,c.g.map.y}
   while c.calendar.age<.62 do frame() end
   if day==2 then D.App:saveScreenshot(dir.."/ui-day-transition-01.tga") end
   while c.calendar.age<1.88 do frame() end
   D.App:saveScreenshot(dir..(day==2 and "/ui-day-transition-02.tga" or "/ui-dawn-day-3.tga"))
   while c.calendar.active do frame() end
   local seconds=D.App.totalTime-t
   assert(math.abs(seconds-3.05)<.18 and before[1]==s.step and before[2]==s.ap and before[3]==s.grain and before[4]==c.g.map.x and before[5]==c.g.map.y)
   note(("measured day %d %.4f seconds, logic and foot preserved"):format(day,seconds))
  end
 end,debug.traceback);c:close();if not ok then error(err) end
end
