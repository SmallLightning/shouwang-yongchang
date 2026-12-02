local D = require("Dora")
local V, Director = D.Vec3, D.Director
local camera = D.Camera3D()
local stage = Director.entry.scene
Director:pushCamera(camera)
Director.clearColor = D.Color(0xffeee5d7)

local function path(name)
    local source = debug.getinfo(1, "S").source
    local folder = source:match("^@(.+[/\\])")
    return folder and folder .. name or name
end

local flag = path("frames/capture.flag")
local capturing = D.Content:exist(flag)
local captureDir = capturing and D.Content:load(flag):match("^%s*(.-)%s*$") or nil
if capturing then assert(Director:beginGameCapture(), "Dora capture is busy") end

local key = D.DirectionalLight3D()
key.color = D.Color3(0xfffaf3)
key.intensity = .83
key.angleX, key.angleY = -55, 28
key.castShadow = true
stage:addChild(key)
local ground = assert(D.Model3D(path("ground.glb")), "Trial ground unavailable")
stage:addChild(ground)

local actor = assert(D.Model3D(path("npc010.glb")), "NPC-010 GLB unavailable")
stage:addChild(actor)
local lo, hi = actor:getLocalBoundsMin(), actor:getLocalBoundsMax()
local scale = 16 / 32.4
actor.scale = V(scale, scale, scale)
actor.position = V(0, 0, 0)
actor.angleY = 180
local soles = actor:getWorldBoundsMin().y
local height = (hi.y-lo.y)*scale
assert(math.abs(lo.y) < .0001 and math.abs(soles) < .0001, "NPC-010 soles miss ground")
assert(math.abs(height-1) < .0001 and actor.materialCount == 1, "Unexpected height or material count")
print("[NPC010] RUN capture=" .. tostring(capturing))
print(string.format("[NPC010] LOAD Dora=%s heightH=%.8f solesY=%.8f scale=%.8f yaw=%d materials=%d",
    D.App.version,height,soles,scale,actor.angleY,actor.materialCount))
print(string.format("[NPC010] BOUNDS %.8f %.8f %.8f %.8f %.8f %.8f",lo.x,lo.y,lo.z,hi.x,hi.y,hi.z))

local rate = capturing and .27 or 1
actor.speed = rate
local total, fps = 12.48, 24
local sequence = {
    {at=0, name="Stand", clip="Idle", loop=true},
    {at=3.25, name="Walk", clip="Walk", loop=true},
    {at=7.90, name="Bend", clip="BendKnee", loop=false},
    {at=10.05, name="Settle", clip="Idle", loop=true},
}
local current, elapsed, nextFrame, frames = 0,0,0,0
local pending, repeatBend, finished = false,false,false
local played = {}

local function play(clip, loop)
    local duration = actor:play(clip, loop)
    assert(duration > 0, "Clip unavailable " .. clip)
    print(string.format("[NPC010] PLAY %s %.6f stage=%s",clip,duration,sequence[current].name))
    played[clip] = duration
end

local function view(shot, t)
    local s = math.min(t/3.1,1)
    local x,y,z
    if shot == "Stand" then
        x,y,z = -.72+1.70*s,1.45,2.86-.14*s
    elseif shot == "Walk" then
        local u = math.min(1,math.max(0,(t-1.16)/2.8))
        local theta = -.81-1.42*(u*u*(3-2*u))
        x,y,z = 3.02*math.sin(theta),1.38+.17*u,3.02*math.cos(theta)
    elseif shot == "Bend" then
        x,y,z = -2.54,1.19,1.78
    else
        x,y,z = .68,1.40,2.73
    end
    D.View.fieldOfView = 23
    camera:lookAt(V(x,y,z),V(0,.52,0))
end

Director.entry:schedule(function(dt)
    elapsed = elapsed + dt*rate
    if pending then return false end
    if finished then return true end
    if elapsed >= total then
        assert(played.Idle and played.Walk and played.BendKnee and played.Talk, "Playback evidence incomplete")
        print(string.format("[NPC010] DONE frames=%d elapsed=%.8f",frames,elapsed))
        if capturing then Director:endGameCapture() end
        finished = true
        return true
    end
    if current < #sequence and elapsed >= sequence[current+1].at then
        current = current+1
        local nextShot = sequence[current]
        print(string.format("[NPC010] SHOT %s %.8f frame=%d",nextShot.name,elapsed,frames))
        play(nextShot.clip,nextShot.loop)
    end
    local shot = sequence[current]
    local t = elapsed-shot.at
    if shot.name == "Bend" and t >= 1.08 and not repeatBend then
        play("BendKnee",false)
        repeatBend = true
    elseif shot.name == "Settle" and t >= .76 and not played.Talk then
        play("Talk",false)
    end
    view(shot.name,t)
    if capturing and elapsed >= nextFrame then
        local i, moment = frames, elapsed
        local filename = string.format("%s/frame_%04d.png",captureDir,i)
        if Director:captureGameAsync(filename,function(ok)
            pending = false
            assert(ok,"Frame capture failed at " .. i)
            print(string.format("[NPC010] FRAME %04d %.8f",i,moment))
        end) then
            pending = true
            frames = frames+1
            nextFrame = (math.floor(elapsed*fps)+1)/fps
        end
    end
    return false
end)
