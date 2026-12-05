local D=require("Dora")
local V,director=D.Vec3,D.Director
local dir=D.Path(D.Content.assetPath,"SmokeAssets","enm004-step-capture-v45")
local scene=director.entry.scene
local jobs=dofile(D.Path(dir,"render-jobs.lua"))
D.App.devMode=false
D.App.winSize=D.Size(720,540)
director.clearColor=D.Color(0xffeae3d7)
local camera=D.Camera3D()
director:pushCamera(camera)
local light=D.DirectionalLight3D()
light.color,light.intensity=D.Color3(0xfffff2),.88
light.angleX,light.angleY,light.castShadow=-47,29,false
scene:addChild(light)
local planes={}
for _,path in ipairs({"floor.glb","step.glb"}) do
    local p=assert(D.Model3D(D.Path(dir,path)))
    p.visible=true
    scene:addChild(p)
    planes[path]=p
end
local first,second=assert(D.Model3D(D.Path(dir,"character.glb"))),assert(D.Model3D(D.Path(dir,"character.glb")))
local scale=16/33.585
for _,m in ipairs({first,second}) do
    m.scale=V(scale,scale,scale)
    m.angleY=180
    scene:addChild(m)
end
local index, mode, role=1,"warmup",1
local warmup,p,q=0,0,0
assert(director:beginGameCapture())
director.entry:schedule(function()
    if index>#jobs then
        director:endGameCapture()
        print("[CAPTURE] DONE pairs="..#jobs.." Dora="..D.App.version)
        D.App:shutdown()
        return true
    end
    local j=jobs[index]
    if mode=="warmup" then
        warmup=warmup+1
        if warmup==14 then mode="setup" end
    elseif mode=="setup" then
        camera:lookAt(j.eye,j.target)
        D.View.fieldOfView=j.fov
        first.position,second.position=j.oldRoot,j.root
        first.visible,second.visible=true,false
        first:stop()
        second:stop()
        assert(first:play(j.clips[1],false)>j.oldTime)
        assert(second:play(j.clips[2],false)>j.newTime)
        p,q=nil,nil
        mode="wait"
    elseif mode=="wait" then
        if not p and first.elapsed>=j.oldTime-.001 then
            p=first.elapsed
            first:pause()
        end
        if not q and second.elapsed>=j.newTime-.001 then
            q=second.elapsed
            second:pause()
        end
        if p and q then
            print(string.format("[CAPTURE] SYNC %s %.8f %.8f goalOld=%.8f goalNew=%.8f",j.id,p,q,j.oldTime,j.newTime))
            assert(math.abs(q-j.newTime)<.002 and math.abs(p-j.oldTime)<.002,"camera job missed its frame")
            mode="settle"
        end
    elseif mode=="settle" then
        mode="capture"
    elseif mode=="capture" then
        local file=j.id..(role==1 and "_V44.png" or "_V45.png")
        mode="pending"
        assert(director:captureGameAsync(D.Path(dir,"frames",file),function(ok,_,size)
            assert(ok,"Dora capture failed")
            print(string.format("[CAPTURE] FRAME %s %d %.8f %.8f %dx%d",file,j.frame,p,q,size.width,size.height))
            if role==1 then
                role=2
                first.visible,second.visible=false,true
                mode="settle"
            else
                role,index,mode=1,index+1,"setup"
            end
        end))
    end
    return false
end)





