local D=require("Dora")
return function(dir)
 local A,V=D.App,D.Vec3;A.winSize=D.Size(680,650);A.fpsLimited=true;A.targetFPS=60
 local root=D.Node3D();D.Director.entry:addChild(root);D.Director.clearColor=D.Color(0xffd8d9cd)
 local light=D.DirectionalLight3D();light.intensity=1.55;light.angles=V(-40,145,0);root:addChild(light)
 local cam=D.Camera3D("rig_review");D.Director:pushCamera(cam);D.View.fieldOfView=25;D.View.nearPlaneDistance=.025
 local n=assert(D.Model3D("hero.glb"));root:addChild(n);n.scale=V(.413054415,.413054415,.413054415);n.angleY=180;n.position=V(0,.039501042,0)
 assert(n.animationCount==38);local standalone=assert(D.Model3D("sword.glb"));standalone.visible=false;standalone:removeFromParent();local lines={"Dora "..A.version,"clips "..n.animationCount}
 local clips={{"idle_sword",.43},{"heavy_break",.90},{"water_walk",.23},{"sheath_sword",.89},{"run_sword",.15},{"slash_1",.42},{"slash_2",.42},{"slash_3",.46},{"dodge_jade",.30},{"sheath_sword",1.45}}
 for i,s in ipairs(clips) do
  local dur=n:play(s[1],false);assert(dur>0);D.sleep(s[2]);n:pause()
  for j=1,(i<=4 and 2 or 1) do
   local eye=j==1 and V(-.58,.99,2.82) or V(2.54,1.29,.89);cam:lookAt(eye,V(0,.46,0),V(0,1,0));D.sleep(.08)
   local f=dir.."/"..i.."-"..j..".tga";A:saveScreenshot(f);for k=1,100 do D.sleep();if D.Content:exist(f) then break end end;assert(D.Content:exist(f))
  end
  lines[#lines+1]=s[1].." "..dur
 end
  n:play("idle_sword",true);D.View.vsync=false;for j=1,45 do D.sleep() end
 local times={};local calls=0;local tris=0;local before=A.totalTime
 for j=1,300 do D.sleep();local now=A.totalTime;times[j]=(now-before)*1000;before=now;calls=calls+D.Director.entry.stats.drawCalls;tris=tris+D.Director.entry.stats.triangles end
 table.sort(times);local sum=0;for _,v in ipairs(times) do sum=sum+v end
 lines[#lines+1]=string.format("solo fps %.2f p95ms %.3f draws %.2f tris %.0f size %dx%d cap 60",300000/sum,times[285],calls/300,tris/300,A.bufferSize.width,A.bufferSize.height)
 D.Content:save(dir.."/playback.log",table.concat(lines,"\n"))
end

