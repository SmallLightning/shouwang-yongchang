local D=require("Dora")
local V, director=D.Vec3,D.Director
local root=D.Path(D.Content.assetPath,"SmokeAssets","enm003-stop-v01")
local scene=director.entry.scene
D.App.devMode=false
D.App.winSize=D.Size(900,760)
director.clearColor=D.Color(0xffe9e3d7)
local camera=D.Camera3D()
director:pushCamera(camera)
local light=D.DirectionalLight3D()
light.color,light.intensity=D.Color3(0xfffff2),0.96
light.angleX,light.angleY=-49,31
scene:addChild(light)
scene:addChild(assert(D.Model3D(D.Path(root,"ground.glb"))))
local actor=assert(D.Model3D(D.Path(root,"character.glb")))
local s=16/33.585
actor.scale=V(s,s,s)
actor.angleY=180
scene:addChild(actor)
local sole=actor:getWorldBoundsMin().y
assert(math.abs(sole)<1e-5 and actor.materialCount>0, "invalid display source")
print(string.format("[ENM003] BOOT %s sole=%.8f materials=%d",D.App.version,sole,actor.materialCount))
local frames={{"FRONT","Idle",.15,{1.52,1.34,3.5}},{"REAR","Idle",.15,{1.64,1.46,-3.25}},
              {"WALK","Walk",.50,{1.44,1.19,3.36}},{"STOP_BRAKE","Walk_Stop_DRAFT",.28,{1.61,1.23,3.51}}, {"STOP_SETTLED","Walk_Stop_DRAFT",.79,{1.61,1.23,3.51}}, {"STOP_END","Walk_Stop_DRAFT",.86,{1.61,1.23,3.51}}, {"FIT","Idle",.02,{-1.60,1.49,3.31}}}
local index,setup,pending=1,false,false
assert(director:beginGameCapture(),"capture unavailable")
director.entry:schedule(function()
    if index>#frames then
        director:endGameCapture()
        print("[ENM003] DONE")
        D.App:shutdown()
        return true
    end
    if pending then return false end
    local frame=frames[index]
    if not setup then
        if frame[1]=="FIT" then
            local cloth=assert(D.Model3D(D.Path(root,"right_shoulder_cloth.glb")))
            assert(cloth.materialCount>0,"static shoulder cloth has no material")
            cloth.scale=V(s,s,s)
            cloth.angleY=180
            scene:addChild(cloth)
            print("[ENM003] SHOULDER static scene node loaded")
        end

        camera:lookAt(V(table.unpack(frame[4])),V(0,.51,0))
        D.View.fieldOfView=25
        actor:stop()
        local duration=actor:play(frame[2],frame[2]~="Walk_Stop_DRAFT")
        assert(duration>0 and actor.playing==true,frame[2] .. " unavailable")
        if frame[2]=="Walk_Stop_DRAFT" then assert(math.abs(duration-.86)<.001) end
        setup=true
        return false
    end
    if frame[1]=="STOP_END" then
        if actor.playing then return false end
        print(string.format("[ENM003] STOP_COMPLETED t=%.6f playing=%s",actor.elapsed,tostring(actor.playing)))
    elseif actor.elapsed<frame[3] then
        return false
    end
    pending=true
    actor:pause()
    local pose=actor.elapsed
    assert(director:captureGameAsync(D.Path(root,frame[1]..".png"),function(ok,clock,size)
        assert(ok,"capture failed")
        print(string.format("[ENM003] FRAME %s %s %.6f %.6f %dx%d",frame[1],frame[2],pose,clock,size.width,size.height))
        index=index+1
        setup,pending=false,false
    end))
    return false
end)
