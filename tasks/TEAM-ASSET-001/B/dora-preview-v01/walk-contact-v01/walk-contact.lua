local D = require("Dora")
local V, director = D.Vec3, D.Director
local scene = director.entry.scene
local root = D.Path(D.Content.assetPath,"SmokeAssets","walk-contact-v01")

D.App.devMode = false
D.App.winSize = D.Size(1152,648)
director.clearColor = D.Color(0xffe6e0d7)
local camera = D.Camera3D()
director:pushCamera(camera)
camera:lookAt(V(0,0.14,2.8),V(0,0.14,0))
D.View.fieldOfView = 24
local light = D.DirectionalLight3D()
light.color, light.intensity = D.Color3(0xffffff),1
light.angleX,light.angleY = -42,28
scene:addChild(light)

local ground = assert(D.Model3D(D.Path(root,"ground.glb")))
scene:addChild(ground)
assert(math.abs(ground:getWorldBoundsMax().y)<1e-6,"ground top must be y=0")
local ids={"3D-SOL-001","3D-SOL-002","3D-SOL-003","3D-ENM-001"}
local actors={}
local scale=16/33.585
for i,id in ipairs(ids) do
    local actor=assert(D.Model3D(D.Path(root,id .. ".glb")))
    scene:addChild(actor)
    actor.position=V((i-2.5)*0.56,0,0)
    actor.scale=V(scale,scale,scale)
    actor.angleY=140
    actors[i]=actor
end
print("[BWALK] BOOT " .. D.App.version)
for _,actor in ipairs(actors) do
    assert(math.abs(actor:play("Walk",true)-1)<1e-4,"unexpected Walk duration")
end
local captures={{name="EARLY_GROUND",time=.305,ground=true},{name="EARLY_CLEAR",time=.305,ground=false},
    {name="MID_GROUND",time=.495,ground=true},{name="MID_CLEAR",time=.495,ground=false},
    {name="LATE_GROUND",time=.805,ground=true},{name="LATE_CLEAR",time=.805,ground=false}}
local index,pending=1,false
assert(director:beginGameCapture(),"capture unavailable")
director.entry:schedule(function()
    if index>#captures then
        director:endGameCapture()
        print("[BWALK] DONE")
        D.App:shutdown()
        return true
    end
    if pending then return false end
    local capture=captures[index]
    if actors[1].elapsed<capture.time then return false end
    pending=true
    if capture.ground then
        for _,actor in ipairs(actors) do actor:pause() end
    end
    ground.visible=capture.ground
    for i,actor in ipairs(actors) do
        print(string.format("[BWALK] ACTOR %s %s %.6f",capture.name,ids[i],actor.elapsed))
    end
    assert(director:captureGameAsync(D.Path(root,capture.name .. ".png"),function(ok,clock,size)
        assert(ok,"capture failed: "..capture.name)
        print(string.format("[BWALK] FRAME %s %.6f %dx%d",capture.name,clock,size.width,size.height))
        if not capture.ground then
            for _,actor in ipairs(actors) do actor:resume() end
        end
        pending=false
        index=index+1
    end))
    return false
end)
