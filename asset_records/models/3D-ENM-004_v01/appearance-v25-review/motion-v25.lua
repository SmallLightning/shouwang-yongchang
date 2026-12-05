local D = require("Dora")
local V, director = D.Vec3, D.Director
local assets = D.Path(D.Content.assetPath, "SmokeAssets", "enm004-proportion-v25")
D.App.devMode = false
D.App.winSize = D.Size(640, 512)
director.clearColor = D.Color(0xffe9e3d7)
local scene = director.entry.scene
local camera = D.Camera3D()
director:pushCamera(camera)
camera:lookAt(V(1.42, 1.03, 3.08), V(0, 0.55, 0))
D.View.fieldOfView = 26

local light = D.DirectionalLight3D()
light.color, light.intensity = D.Color3(0xfffff2), 0.96
light.angleX, light.angleY = -49, 31
scene:addChild(light)
scene:addChild(assert(D.Model3D(D.Path(assets, "ground.glb"))))
local scale = 16 / 33.585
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
local baseline = actor("commander.glb")
local candidate = actor("candidate.glb")
baseline.visible, candidate.visible = true, false
local frames = {
    {"IDLE", 0.30, "Idle"},
    {"RAISE", 0.49, "RaiseHand"},
    {"CROSS", 0.49, "CrossArms"}, {"WALK", 0.49, "Walk"}, {"BEND", 0.49, "DeepBend"}, {"CUE", 0.55, "Command_Cue_DRAFT"}
}
local index, state = 1, "start"
local baseTime, candidateTime
local function capture(suffix, nextState)
    local file = frames[index][1] .. "_" .. suffix .. ".png"
    state = "capture"
    assert(director:captureGameAsync(D.Path(assets, "frames", file), function(ok, _, size)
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
        assert(baseline:play(frames[index][3], true) > frames[index][2])
        assert(candidate:play(frames[index][3], true) > frames[index][2])
        state = "advance"
    elseif state == "advance" and math.min(baseline.elapsed, candidate.elapsed) >= frames[index][2] then
        baseline:pause()
        candidate:pause()
        baseTime, candidateTime = baseline.elapsed, candidate.elapsed
        assert(math.abs(baseTime - candidateTime) < 0.002)
        baseline.visible, candidate.visible = true, false
        state = "baseline"
    elseif state == "baseline" then
        capture("V24", "swap")
    elseif state == "swap" then
        baseline.visible, candidate.visible = false, true
        state = "candidate"
    elseif state == "candidate" then
        capture("V25", "next")
    elseif state == "next" then
        index, state = index + 1, "start"
    end
    return false
end)
