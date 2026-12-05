local D=require("Dora");local V,dr=D.Vec3,D.Director;local root=D.Path(D.Content.assetPath,"SmokeAssets","sol003-waist-v04-stock-final");local scene=dr.entry.scene
D.App.devMode=false;D.App.winSize=D.Size(1080,720);dr.clearColor=D.Color(0xffeae3d7)
local cam=D.Camera3D();dr:pushCamera(cam);local lamp=D.DirectionalLight3D();lamp.color,lamp.intensity=D.Color3(0xfffff2),.88;lamp.angleX,lamp.angleY,lamp.castShadow=-47,29,false;scene:addChild(lamp);scene:addChild(assert(D.Model3D(D.Path(root,"ground.glb"))))
local mode={"BASE","EDGE","SASH","FINAL","OLD_BODY_ID","OLD_ALONE","BODY_ID","ALONE"};local ms={}
for _,k in ipairs(mode) do local m=assert(D.Model3D(D.Path(root,k..".glb")));m.scale=V(16/33.585,16/33.585,16/33.585);m.angleY=180;m.visible=false;scene:addChild(m);ms[k]=m end
local VIEWS={F={0,.570,.46,1.15,36},Q={-31,.68,.45,1.19,36},QR={31,.68,.45,1.19,36},S={90,.56,.45,1.15,36},R={152,.68,.45,1.19,36},FULL={0,.595,.51,1.87,40}}
local S={
 {"STAND","ModerateIdleDraft",.28,{"F","Q","QR","S","R","FULL"}},
 {"WALK_A","Walk",.25,{"F","Q"}},{"WALK_B","Walk",.75,{"F","Q"}},
 {"BEND","DeepBend",.5,{"F","Q","S"}},{"ARM_ENTER","CrossArms",1/12,{"F","Q","S"}},
 {"ARM_RISE","CrossArms",.16,{"F","Q"}},{"ARM_HELD","CrossArms",.50,{"F","Q"}},
 {"ARM_EXIT","CrossArms",11/12,{"F","Q"}}}
local i,j,k,w,busy,freeze,warm,frames=1,1,1,nil,false,nil,32,0;print("[WAIST] VERSION "..D.App.version);assert(dr:beginGameCapture())
dr.entry:schedule(function()
 if busy then return false end
 if warm>0 then warm=warm-1;return false end
 local s=S[i];if not s then dr:endGameCapture();print("[WAIST] DONE "..frames);D.App:shutdown();return true end
 if not freeze then
  if freeze==nil then for _,m in pairs(ms) do assert(m:play(s[2],true)>=s[3]);m.speed=.5 end;freeze=false;return false end
  if ms.BASE.elapsed<s[3]-.0008 then return false end
  freeze=ms.BASE.elapsed;assert(math.abs(freeze-s[3])<.024,"phase drift "..s[1].." "..freeze)
  for _,m in pairs(ms) do assert(math.abs(m.elapsed-freeze)<.00001,"not synchronized");m:pause() end
 end
 local vn=s[4][j];local v=VIEWS[vn];local n=mode[k];local tag=s[1].."_"..vn.."_"..n
 if w==nil then for key,m in pairs(ms) do m.visible=(n==key) end
 local a=math.rad(v[1]);cam:lookAt(V(v[4]*math.sin(a),v[2],v[4]*math.cos(a)),V(0,v[3],0));D.View.fieldOfView=v[5];w=2;return false elseif w>0 then w=w-1;return false end
 busy=true;assert(dr:captureGameAsync(D.Path(root,tag..".png"),function(ok,t,size)
 assert(ok);frames=frames+1;print(string.format("[WAIST] FRAME %s %s %.9f %dx%d",tag,s[2],freeze,size.width,size.height))
 busy=false;w=nil;k=k+1;if k>#mode then k=1;j=j+1 end;if j>#s[4] then j=1;i=i+1;freeze=nil end end));return false
end)
