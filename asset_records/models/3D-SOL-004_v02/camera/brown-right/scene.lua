local D=require("Dora")
local V,dr=D.Vec3,D.Director
local root=D.Path(D.Content.assetPath,"SmokeAssets","sol004-v02-lock-brown-right")
local scene=dr.entry.scene
D.App.devMode=false;D.App.winSize=D.Size(1080,720);dr.clearColor=D.Color(0xffeae3d7)
local cam=D.Camera3D();dr:pushCamera(cam);D.View.fieldOfView=40
local lamp=D.DirectionalLight3D();lamp.color,lamp.intensity=D.Color3(0xfffff2),.88
lamp.angleX,lamp.angleY,lamp.castShadow=-47,29,false;scene:addChild(lamp);local fill=D.DirectionalLight3D();fill.color,fill.intensity=D.Color3(0xfff7ec),.36;fill.angleX,fill.angleY,fill.castShadow=-39,150,false;scene:addChild(fill)
scene:addChild(assert(D.Model3D(D.Path(root,"ground.glb"))))
local actors={}
for _,k in ipairs({"BASE","NEW"}) do local m=assert(D.Model3D(D.Path(root,k..".glb")));m.scale=V(16/33.585,16/33.585,16/33.585);m.angleY=180;m.visible=false;scene:addChild(m);actors[k]=m end
local stages={{"IDLE","Idle",.25},{"WALK","Walk",.26},{"RAISE","RaiseHand",.49},{"ARM_ENTER","CrossArms",.08},{"CROSS","CrossArms",.49},{"BEND","DeepBend",.49}}
local views={{"FRONT",0,.783,.690,.83,40},{"THREEQ",-34,.98,.703,.89,40},{"OTHERQ",36,.97,.697,.87,40},{"REAR",180,.895,.697,.92,40},{"SIDE",90,.925,.694,.91,40},{"HIGH",-34,1.55,.69,.84,40},{"REARHIGH",146,1.50,.68,.87,40},{"FAR",-34,15,.34,(15-.34)/math.tan(math.rad(56)),52},{"FARREAR",146,15,.34,(15-.34)/math.tan(math.rad(56)),52}}
local i,j,k,settle,busy,frozen=1,1,1,nil,false,nil
assert(dr:beginGameCapture())
dr.entry:schedule(function()
 if busy then return false end
 local s=stages[i]
 if not s then dr:endGameCapture();print("[ACTION] DONE 108");D.App:shutdown();return true end
 if frozen==nil then for _,m in pairs(actors) do local len=m:play(s[2],true);assert(len>=s[3],s[2]) end;frozen=false;return false end
 if frozen==false then if actors.BASE.elapsed<s[3] then return false end;assert(math.abs(actors.BASE.elapsed-actors.NEW.elapsed)<.0001);actors.BASE:pause();actors.NEW:pause();frozen=actors.BASE.elapsed end
 local v=views[j];local n=({"BASE","NEW"})[k];local name=s[1].."_"..v[1].."_"..n
 if settle==nil then for key,m in pairs(actors) do m.visible=key==n end;local a=math.rad(v[2]);cam:lookAt(V(v[5]*math.sin(a),v[3],v[5]*math.cos(a)),V(0,v[4],0));D.View.fieldOfView=v[6];settle=2;return false elseif settle>0 then settle=settle-1;return false end
 busy=true;assert(dr:captureGameAsync(D.Path(root,name..".png"),function(ok,t,size)
 assert(ok);print(string.format("[ACTION] FRAME %s %s %.9f %dx%d",name,s[2],frozen,size.width,size.height));busy=false;settle=nil;k=k+1;if k>2 then k=1;j=j+1 end;if j>#views then j=1;i=i+1;frozen=nil end end))
 return false
end)