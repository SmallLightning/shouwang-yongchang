local D = require("Dora")
local V, director = D.Vec3, D.Director
local fixture = D.Path(D.Content.assetPath, "SmokeAssets", "enm003-enm004-readability")
local output = D.Path(fixture, "frames")
local scene = director.entry.scene
D.App.devMode = false
D.App.winSize = D.Size(1080, 720)
director.clearColor = D.Color(0xffeae3d7)
local camera = D.Camera3D()
director:pushCamera(camera)
local light = D.DirectionalLight3D()
light.color, light.intensity = D.Color3(0xfffff2), 0.88
light.angleX, light.angleY, light.castShadow = -47, 29, false
scene:addChild(light)
scene:addChild(assert(D.Model3D(D.Path(fixture, "ground.glb"))))

local factor = 16 / 33.585 -- Same R1 test conversion for both authored bodies.
local function load(file)
    local model = assert(D.Model3D(D.Path(fixture, file)), file)
    model.scale = V(factor, factor, factor)
    model.angleY = 180
    scene:addChild(model)
    assert(model.materialCount > 0)
    print(string.format("[PAIR] INPUT %s materials=%d restMin=%.8f restMax=%.8f",
        file, model.materialCount, model:getWorldBoundsMin().y, model:getWorldBoundsMax().y))
    model.visible = false
    return model
end

print(string.format("[PAIR] BOOT Dora=%s data=%s sharedScale=%.9f", D.App.version, D.Content.writablePath, factor))
local commander = load("commander.glb")
local elite = load("elite.glb")
local cloth = load("elite-right-shoulder-static.glb")
assert(math.abs(commander:getWorldBoundsMin().y) < 1e-5)
assert(math.abs(elite:getWorldBoundsMin().y) < 1e-5)

local views = {
    {name="CLOSE", height=1.12, pitch=15, yaw=-25, fov=28, center=0.50},
    {name="LOW3", height=3, pitch=42, yaw=18, fov=48},
    {name="HIGH8", height=8, pitch=56, yaw=24, fov=50},
    {name="FAR15", height=15, pitch=56, yaw=-34, fov=52},
    {name="MAX45", height=45, pitch=72, yaw=-34, fov=56},
}
local modes = {
    { name="BODY_IDLE", phase=0.30, roles={"EMPTY", "ENM003", "ENM004"}, views={1,2,3,4,5} },
    { name="STATIC_FIT", phase=0.02, roles={"ENM003_CLOTH", "ENM004"}, views={1,3,4,5} }
}
local jobs = {}
for _, mode in ipairs(modes) do
    for _, i in ipairs(mode.views) do
        jobs[#jobs+1] = {mode=mode, shot=views[i]}
    end
end

local jobIndex, roleIndex = 1, 1
local state = "setup"
local function configure(shot)
    local yaw, pitch = math.rad(shot.yaw), math.rad(shot.pitch)
    local center = shot.center or 0.34
    local distance = (shot.height-center) / math.tan(pitch)
    camera:lookAt(V(distance*math.sin(yaw),shot.height,distance*math.cos(yaw)), V(0,center,0))
    D.View.fieldOfView = shot.fov
    print(string.format("[PAIR] VIEW %s cam=%.7f,%.7f,%.7f targetY=%.2f pitch=%.1f yaw=%.1f fov=%.1f",
        shot.name,distance*math.sin(yaw),shot.height,distance*math.cos(yaw),center,shot.pitch,shot.yaw,shot.fov))
end

local function show(role)
    elite.visible = role == "ENM003" or role == "ENM003_CLOTH"
    commander.visible = role == "ENM004"
    cloth.visible = role == "ENM003_CLOTH"
end

assert(director:beginGameCapture())
director.entry:schedule(function()
    if jobIndex > #jobs then
        director:endGameCapture()
        print("[PAIR] DONE jobs=" .. #jobs)
        D.App:shutdown()
        return true
    end
    local job = jobs[jobIndex]
    local role = job.mode.roles[roleIndex]
    if state == "setup" then
        configure(job.shot)
        commander.visible, elite.visible, cloth.visible = true, true, false
        commander:stop()
        elite:stop()
        assert(commander:play("Idle", true) > job.mode.phase)
        assert(elite:play("Idle", true) > job.mode.phase)
        state = "settle"
    elseif state == "settle" and math.min(elite.elapsed, commander.elapsed) >= job.mode.phase then
        commander:pause()
        elite:pause()
        assert(math.abs(elite.elapsed - commander.elapsed) < 0.002, "idle phase mismatch")
        show(role)
        state = "refresh"
    elseif state == "refresh" then
        state = "ready"
    elseif state == "ready" then
        local name = job.mode.name .. "_" .. job.shot.name .. "_" .. role .. ".png"
        local elitePhase, commanderPhase = elite.elapsed, commander.elapsed
        state = "capture"
        assert(director:captureGameAsync(D.Path(output, name), function(ok, _, size)
            assert(ok, name)
            print(string.format("[PAIR] FRAME %s %.6f %.6f %dx%d", name, elitePhase, commanderPhase, size.width, size.height))
            if roleIndex == #job.mode.roles then
                jobIndex, roleIndex, state = jobIndex + 1, 1, "setup"
            else
                roleIndex = roleIndex + 1
                show(job.mode.roles[roleIndex])
                state = "refresh"
            end
        end))
    end
    return false
end)
