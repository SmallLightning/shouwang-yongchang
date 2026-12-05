local D = require("Dora")
local V, director = D.Vec3, D.Director
local scene = director.entry.scene
local folder = D.Path(D.Content.assetPath, "SmokeAssets", "sol002-swing-v07-full-speed")
local config = assert(load(D.Content:load(D.Path(folder, "profile.lua")), "profile"))()
D.App.devMode = false
D.App.winSize = D.Size(1152, 648)
director.clearColor = D.Color(0xffe6e0d7)
local camera = D.Camera3D()
director:pushCamera(camera)
camera:lookAt(V(2.10, .45, 1.81), V(0, .29, .68))
D.View.fieldOfView = 34
local lamp = D.DirectionalLight3D()
lamp.color, lamp.intensity = D.Color3(0xfffff4), .96
lamp.angleX, lamp.angleY, lamp.castShadow = -44, 28, false
scene:addChild(lamp)
local floor = assert(D.Model3D(D.Path(folder, "ground.glb")))
scene:addChild(floor)
assert(math.abs(floor:getWorldBoundsMax().y) < .000001)

local function travel(elapsed, mode)
    if mode == "POSE" then return config.NEW.distance * elapsed end
    local profile = mode == "BASE" and config.BASE or config.NEW
    local whole = math.floor(elapsed)
    local index = (elapsed - whole) * config.rate
    local left = math.min(math.floor(index) + 1, config.rate)
    local t = index + 1 - left
    return whole * profile.distance + profile.walk[left] + (profile.walk[left+1] - profile.walk[left]) * t
end

local modes = { "BASE", "POSE", "SYNC" }
local actors = {}
local scale = 16 / 33.585
for index, mode in ipairs(modes) do
    local actor = assert(D.Model3D(D.Path(folder, mode .. ".glb")))
    scene:addChild(actor)
    actor.scale, actor.angleY, actor.visible = V(scale, scale, scale), 180, false
    assert(actor.materialCount > 0 and math.abs(actor:play("Walk", true) - 1) < .0001)
    actors[index] = actor
end
local moments = {
    {"START", .002}, {"FIRST_STEP", .021}, {"BEFORE_HALF", .466}, {"AFTER_HALF", .515},
    {"MID_SECOND", .82}, {"BEFORE_LOOP", .965}, {"AFTER_LOOP", 1.002}, {"NEXT_STEP", 1.021}, {"REPEAT", 1.17},
}
local shot, variant, waitFrame = 1, 1, nil
local frozen, busy, sampleNumber, count = false, false, 0, 0
local last = -1
local function tick()
    local elapsed = actors[1].elapsed
    if elapsed <= last then return end
    last = elapsed
    sampleNumber = sampleNumber + 1
    for index, actor in ipairs(actors) do
        local mode = modes[index]
        assert(math.abs(actor.elapsed - elapsed) < .0001)
        actor.position = V(0, 0, travel(actor.elapsed, mode))
        print(string.format("[WALKFIT] PATH %d %s %.9f %.9f", sampleNumber, mode, actor.elapsed, actor.position.z))
    end
end
assert(director:beginGameCapture())
print("[WALKFIT] BOOT " .. D.App.version)
director.entry:schedule(function()
    if busy then return false end
    local moment = moments[shot]
    if not moment then
        tick()
        if actors[1].elapsed < 1.55 then return false end
        assert(count == 27)
        print(string.format("[WALKFIT] DONE %d %d", sampleNumber, count))
        director:endGameCapture()
        D.App:shutdown()
        return true
    end
    if not frozen then
        tick()
        if actors[1].elapsed < moment[2] then return false end
        for _, actor in ipairs(actors) do actor:pause() end
        frozen = true
    end
    if waitFrame == nil then
        for i, actor in ipairs(actors) do actor.visible = i == variant end
        waitFrame = 2
        return false
    elseif waitFrame > 0 then
        waitFrame = waitFrame - 1
        return false
    end
    local tag = moment[1] .. "_" .. modes[variant]
    busy = true
    assert(director:captureGameAsync(D.Path(folder, tag .. ".png"), function(ok, clock, size)
        assert(ok, tag)
        count = count + 1
        print(string.format("[WALKFIT] FRAME %s %.9f %dx%d %d", tag, actors[1].elapsed, size.width, size.height, sampleNumber))
        busy, waitFrame = false, nil
        variant = variant + 1
        if variant > #modes then
            variant, shot, frozen = 1, shot + 1, false
            for _, actor in ipairs(actors) do actor:resume() end
        end
    end))
    return false
end)
