local D=require("Dora")
return function(dir)
 D.App.fullScreen=false;D.App.winSize=D.Size(1280,720);D.sleep(.5)
 local c=require("CamCampaign").new(print,D.Path(dir,"angle.sav"));local g=c.g;local s=g.story
 s:advanceIntro();s:advanceIntro();s:advanceIntro("")
 local p=g:target("boat").point;g.map.x,g.map.y=p[1]+.42,p[2];g.map.z=g.map:elevation(g.map.x,g.map.y)
 assert(g:interact());c.lastStory=s;c.played["交谈1"]=true
 local a=c.h.s.actors.boatman;local x,z=(a.x+g.map.x)/2,(a.z+g.map.y)/2
 for n,eye in ipairs({{1.5,1.12,2.0},{-.7,1.07,2.4},{-1.7,1.03,1.9},{1.8,1.05,1.0},{1.4,1.13,-1.4},{.7,1.15,2.1}}) do
  for i=1,22 do D.sleep();c:tick(D.App.deltaTime,{dx=0,dy=0,wheel=0,right=0,forward=0},true);c.h.r:look({x+eye[1],eye[2],z+eye[3],x,.66,z}) end
  D.App:saveScreenshot(dir.."/angle"..n..".tga");D.sleep(.12)
 end
 c:close()
end