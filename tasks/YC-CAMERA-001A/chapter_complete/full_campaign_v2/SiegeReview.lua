-- Use the ordinary tactical overview to frame the outside of the main gate.
local D=require("Dora")
return function(mode,path)
 local width=assert(({v2SiegeHD=1280,v2SiegeFHD=1920,v2SiegeQHD=2560})[mode])
 D.App.fullScreen=width==2560
 if not D.App.fullScreen then D.App.winSize=D.Size(width,width*9/16) end
 D.sleep(.8)
 local c=require("CamCampaign").new(function() end,D.Path(path,"isolated.sav"))
 local function frame(input)
  D.sleep()
  c:tick(D.App.deltaTime,input or {dx=0,dy=0,right=0,forward=0,wheel=0},true)
 end
 c:selectChapter("chapter4")
 local s=c.g.story;s.step=29;s.day=8;c.calendar.active=false;c.calendarDay=8;c.calendarStory=s
 assert(s:act("uncle") and s:finishTalk());frame()
 local t=c.tactics;local b=t.b;t:command("guideSkip");assert(t:command("start"))
 local l=b.siege.ladder
 b.hero.x,b.hero.z=145.4,25.86
 local function overview()
  b.heroMode=false
  t.tx,t.tz,t.tyaw,t.tpitch,t.tdist=l.x,l.z-.25,-2.12,.43,9.4
 end
 overview()
 while b.clock<4.91 do frame() end
 D.App:saveScreenshot(D.Path(path,"siege-exterior-climb.tga"));frame()
 local count=0
 for _,e in ipairs(b.enemies) do if e.transit=="ladder" and (e.floorY or 0)>.1 then count=count+1 end end
 assert(count>0)
 b.heroMode=true;frame({dx=0,dy=0,right=0,forward=0,wheel=0,interact=true})
 assert(l.toppled and b.siege.fallen>=count);overview()
 while b.clock<l.toppled+.34 do frame() end
 D.App:saveScreenshot(D.Path(path,"siege-exterior-fall.tga"))
 for _=1,4 do frame() end
 D.Content:save(D.Path(path,"gate.log"),("exterior climbers above ground=%d, thrown=%d, gate centerline=24.40595Z, ladder top=%.2fZ"):format(count,b.siege.fallen,l.z))
 c:close()
end