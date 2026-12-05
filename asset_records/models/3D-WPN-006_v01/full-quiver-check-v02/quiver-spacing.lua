local D = require("Dora")
local V, director = D.Vec3,D.Director
local stage = director.entry.scene
local root = D.Path(D.Content.assetPath,"SmokeAssets","quiver-full-v02")
local function loadModel(name) return assert(D.Model3D(D.Path(root,name))) end
local slots=assert(load(D.Content:load(D.Path(root,"slots.lua")),"slots"))()

D.App.devMode=false
D.App.winSize=D.Size(1100,760)
director.clearColor=D.Color(0xffeee8df)
local camera=D.Camera3D()
director:pushCamera(camera)
local lamp=D.DirectionalLight3D()
lamp.color,lamp.intensity=D.Color3(0xfffff5),0.92
lamp.angleX,lamp.angleY=-48,35
stage:addChild(lamp)

local viewScale=16/33.585
local bbToTrial=viewScale/16
local empty,original=loadModel("quiver-empty.glb"),loadModel("quiver-original.glb")
local packed=loadModel("quiver-packed.glb")
assert(packed.materialCount>0)
print(string.format("[BQUIVER] PACKED materials=%d",packed.materialCount))
for _,model in ipairs({empty,original,packed}) do
    stage:addChild(model)
    model.angleY=180
    model.scale=V(viewScale,viewScale,viewScale)
end
local arrows={}
local insertScale=viewScale*slots.scale
for i,xyz in ipairs(slots.before) do
    local model=loadModel("arrow.glb")
    stage:addChild(model)
    model.angleY=180
    model.scale=V(insertScale,insertScale,insertScale)
    model.position=V(-xyz[1]*bbToTrial,xyz[2]*bbToTrial,-xyz[3]*bbToTrial)
    arrows[i]=model
    assert(model.materialCount>0,"arrow model did not load")
end
print("[BQUIVER] BOOT " .. D.App.version)
local modes={
    {name="EMPTY_TOP",mode="empty",top=true},
    {name="ORIGINAL_TOP",mode="original",top=true},
    {name="BASELINE_TOP",mode="before",top=true},
    {name="SPACED_TOP",mode="after",top=true},
    {name="BASELINE_SIDE",mode="before",top=false},
    {name="SPACED_SIDE",mode="after",top=false}, {name="PACKED_TOP",mode="packed",top=true},
}
local index,setup,pending=1,false,false
assert(director:beginGameCapture(),"capture unavailable")
director.entry:schedule(function()
    if index>#modes then
        director:endGameCapture()
        print("[BQUIVER] DONE")
        D.App:shutdown()
        return true
    end
    if pending then return false end
    local view=modes[index]
    if not setup then
        original.visible=view.mode=="original"
        empty.visible=not original.visible and view.mode~="packed"
        packed.visible=view.mode=="packed"

local offsets = view.mode=="after" and slots.after or slots.before
        for i,model in ipairs(arrows) do
            local xyz=offsets[i]
            model.visible=view.mode=="after" or view.mode=="before"
            model.position=V(-xyz[1]*bbToTrial,xyz[2]*bbToTrial,-xyz[3]*bbToTrial)
            if model.visible then
                print(string.format("[BQUIVER] SAMPLE %s %d %.8f %.8f %.8f",view.name,i,model.x,model.y,model.z))
            end
        end

        if view.top then
            camera:lookAt(V(.17,.79,.095),V(0,.322,0))
            D.View.fieldOfView=30
        else
            camera:lookAt(V(.25,.53,.82),V(0,.178,0))
            D.View.fieldOfView=29
        end
        setup=true
        return false
    end
    pending=true
    assert(director:captureGameAsync(D.Path(root,view.name .. ".png"),function(ok,clock,size)
        assert(ok,"capture failed: " .. view.name)
        print(string.format("[BQUIVER] FRAME %s %.6f %dx%d",view.name,clock,size.width,size.height))
        index=index+1
        setup,pending=false,false
    end))
    return false
end)
