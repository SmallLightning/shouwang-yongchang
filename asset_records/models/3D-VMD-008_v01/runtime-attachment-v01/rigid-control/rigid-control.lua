local D = require("Dora")
local V, director = D.Vec3, D.Director
local stage = director.entry.scene
local root = D.Path(D.Content.assetPath, "SmokeAssets", "attachment-probe-v01")
local function model(name)
    return assert(D.Model3D(D.Path(root,name .. ".glb")))
end
D.App.devMode = false
D.App.winSize = D.Size(960,720)
director.clearColor = D.Color(0xffe6e0d7)
local camera = D.Camera3D()
director:pushCamera(camera)
camera:lookAt(V(0,1.0,4.2),V(0,1.0,0))
D.View.fieldOfView = 35

local fixture = model("rigid-control")
stage:addChild(fixture)
fixture.position = V(0.14,0,0)
local external = model("hand_right")
external.position = V(-0.27,0,0)
local found = fixture:hasNode("RigidAnimated")
local attached = fixture:attachToNode("RigidAnimated",external)
assert(found and attached, "rigid animated node did not accept attachment")
print(string.format("[BRIGID] NODE found=%s attached=%s",tostring(found),tostring(attached)))
local fixed = model("control")
fixed.position = V(-0.95,1.05,0)
stage:addChild(fixed)
print(string.format("[BRIGID] BOOT %s",D.App.version))
local cycle = fixture:play("Cycle",true)
assert(math.abs(cycle-1)<0.0001,"wrong Cycle duration")
assert(director:beginGameCapture(),"capture unavailable")

local sampleTimes = {0.13,0.31,0.57,0.82}
local index,pending = 1,false
local function logPoint(role,subject)
    local a = subject:convertToWorldSpace(V(0,0,0))
    print(string.format("[BRIGID] LOC %d %s %.6f %.7f %.7f %.7f",index,role,fixture.elapsed,a.x,a.y,a.z))
end
director.entry:schedule(function()
    if index>#sampleTimes then
        director:endGameCapture()
        print("[BRIGID] DONE")
        D.App:shutdown()
        return true
    end
    if pending or fixture.elapsed < sampleTimes[index] then return false end
    pending = true
    fixture:pause()
    logPoint("external",external)
    logPoint("scene",fixed)
    local frame = string.format("RIGID_%02d.png",index)
    local poseTime = fixture.elapsed
    assert(director:captureGameAsync(D.Path(root,frame),function(ok,clock,size)
        assert(ok,"capture failed: " .. frame)
        print(string.format("[BRIGID] FRAME %s %.6f %.6f %dx%d",frame,poseTime,clock,size.width,size.height))
        fixture:resume()
        index = index+1
        pending = false
    end))
    return false
end)
