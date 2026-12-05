local D = require("Dora")
local V, director = D.Vec3, D.Director
local scene = director.entry.scene
local folder = D.Path(D.Content.assetPath, "SmokeAssets", "sol002-swing-v07")
local config = assert(load(D.Content:load(D.Path(folder, "profile.lua")), "profile"))()
local walk = config.NEW
D.App.devMode = false
D.App.winSize = D.Size(1152, 648)
director.clearColor = D.Color(0xffe6e0d7)
local camera = D.Camera3D()
director:pushCamera(camera)
camera:lookAt(V(1.00, .49, 1.98), V(0, .295, .72))
D.View.fieldOfView = 31
local light = D.DirectionalLight3D()
light.color, light.intensity = D.Color3(0xfffff4), .96
light.angleX, light.angleY, light.castShadow = -44, 28, false
scene:addChild(light)
local floor = assert(D.Model3D(D.Path(folder, "ground.glb")))
scene:addChild(floor)
assert(math.abs(floor:getWorldBoundsMax().y) < .000001)

local function distance(elapsed)
    local whole = math.floor(elapsed)
    local index = (elapsed - whole) * config.rate
    local left = math.min(math.floor(index) + 1, config.rate)
    local t = index + 1 - left
    return whole * walk.distance + walk.walk[left] + (walk.walk[left+1] - walk.walk[left]) * t
end
local modes = { "BASE", "POSE" }
local actors = {}
local scale = 16 / 33.585
for i, mode in ipairs(modes) do
    local actor = assert(D.Model3D(D.Path(folder, mode .. ".glb")))
    scene:addChild(actor)
    actor.scale, actor.angleY, actor.visible = V(scale, scale, scale), 180, false
    assert(actor.materialCount > 0)
    assert(math.abs(actor:play("Walk", true) - 1) < .0001)
    actors[i] = actor
end
local exposures = {
    {"EARLY", .90}, {"FIRST_BEFORE", .923}, {"FIRST_CHANGE", .926}, {"FIRST_AFTER", .929},
    {"MID", .944}, {"SECOND_BEFORE", .960}, {"SECOND_ENTRY", .9635}, {"SECOND_PEAK", .9655},
    {"SECOND_EXIT", .9680}, {"LATE", .977}, {"LOOP_ENTRY", 1.002}, {"LOOP_AFTER", 1.025},
}
local shot, variant, settle = 1, 1, nil
local slowed, frozen, pending, normal = false, false, false, false
local captures = 0
local function tick()
    local elapsed = actors[1].elapsed
    if not slowed and elapsed >= .865 then
        for _,actor in ipairs(actors) do actor.speed = .10 end
        slowed = true
    end
    for _,actor in ipairs(actors) do
        assert(math.abs(actor.elapsed - elapsed) < .0001)
        actor.position = V(0, 0, distance(elapsed))
    end
end

assert(director:beginGameCapture())
print("[WALKFIT] BOOT " .. D.App.version)
director.entry:schedule(function()
    if pending then return false end
    local target = exposures[shot]
    if not target then
        if not normal then
            for _,actor in ipairs(actors) do actor.speed = 1 end
            normal = true
        end
        tick()
        if actors[1].elapsed < 1.15 then return false end
        assert(captures == 24)
        print(string.format("[WALKFIT] DONE %d %d", shot-1, captures))
        director:endGameCapture()
        D.App:shutdown()
        return true
    end
    if not frozen then
        tick()
        if actors[1].elapsed < target[2] then return false end
        for _,actor in ipairs(actors) do actor:pause() end
        frozen = true
    end
    if settle == nil then
        for i,actor in ipairs(actors) do actor.visible = i == variant end
        settle = 2
        return false
    elseif settle > 0 then
        settle = settle - 1
        return false
    end
    local tag = target[1] .. "_" .. modes[variant]
    pending = true
    assert(director:captureGameAsync(D.Path(folder, tag .. ".png"),function(ok, clock, size)
        assert(ok,tag)
        captures = captures + 1
        print(string.format("[WALKFIT] FRAME %s %.9f %dx%d speed=%.2f z=%.9f",
            tag, actors[1].elapsed, size.width, size.height, actors[1].speed, actors[1].position.z))
        pending, settle = false, nil
        variant = variant + 1
        if variant > #modes then
            variant, shot, frozen = 1, shot + 1, false
            for _,actor in ipairs(actors) do actor:resume() end
        end
    end))
    return false
end)
