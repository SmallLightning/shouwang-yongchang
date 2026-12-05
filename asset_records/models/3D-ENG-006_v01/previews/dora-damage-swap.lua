
local D=require("Dora")
local V, director=D.Vec3,D.Director
local root=D.Path(D.Content.assetPath,"SmokeAssets","eng006-visual-swap-v01")
D.App.devMode=false
D.App.winSize=D.Size(960,720)
director.clearColor=D.Color(0xffe9e3d7)
local scene=director.entry.scene
local camera=D.Camera3D()
director:pushCamera(camera)
local light=D.DirectionalLight3D()
light.color,light.intensity=D.Color3(0xfffff2),.92
light.angleX,light.angleY=-49,31
scene:addChild(light)
local shots={
    {"SHIELD_INTACT","shield_intact.glb","shield",true},
    {"SHIELD_DAMAGED","shield_damaged.glb","shield",false},
    {"FLAGS_INTACT","flags_intact.glb","flags",true},
    {"FLAGS_DAMAGED","flags_damaged.glb","flags",false},
    {"SHIELD_FRAGMENT","shield_fragment.glb","fragment",true},
}
local baseline={}
local i,ready,waiting,actor=1,false,false,nil
print(string.format("[ENG006] BOOT %s",D.App.version))
assert(director:beginGameCapture(),"capture unavailable")
director.entry:schedule(function()
    if i>#shots then
        director:endGameCapture()
        print("[ENG006] DONE")
        D.App:shutdown()
        return true
    end
    if waiting then return false end
    local row=shots[i]
    if not ready then
        actor=assert(D.Model3D(D.Path(root,row[2])))
        assert(actor.materialCount>0 and not actor.isPlaying)
        actor.angleY=180
        scene:addChild(actor)
        local low,high=actor:getWorldBoundsMin(),actor:getWorldBoundsMax()
        local lowHigh={low.x,low.y,low.z,high.x,high.y,high.z}
        if row[4] then baseline[row[3]]=lowHigh end
        local b=assert(baseline[row[3]])
        local maxError=0
        for axis=1,6 do maxError=math.max(maxError,math.abs(lowHigh[axis]-b[axis])) end
        assert(maxError<0.00001,row[3].." substitute extents changed")
        local x,y,z=(b[4]+b[1])/2,(b[5]+b[2])/2,(b[6]+b[3])/2
        local s=math.max(b[4]-b[1],b[5]-b[2],b[6]-b[3])
        if row[3]=="fragment" then
            camera:lookAt(V(x+s*1.45,y+s,z+s*2.8),V(x,y,z))
        else
            camera:lookAt(V(x+s*.21,y+s*.18,z+s*3.1),V(x,y,z))
        end
        D.View.fieldOfView=25
        print(string.format("[ENG006] LOAD %s %.7f %.7f %.7f %.7f %.7f %.7f max_error=%.9f materials=%d",
            row[1],low.x,low.y,low.z,high.x,high.y,high.z,maxError,actor.materialCount))
        ready=true
        return false
    end
    waiting=true
    assert(director:captureGameAsync(D.Path(root,row[1]..".png"),function(ok,clock,size)
        assert(ok,"capture failed")
        print(string.format("[ENG006] FRAME %s %.6f %dx%d",row[1],clock,size.width,size.height))
        actor:removeFromParent()
        i=i+1
        ready,waiting,actor=false,false,nil
    end))
    return false
end)
