local D = require("Dora")
local V, director = D.Vec3, D.Director
local scene = director.entry.scene
local root = D.Path(D.Content.assetPath, "SmokeAssets", "sol004-formation-validation-v01")
D.App.devMode = false
D.App.winSize = D.Size(1080, 720)
director.clearColor = D.Color(0xffeae3d7)
local camera = D.Camera3D()
director:pushCamera(camera)
local light = D.DirectionalLight3D()
light.color, light.intensity = D.Color3(0xfffff2), .88
light.angleX, light.angleY, light.castShadow = -47, 29, false
scene:addChild(light)

local function load(file, x, z, scale)
    local node = assert(D.Model3D(D.Path(root, file .. ".glb")), file)
    assert(node.materialCount > 0, file)
    node.position = V(x, 0, z)
    node.scale = V(scale, scale, scale)
    node.angleY = 180
    node.visible = false
    scene:addChild(node)
    return node
end

local ground = load("ground", 0, 0, 1)
ground.angleY, ground.visible = 0, true
assert(math.abs(ground:getWorldBoundsMax().y) < .00001)
local scale = 16 / 33.585
local groups = {
    { "other-blue", -1.50, .91 },
    { "blue", 1.50, .91 },
    { "brown", -1.50, -.91 },
    { "other-brown", 1.50, -.91 },
}
local actors, flags = {}, {}
for _, group in ipairs(groups) do
    local name, cx, cz = table.unpack(group)
    for _, x in ipairs({ -.25, .25 }) do
        for _, z in ipairs({ -.37, .37 }) do
            local target = (name == "blue" or name == "brown") and x == .25 and z == .37
            local base = (name == "blue" or name == "brown") and (name .. "-tab") or name
            actors[#actors + 1] = {node = load(base, cx + x, cz + z, scale), kind = target and name or nil, dressed = false}
            if target then
                actors[#actors + 1] = {node = load(name .. "-attached", cx + x, cz + z, scale), kind = name, dressed = true}
                flags[name] = load("squad", cx + .88, cz, scale)
                assert(math.abs(flags[name]:getWorldBoundsMin().y) < .00001)
                print(string.format("[CAPTAIN] SLOT %s %.2f %.2f FLAG %.2f %.2f", name, cx + x, cz + z, cx + .88, cz))
            end
        end
    end
end

local views = {
    { "HIGH8", 8, 56, 24, 50 },
    { "FAR15", 15, 56, -34, 52 },
    { "REAR15", 15, 56, 146, 52 },
    { "EDGE15", 15, 56, 82, 52 },
    { "MAX45", 45, 72, -34, 56 },
}
local poses = { {"IDLE", "Idle", .25}, {"WALK", "Walk", .26} }
local modes = {
    { "CONTROL" }, { "SHOULDER_BLUE", "blue" }, { "SHOULDER_BROWN", "brown" },
    { "SHOULDER_BOTH", "both" }, { "FLAG_BLUE", nil, "blue" },
    { "FLAG_BROWN", nil, "brown" }, { "FLAG_BOTH", nil, "both" },
    { "COMBINED", "both", "both" }, { "SOLO_BLUE", nil, nil, "blue" },
    { "SOLO_BROWN", nil, nil, "brown" }, { "EMPTY", nil, nil, "empty" }, { "AGAIN" },
}
local poseIndex, viewIndex, modeIndex = 1, 1, 1
local frozen, settle, busy = nil, nil, false
local function want(filter, kind)
    return filter == "both" or filter == kind
end
assert(director:beginGameCapture())
print("[CAPTAIN] BOOT " .. D.App.version)
director.entry:schedule(function()
    if busy then return false end
    local pose = poses[poseIndex]
    if not pose then
        director:endGameCapture()
        print("[CAPTAIN] DONE 120")
        D.App:shutdown()
        return true
    end
    if frozen == nil then
        for _, actor in ipairs(actors) do assert(actor.node:play(pose[2], true) > pose[3]) end
        frozen = false
        return false
    elseif frozen == false then
        if actors[1].node.elapsed < pose[3] then return false end
        frozen = actors[1].node.elapsed
        for _, actor in ipairs(actors) do
            assert(math.abs(actor.node.elapsed - frozen) < .0001)
            actor.node:pause()
        end
    end
    local view, mode = views[viewIndex], modes[modeIndex]
    local name = pose[1] .. "_" .. view[1] .. "_" .. mode[1]
    if settle == nil then
        local center, height, yaw = .34, view[2], math.rad(view[4])
        local dist = (height - center) / math.tan(math.rad(view[3]))
        camera:lookAt(V(dist * math.sin(yaw), height, dist * math.cos(yaw)), V(0, center, 0))
        D.View.fieldOfView = view[5]
        for _, actor in ipairs(actors) do
            local shown = mode[4] == nil or (mode[4] ~= "empty" and mode[4] == actor.kind)
            actor.node.visible = shown and (not actor.kind or actor.dressed == want(mode[2], actor.kind))
        end
        for kind, flag in pairs(flags) do flag.visible = want(mode[3], kind) end
        settle = 2
        return false
    elseif settle > 0 then
        settle = settle - 1
        return false
    end
    busy = true
    assert(director:captureGameAsync(D.Path(root, name .. ".png"), function(ok, clock, size)
        assert(ok, name)
        print(string.format("[CAPTAIN] FRAME %s %s %.9f %dx%d", name, pose[2], frozen, size.width, size.height))
        busy, settle = false, nil
        modeIndex = modeIndex + 1
        if modeIndex > #modes then modeIndex, viewIndex = 1, viewIndex + 1 end
        if viewIndex > #views then viewIndex, poseIndex, frozen = 1, poseIndex + 1, nil end
    end))
    return false
end)
