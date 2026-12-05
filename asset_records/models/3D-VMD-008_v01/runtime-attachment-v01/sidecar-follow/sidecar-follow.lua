local D = require("Dora")
local V, director = D.Vec3, D.Director
local stage = director.entry.scene
local base = D.Path(D.Content.assetPath,"SmokeAssets","attachment-probe-v01")
local folder = D.Path(base,"follow-fixture")
local track = assert(load(D.Content:load(D.Path(folder,"hand_track.lua")),"hand_track"))()
local function newModel(path)
    return assert(D.Model3D(path), path)
end
D.App.devMode = false
D.App.winSize = D.Size(960,720)
director.clearColor = D.Color(0xffe6e0d7)
local camera = D.Camera3D()
director:pushCamera(camera)
camera:lookAt(V(0,1.06,4.3),V(0,1.06,0))
D.View.fieldOfView = 34
local lamp = D.DirectionalLight3D()
lamp.color, lamp.intensity = D.Color3(0xffffff),1
lamp.angleX,lamp.angleY = -42,28
stage:addChild(lamp)

local actor = newModel(D.Path(folder,"archer-skinned-control.glb"))
stage:addChild(actor)
actor.angleY = 180
local probe = newModel(D.Path(base,"hand_right.glb"))
stage:addChild(probe)

local function interpolate(elapsed)
    local frames = track.Walk
    local tick = math.max(0,math.min((#frames-1),elapsed*track.rate))
    local before = math.min(math.floor(tick)+1,#frames-1)
    local weight = tick+1-before
    local a,b = frames[before],frames[before+1]
    return V(a[1]+(b[1]-a[1])*weight,a[2]+(b[2]-a[2])*weight,a[3]+(b[3]-a[3])*weight)
end

local function driveProbe(elapsed)
    local pos = actor:convertToWorldSpace(interpolate(elapsed))
    probe.position = V(pos.x-0.20,pos.y,pos.z)
    return probe:convertToWorldSpace(V(0,0,0))
end

local attempts={ {name="FOLLOW_01",at=0.13},{name="FOLLOW_02",at=0.31},
    {name="FOLLOW_03",at=0.55},{name="FOLLOW_04",at=0.78},{name="DETACHED",at=0.78,detach=true} }
local index,pending = 1,false
local length = actor:play("Walk",true)
assert(math.abs(length-1)<1e-4,"unexpected Walk duration")
print("[BFOLLOW] BOOT " .. D.App.version)
assert(director:beginGameCapture(),"capture unavailable")

director.entry:schedule(function()
    if index > #attempts then
        director:endGameCapture()
        print("[BFOLLOW] DONE")
        D.App:shutdown()
        return true
    end
    if pending then return false end
    local info = attempts[index]
    local t = actor.elapsed
    if not info.detach then driveProbe(t) end
    if t < info.at then return false end
    pending = true
    actor:pause()
    t = actor.elapsed
    if info.detach then
        probe:removeFromParent()
        assert(probe.parent == nil, "external probe wasn't detached")
        print(string.format("[BFOLLOW] DETACH %.6f",t))
    else
        local p = driveProbe(t)
        print(string.format("[BFOLLOW] POS %s %.6f %.7f %.7f %.7f",info.name,t,p.x,p.y,p.z))
    end
    assert(director:captureGameAsync(D.Path(folder,info.name .. ".png"),function(ok,clock,size)
        assert(ok,"capture failed: " .. info.name)
        print(string.format("[BFOLLOW] FRAME %s %.6f %.6f %dx%d",info.name,t,clock,size.width,size.height))
        if index < 4 then actor:resume() end
        index=index+1
        pending=false
    end))
    return false
end)
