local D = require("Dora")
local scene = D.Director.entry.scene
local dir = D.Path(D.Content.assetPath, "SmokeAssets", "enm004-transition-v30-timed-v2")
D.App.devMode = false
local m = assert(D.Model3D(D.Path(dir, "character.glb")))
scene:addChild(m)

local boundaries = {
    {phase = 17 / 60, clip = "Walk_Stop_A_DRAFT"},
    {phase = 47 / 60, clip = "Walk_Stop_B_DRAFT"},
}
local cases = {
    {id = "NORMAL_A", request = .15, speed = 1.00, expect = "Walk_Stop_A_DRAFT"},
    {id = "NORMAL_B", request = .73, speed = 1.00, expect = "Walk_Stop_B_DRAFT"},
    {id = "FAST_A", request = .15, speed = 1.30, expect = "Walk_Stop_A_DRAFT"},
    {id = "SLOW_B", request = .67, speed = .72, expect = "Walk_Stop_B_DRAFT"},
    {id = "WRAP_A", request = .89, speed = 1.00, expect = "Walk_Stop_A_DRAFT"},
}
local tolerance = .0007
local phase, case, warm, settling = "warm", 1, 0, 0
local target, requestedAt, requestedTime, priorPhase, wraps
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

local function beginStop(job, source, now)
    local difference = source - target.phase
    print(string.format("[TIMED] HANDOFF %s %s phase=%.8f wanted=%.8f error=%.8f request=%.8f wait=%.8f wraps=%d",
        job.id, target.clip, source, target.phase, difference, requestedAt, now - requestedTime, wraps))
    assert(target.clip == job.expect and math.abs(difference) <= tolerance, "Unexpected stop handoff")
    if job.id == "WRAP_A" then assert(wraps == 1, "Wrap case did not cross the loop boundary") end
    m.speed = 1
    assert(m:play(target.clip, false) > 0)
    phase = "stopping"
end

D.Director.entry:schedule(function(dt)
    local job = cases[case]
    if not job then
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
        -- Dora's elapsed keeps increasing on looped playback.
        local current = m.elapsed % m.duration
        if current < priorPhase then wraps = wraps + 1 end
        priorPhase = current
        local remaining = (target.phase - current) % m.duration
        if remaining <= tolerance or m.duration - remaining <= tolerance then
            beginStop(job, current, D.App.totalTime)
        else
            -- Slow only the last part of the stride to land close to the authored splice.
            m.speed = math.min(job.speed, remaining / math.max(.024, dt * 1.4))
        end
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
