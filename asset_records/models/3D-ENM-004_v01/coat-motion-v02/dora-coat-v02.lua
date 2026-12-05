local D = require("Dora")
local V, director = D.Vec3, D.Director
local assets = D.Path(D.Content.assetPath, "SmokeAssets", "enm004-coat-motion-v02")
D.App.devMode = false
D.App.winSize = D.Size(900,760)
director.clearColor = D.Color(0xffe9e3d7)
local scene = director.entry.scene
local camera = D.Camera3D()
director:pushCamera(camera)
local light = D.DirectionalLight3D()
light.color, light.intensity = D.Color3(0xfffff2), 0.96
light.angleX, light.angleY = -49, 31
scene:addChild(light)
scene:addChild(assert(D.Model3D(D.Path(assets, "ground.glb"))))
local actor = assert(D.Model3D(D.Path(assets, "character.glb")))
local scale = 16 / 34.65
actor.scale = V(scale, scale, scale)
actor.angleY = 180
scene:addChild(actor)
local floor = actor:getWorldBoundsMin().y
assert(math.abs(floor) < 1e-5 and actor.materialCount == 1)
print(string.format("[COAT] BOOT %s sole=%.8f materials=%d", D.App.version, floor, actor.materialCount))
local frames = {
    {"WALK", "Walk", 0.375, {1.44, 1.19, 3.36}},
    {"DEEP_TRANSIT", "DeepBend", 0.35, {3.30, 1.28, 0.88}},
    {"DEEP_PEAK", "DeepBend", 0.50, {-1.54, 1.29, 3.46}}
}
local index, setup, pending = 1, false, false
assert(director:beginGameCapture())
director.entry:schedule(function()
    if index > #frames then
        director:endGameCapture()
        print("[COAT] DONE")
        D.App:shutdown()
        return true
    end
    if pending then return false end
    local frame = frames[index]
    if not setup then
        camera:lookAt(V(table.unpack(frame[4])), V(0,0.51,0))
        D.View.fieldOfView = 25
        assert(math.abs(actor:play(frame[2], true) - 1) < 1e-5, frame[2])
        setup = true
        return false
    end
    if actor.elapsed < frame[3] then return false end
    pending = true
    actor:pause()
    local observed = actor.elapsed
    assert(director:captureGameAsync(D.Path(assets, frame[1] .. ".png"), function(ok, _, size)
        assert(ok)
        print(string.format("[COAT] FRAME %s %s %.6f %dx%d", frame[1], frame[2], observed, size.width, size.height))
        index = index + 1
        setup, pending = false, false
    end))
    return false
end)
