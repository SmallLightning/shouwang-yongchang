local D = require("Dora")
local V, director = D.Vec3, D.Director
local stage = director.entry.scene
local root = D.Path(D.Content.assetPath, "SmokeAssets", "attachment-probe-v01")
local function newModel(name)
    return assert(D.Model3D(D.Path(root, name .. ".glb")))
end

D.App.devMode = false
D.App.winSize = D.Size(960,720)
director.clearColor = D.Color(0xffe6e0d7)
local camera = D.Camera3D()
director:pushCamera(camera)
camera:lookAt(V(0.05,1.42,5.2),V(0,1.05,0))
D.View.fieldOfView = 29
local light = D.DirectionalLight3D()
light.color, light.intensity = D.Color3(0xffffff),0.94
light.angleX,light.angleY = -42,24
stage:addChild(light)

local actor = newModel("3D-SOL-001")
stage:addChild(actor)
actor.angleY = 180
actor.position = V(0.18,0,0)
local targets = {HandL="hand_left", HandR="hand_right", Chest="chest", Hips="hips"}
local markers = {}
for key, name in pairs(targets) do
    local marker = newModel(name)
    marker.position = V(0,0,-0.14)
    assert(actor:hasNode(key) and actor:attachToNode(key,marker), key .. " could not be attached")
    markers[key] = marker
end
local control = newModel("control")
control.position = V(-0.82,1.12,0.22)
stage:addChild(control)

local function printPosition(label, key, model)
    local p = model:convertToWorldSpace(V(0,0,0))
    print(string.format("[BATTACHVIS] LOC %s %s %.7f %.7f %.7f",label,key,p.x,p.y,p.z))
end

local frames = {{name="FRONT_A",elapsed=0.12},{name="FRONT_B",elapsed=0.37},{name="SIDE_A",elapsed=0.61},{name="SIDE_B",elapsed=0.84}}
local index, pending = 1, false
assert(actor:play("Walk",true) == 1, "unexpected Walk duration")
assert(director:beginGameCapture(), "capture start failed")
director.entry:schedule(function()
    if index > #frames then
        director:endGameCapture()
        print("[BATTACHVIS] DONE")
        D.App:shutdown()
        return true
    end
    local frame = frames[index]
    if pending or actor.elapsed < frame.elapsed then return false end
    pending = true
    actor:pause()
    if index == 3 then camera:lookAt(V(4.9,1.45,0.92),V(0,1.05,0)) end
    printPosition(frame.name,"control",control)
    for key, marker in pairs(markers) do printPosition(frame.name,key,marker) end
    local requestTime = actor.elapsed
    assert(director:captureGameAsync(D.Path(root,frame.name .. ".png"),function(ok,when,size)
        assert(ok, "capture failed: " .. frame.name)
        print(string.format("[BATTACHVIS] FRAME %s %.6f %.6f %dx%d",frame.name,requestTime,when,size.width,size.height))
        actor:resume()
        index = index + 1
        pending = false
    end), "request failed: " .. frame.name)
    return false
end)
