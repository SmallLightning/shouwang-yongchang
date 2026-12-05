local D = require("Dora")
local V = D.Vec3
local director = D.Director
local layout = director.entry.scene
local root = D.Path(D.Content.assetPath, "SmokeAssets", "attachment-probe-v01")
local actors = {}
local assets = {"3D-SOL-001", "3D-SOL-002", "3D-SOL-003", "3D-ENM-001"}
local targets = {"HandL", "HandR", "Chest", "Hips", "FootL", "FootR", "character", "__yongchang_missing_probe__"}
local phases = {"Idle", "Walk"}
local sampleTimes = {0.08, 0.24, 0.40, 0.56, 0.72, 0.88}
local phaseIndex, sampleIndex, phaseElapsed = 1, 1, 0
local origin = V(0,0,0)

D.App.devMode = false
print(string.format("[BATTACH] BOOT version=%s data=%s", D.App.version, D.Content.writablePath))
for index, id in ipairs(assets) do
    local model = assert(D.Model3D(D.Path(root, id .. ".glb")), id .. " failed to load")
    model.position = V(index * 2, 0, 0)
    layout:addChild(model)
    local markers = {}
    for _, name in ipairs(targets) do
        local marker = D.Node3D()
        local found = model:hasNode(name)
        local attached = model:attachToNode(name, marker)
        print(string.format("[BATTACH] TARGET %s %s found=%s attached=%s", id, name, tostring(found), tostring(attached)))
        if name == "__yongchang_missing_probe__" then
            assert(not found and not attached, "missing-node control failed")
        elseif attached then
            markers[#markers + 1] = {name=name, node=marker}
        end
    end
    actors[#actors + 1] = {id=id,model=model,markers=markers}
end

local function startPhase(clip)
    for _, actor in ipairs(actors) do
        local length = actor.model:play(clip, true)
        assert(length > sampleTimes[#sampleTimes], actor.id .. " failed clip: " .. clip)
        print(string.format("[BATTACH] PLAY %s %s %.6f", actor.id, clip, length))
    end
end
startPhase(phases[phaseIndex])

director.entry:schedule(function(dt)
    phaseElapsed = phaseElapsed + dt
    if phaseElapsed < sampleTimes[sampleIndex] then return false end
    local clip = phases[phaseIndex]
    for _, actor in ipairs(actors) do
        local t = actor.model.elapsed
        for _, marker in ipairs(actor.markers) do
            local p = marker.node:convertToWorldSpace(origin)
            print(string.format("[BATTACH] SAMPLE %s %s %s %d %.6f %.7f %.7f %.7f",
                actor.id, clip, marker.name, sampleIndex, t, p.x, p.y, p.z))
        end
    end
    sampleIndex = sampleIndex + 1
    if sampleIndex <= #sampleTimes then return false end
    phaseIndex = phaseIndex + 1
    if phaseIndex > #phases then
        print("[BATTACH] DONE")
        D.App:shutdown()
        return true
    end
    sampleIndex, phaseElapsed = 1, 0
    startPhase(phases[phaseIndex])
    return false
end)
