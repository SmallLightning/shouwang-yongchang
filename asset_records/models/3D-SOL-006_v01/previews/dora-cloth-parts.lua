
local D=require("Dora")
local V, director = D.Vec3, D.Director
local root=D.Path(D.Content.assetPath,"SmokeAssets","sol-cloth-parts-v01")
D.App.devMode=false
D.App.winSize=D.Size(850,620)
director.clearColor=D.Color(0xffe9e3d7)
local scene=director.entry.scene
local camera=D.Camera3D()
director:pushCamera(camera)
local light=D.DirectionalLight3D()
light.color,light.intensity=D.Color3(0xfffff2),.96
light.angleX,light.angleY=-49,31
scene:addChild(light)
local cases={
    {"SHOULDER","shoulder_strap.glb",5.8,{1.27,1.11,2.65},180},
    {"OPEN","arm_wrap_open.glb",2.5,{-1.31,.88,-2.72},180},
    {"FOLDED","arm_wrap_folded.glb",6.3,{1.23,1.12,2.77},180},
}
local i,pending,frame,actor=1,false,nil,nil
assert(director:beginGameCapture(),"capture unavailable")
print(string.format("[SOLPARTS] BOOT %s",D.App.version))
director.entry:schedule(function()
    if i>#cases then
        director:endGameCapture()
        print("[SOLPARTS] DONE")
        D.App:shutdown()
        return true
    end
    if pending then return false end
    local row=cases[i]
    if not frame then
        actor=assert(D.Model3D(D.Path(root,row[2])))
        assert(actor.materialCount>0,"asset has no material")
        local s=row[3]
        actor.scale=V(s,s,s)
        actor.angleY=row[5]
        scene:addChild(actor)
        camera:lookAt(V(table.unpack(row[4])),V(0,0,0))
        D.View.fieldOfView=24
        frame=true
        return false
    end
    pending=true
    local count=actor.materialCount
    assert(director:captureGameAsync(D.Path(root,row[1]..".png"),function(ok,clock,size)
        assert(ok,"capture failed")
        print(string.format("[SOLPARTS] FRAME %s %s %d %.6f %dx%d",row[1],row[2],count,clock,size.width,size.height))
        actor:removeFromParent()
        i=i+1
        frame,pending,actor=nil,false,nil
    end))
    return false
end)
