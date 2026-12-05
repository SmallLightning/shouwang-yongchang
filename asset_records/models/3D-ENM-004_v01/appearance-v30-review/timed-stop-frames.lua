local D = require("Dora")
local scene = D.Director.entry.scene
local dir = D.Path(D.Content.assetPath, "SmokeAssets", "enm004-transition-v30-timed-frames")
D.App.devMode = false
D.App.winSize = D.Size(720,576)
local director, V = D.Director, D.Vec3
director.clearColor = D.Color(0xffeae3d7)
local camera = D.Camera3D()
director:pushCamera(camera)
camera:lookAt(V(3.40,1.00,.47),V(0,.49,0))
D.View.fieldOfView = 27
local light = D.DirectionalLight3D()
light.color, light.intensity = D.Color3(0xfffff2),.92
light.angleX, light.angleY, light.castShadow = -47,29,false
scene:addChild(light)
scene:addChild(assert(D.Model3D(D.Path(dir,"ground.glb"))))
local m = assert(D.Model3D(D.Path(dir, "character.glb")))
local scale = 16 / 33.585
m.scale = V(scale,scale,scale)
m.angleY = 180
scene:addChild(m)

local boundaries = {
    {phase = 17 / 60, clip = "Walk_Stop_A_DRAFT"},
    {phase = 47 / 60, clip = "Walk_Stop_B_DRAFT"},
}
local cases = {
    {id = "NORMAL_A", request = .15, speed = 1.00, expect = "Walk_Stop_A_DRAFT"},
    {id = "NORMAL_B", request = .73, speed = 1.00, expect = "Walk_Stop_B_DRAFT"},
}
local tolerance = .0007
local phase, case, warm, settling = "warm", 1, 0, 0
local target, requestedAt, requestedTime, priorPhase, wraps, sourceAtCapture, nowAtCapture, afterCapture
print("[TIMED] BOOT " .. D.App.version)

local function chooseBoundary(at, duration)
    local nearest, wait = nil, duration
    for _, item in ipairs(boundaries) do
        local distance = (item.phase - at) % duration
        if distance < wait then
            nearest, wait = item, distance
        end
    end
    return assert(nearest), at + wait
end

local function frame(job, label, nextPhase)
    phase = "capture-pending"
    local path = D.Path(dir, "frames", job.id .. "_" .. label .. ".png")
    assert(director:captureGameAsync(path,function(ok,_,size)
        assert(ok)
        print(string.format("[TIMED] FRAME %s %s %.8f %dx%d",job.id,label,m.elapsed,size.width,size.height))
        phase = nextPhase
    end))
end

local function beginStop(job, source, now)
    local difference = source - target.phase
    print(string.format("[TIMED] HANDOFF %s %s phase=%.8f wanted=%.8f error=%.8f request=%.8f wait=%.8f wraps=%d",
        job.id, target.clip, source, target.phase, difference, requestedAt, now - requestedTime, wraps))
    assert(target.clip == job.expect and math.abs(difference) <= tolerance, "Unexpected stop handoff")
    m.speed = 1
    assert(m:play(target.clip, false) > 0)
    if m.paused then m:resume() end
    phase = "capture-post"
end

assert(director:beginGameCapture())

D.Director.entry:schedule(function(dt)
    local job = cases[case]
    if not job then
        director:endGameCapture()
        print("[TIMED] DONE " .. #cases)
        D.App:shutdown()
        return true
    end
    if phase == "warm" then
        warm = warm + 1
        if warm >= 24 then phase = "begin" end
    elseif phase == "begin" then
        m:stop()
        m.speed = job.speed
        assert(m:play("Walk", true) > 0)
        phase = "request"
    elseif phase == "request" and m.elapsed >= job.request then
        requestedAt, requestedTime, priorPhase, wraps = m.elapsed, D.App.totalTime, m.elapsed, 0
        target = chooseBoundary(m.elapsed, m.duration)
        phase = "approach"
    elseif phase == "approach" then
        local current = m.elapsed % m.duration
        if current < priorPhase then wraps = wraps + 1 end
        priorPhase = current
        local remaining = (target.phase - current) % m.duration
        if remaining <= tolerance or m.duration - remaining <= tolerance then
            sourceAtCapture, nowAtCapture = current, D.App.totalTime
            m:pause()
            frame(job, "PRE", "pre-taken")
        else
            -- Slow only the last part of the stride to land close to the authored splice.
            m.speed = math.min(job.speed, remaining / math.max(.024, dt * 1.4))
        end
    elseif phase == "pre-taken" then
        beginStop(job, sourceAtCapture, nowAtCapture)
    elseif phase == "capture-post" and m.elapsed > 0 then
        m:pause()
        frame(job, "POST", "post-taken")
    elseif phase == "post-taken" then
        m:resume()
        afterCapture = m.elapsed
        phase = "capture-middle"
    elseif phase == "capture-middle" and m.elapsed >= .30 then
        assert(m.elapsed > afterCapture)
        m:pause()
        frame(job, "MID", "middle-taken")
    elseif phase == "middle-taken" then
        m:resume()
        phase = "stopping"
    elseif phase == "stopping" and not m.playing then
        print(string.format("[TIMED] FINISH %s elapsed=%.8f", job.id, m.elapsed))
        assert(m:play("Idle", true) > 0)
        settling, phase = 0, "settling"
    elseif phase == "settling" then
        settling = settling + 1
        if settling >= 10 then
            print(string.format("[TIMED] IDLE %s elapsed=%.8f", job.id, m.elapsed))
            case, phase = case + 1, "begin"
        end
    end
    return false
end)
