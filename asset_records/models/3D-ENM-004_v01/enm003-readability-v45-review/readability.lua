local D = require("Dora")
local V, Director = D.Vec3, D.Director
local function path(name)
    return D.Path(D.Content.assetPath, "SmokeAssets", "enm003-enm004-readability-v45proof-r3", name)
end
local output = path("frames")
D.App.devMode = false
D.App.winSize = D.Size(1080, 720)
local camera = D.Camera3D()
local stage = Director.entry.scene
Director:pushCamera(camera)
Director.clearColor = D.Color(0xffeae3d7)
local light = D.DirectionalLight3D()
light.color, light.intensity = D.Color3(0xfffff2), 0.88
light.angleX, light.angleY, light.castShadow = -47, 29, false
stage:addChild(light)
stage:addChild(assert(D.Model3D(path("ground.glb"))))

print(string.format("[BVIEW] BOOT version=%s data=%s", D.App.version, D.Content.writablePath))
local profiles = {"enm003.glb", "enm004.glb"}
local scale = 16 / 33.585
local actors = {}
for i, file in ipairs(profiles) do
    local actor = assert(D.Model3D(path(file)), "model load failed " .. file)
    actors[i] = actor
    stage:addChild(actor)
    actor.scale = V(scale, scale, scale)
    actor.angleY = 180
    actor.speed = .2
    local duration = actor:play("Idle", true)
    assert(duration > 0)
    print(string.format("[BVIEW] LOAD %s idle=%.4f", file, duration))
end

local shoulder = assert(D.Model3D(path("enm003-shoulder.glb")))
shoulder.scale = V(scale, scale, scale)
shoulder.angleY = 180
stage:addChild(shoulder)
local paused = false
local idleWarmup = 24
-- Test positions within D046's proposed tactical observation range.
local views = {
    {name="LOW3", height=3, pitch=42, yaw=18, fov=48, step=0.84, order={1,2}},
    {name="HIGH8", height=8, pitch=56, yaw=24, fov=50, step=1.08, order={1,2}},
    {name="FAR15", height=15, pitch=56, yaw=-34, fov=52, step=1.80, order={2,1}},
    {name="MAX45", height=45, pitch=72, yaw=-34, fov=56, step=3.40, order={2,1}},
}

local at, elapsed, requested, entered = 1, 0, false, false
local samples = {}
for _, view in ipairs(views) do
    samples[#samples+1] = {view=view, blank=true}
    samples[#samples+1] = {view=view, blank=false}
    samples[#samples+1] = {view=view, blank=false, swap=true}
end

assert(Director:beginGameCapture(), "capture start failed")
Director.entry:schedule(function(dt)
    if idleWarmup > 0 then
        idleWarmup = idleWarmup - 1
        if idleWarmup == 0 then
            for _, actor in ipairs(actors) do
                actor:stop()
                actor:play("Idle",true)
            end
        end
        return false
    end
    if not paused then
        if math.min(actors[1].elapsed,actors[2].elapsed)<.019 then return false end
        for _, actor in ipairs(actors) do
            actor:pause()
            print(string.format("[BVIEW] IDLE_PHASE %.8f", actor.elapsed))
            assert(math.abs(actor.elapsed-.02)<.006)
        end
        paused = true
    end
    if at > #samples then
        Director:endGameCapture()
        print("[BVIEW] DONE samples=" .. #samples)
        D.App:shutdown()
        return true
    end
    local sample = samples[at]
    local shot = sample.view
    local name = shot.name .. (sample.blank and "_EMPTY" or sample.swap and "_SWAP" or "")
    if not entered then
        entered, elapsed = true, 0
        local yaw, angle = math.rad(shot.yaw), math.rad(shot.pitch)
        local center = 0.34
        local distance = (shot.height-center) / math.tan(angle)
        camera:lookAt(V(distance*math.sin(yaw),shot.height,distance*math.cos(yaw)), V(0,center,0))
        D.View.fieldOfView = shot.fov
        local order = sample.swap and {shot.order[2],shot.order[1]} or shot.order
        for i, index in ipairs(order) do
            local spread = (i-1.5)*shot.step
            local actor = actors[index]
            actor.position = V(spread*math.cos(yaw),0,-spread*math.sin(yaw))
            actor.visible = not sample.blank
        end
        shoulder.position = actors[1].position
        shoulder.visible = not sample.blank
        print(string.format("[BVIEW] PHASE %s height=%.2f pitch=%.1f yaw=%.1f fov=%.1f step=%.2f order=%s",
            name,shot.height,shot.pitch,shot.yaw,shot.fov,shot.step,table.concat(order,",")))
    end
    elapsed = elapsed + dt
    if not requested and elapsed >= 0.50 then
        requested = Director:captureGameAsync(output .. "/" .. name .. ".png", function(ok, when, size)
            assert(ok, "capture failed: " .. name)
            print(string.format("[BVIEW] FRAME %s %.5f %dx%d",name,when,size.width,size.height))
            at, entered, requested = at+1, false, false
        end)
    end
    return false
end)

