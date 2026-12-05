local D=require("Dora")
local V, director=D.Vec3,D.Director
local root=D.Path(D.Content.assetPath,"SmokeAssets","enm004-v01")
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
local s=16/34.65
actor.scale=V(s,s,s)
actor.angleY=180
scene:addChild(actor)
local sole=actor:getWorldBoundsMin().y
assert(math.abs(sole)<1e-5 and actor.materialCount>0, "invalid display source")
print(string.format("[ENM004] BOOT %s sole=%.8f materials=%d",D.App.version,sole,actor.materialCount))
local frames={{"FRONT","Idle",.15,{1.52,1.34,3.5}},{"REAR","Idle",.15,{1.64,1.46,-3.25}},
              {"WALK","Walk",.50,{1.44,1.19,3.36}},{"CUE","Command_Cue_DRAFT",.55,{-1.52,1.28,3.35}}, {"DEEP","DeepBend",.50,{-1.54,1.29,3.46}}, {"DEEP_SIDE","DeepBend",.50,{3.30,1.28,.88}}}
local index,setup,pending=1,false,false
assert(director:beginGameCapture(),"capture unavailable")
director.entry:schedule(function()
    if index>#frames then
        director:endGameCapture()
        print("[ENM004] DONE")
        D.App:shutdown()
        return true
    end
    if pending then return false end
    local frame=frames[index]
    if not setup then
        camera:lookAt(V(table.unpack(frame[4])),V(0,.51,0))
        D.View.fieldOfView=25
        assert(actor:play(frame[2],frame[2]~="Command_Cue_DRAFT")>0,frame[2] .. " unavailable")
        setup=true
        return false
    end
    if actor.elapsed<frame[3] then return false end
    pending=true
    actor:pause()
    local pose=actor.elapsed
    assert(director:captureGameAsync(D.Path(root,frame[1]..".png"),function(ok,clock,size)
        assert(ok,"capture failed")
        print(string.format("[ENM004] FRAME %s %s %.6f %.6f %dx%d",frame[1],frame[2],pose,clock,size.width,size.height))
        index=index+1
        setup,pending=false,false
    end))
    return false
end)
