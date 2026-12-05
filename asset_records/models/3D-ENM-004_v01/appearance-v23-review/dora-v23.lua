local D = require("Dora")
local V, director = D.Vec3, D.Director
local assets = D.Path(D.Content.assetPath, "SmokeAssets", "enm004-crossarms-v23")
D.App.devMode = false
D.App.winSize = D.Size(640, 512)
director.clearColor = D.Color(0xffe9e3d7)
local scene = director.entry.scene
local camera = D.Camera3D()
director:pushCamera(camera)
camera:lookAt(V(1.10, 0.84, 2.12), V(0, 0.66, 0))
D.View.fieldOfView = 20

local light = D.DirectionalLight3D()
light.color, light.intensity = D.Color3(0xfffff2), 0.96
light.angleX, light.angleY = -49, 31
scene:addChild(light)
scene:addChild(assert(D.Model3D(D.Path(assets, "ground.glb"))))
local scale = 16 / 34.65
local function actor(file)
    local model = assert(D.Model3D(D.Path(assets, file)))
    model.scale = V(scale, scale, scale)
    model.angleY = 180
    scene:addChild(model)
    local floor = model:getWorldBoundsMin().y
    assert(math.abs(floor) < 1e-5 and model.materialCount == 1)
    print(string.format("[CONTACT] MODEL %s floor=%.8f materials=%d", file, floor, model.materialCount))
    return model
end

print(string.format("[CONTACT] DORA %s", D.App.version))
local baseline = actor("baseline.glb")
local candidate = actor("candidate.glb")
baseline.visible, candidate.visible = true, false
local frames = {
    {"LEAD", 0.215, "CrossArms"},
    {"HOLD", 0.49, "CrossArms"},
    {"RETURN", 0.765, "CrossArms"}
}
local index, state = 1, "start"
local baseTime, candidateTime
local function capture(suffix, nextState)
    local file = frames[index][1] .. "_" .. suffix .. ".png"
    state = "capture"
    assert(director:captureGameAsync(D.Path(assets, file), function(ok, _, size)
        assert(ok)
        print(string.format("[CONTACT] FRAME %s %.6f %.6f %dx%d",
            file, baseTime, candidateTime, size.width, size.height))
        state = nextState
    end))
end

assert(director:beginGameCapture())
director.entry:schedule(function()
    if index > #frames then
        director:endGameCapture()
        print("[CONTACT] DONE")
        D.App:shutdown()
        return true
    end
    if state == "start" then
        baseline.visible, candidate.visible = true, true
        assert(math.abs(baseline:play(frames[index][3], true) - 1) < 1e-5)
        assert(math.abs(candidate:play(frames[index][3], true) - 1) < 1e-5)
        state = "advance"
    elseif state == "advance" and math.min(baseline.elapsed, candidate.elapsed) >= frames[index][2] then
        baseline:pause()
        candidate:pause()
        baseTime, candidateTime = baseline.elapsed, candidate.elapsed
        assert(math.abs(baseTime - candidateTime) < 0.002)
        baseline.visible, candidate.visible = true, false
        state = "baseline"
    elseif state == "baseline" then
        capture("V22", "swap")
    elseif state == "swap" then
        baseline.visible, candidate.visible = false, true
        state = "candidate"
    elseif state == "candidate" then
        capture("V23", "next")
    elseif state == "next" then
        index, state = index + 1, "start"
    end
    return false
end)
