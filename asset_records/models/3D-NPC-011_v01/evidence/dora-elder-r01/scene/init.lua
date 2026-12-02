local D = require("Dora")
local V, Director = D.Vec3, D.Director
local camera = D.Camera3D()
local stage = Director.entry.scene
Director:pushCamera(camera)
Director.clearColor = D.Color(0xffeee5d7)

local function path(name)
    local folder = debug.getinfo(1, "S").source:match("^@(.+[/\\])")
    return folder and folder .. name or name
end

local flag = path("frames/capture.flag")
local capture = D.Content:exist(flag)
local captureDir = capture and D.Content:load(flag):match("^%s*(.-)%s*$") or nil
local light = D.DirectionalLight3D()
light.color = D.Color3(0xfffaf3)
light.intensity = .85
light.angleX, light.angleY = -56, 29
light.castShadow = true
stage:addChild(light)
local ground = assert(D.Model3D(path("ground.glb")), "Ground unavailable")
local marks = assert(D.Model3D(path("marks.glb")), "Lane markers unavailable")
stage:addChild(ground)
stage:addChild(marks)

local scale = 16/33.520
local rate = capture and .29 or 1
local actors = {
    {id="m", x=-.47, height=31.45, period=1.68, sweep=2.64},
    {id="f", x= .47, height=28.35, period=1.80, sweep=2.32},
}
print("[ELDER011] RUN capture=" .. tostring(capture))
for _, data in ipairs(actors) do
    local actor = assert(D.Model3D(path("npc011" .. data.id .. ".glb")), "NPC-011 " .. data.id .. " unavailable")
    stage:addChild(actor)
    actor.scale = V(scale,scale,scale)
    actor.position = V(data.x,0,0)
    actor.angleY = 180
    actor.speed = rate
    local lo,hi = actor:getLocalBoundsMin(),actor:getLocalBoundsMax()
    local sole = actor:getWorldBoundsMin().y
    local h = (hi.y-lo.y)*scale
    assert(math.abs(lo.y)<.0001 and math.abs(sole)<.0001, "No floor alignment for " .. data.id)
    assert(math.abs(h-data.height/33.520)<.0001 and actor.materialCount==1, "Height or material: " .. data.id)
    data.speed = data.sweep/(.685*data.period*33.520)
    data.actor = actor
    print(string.format("[ELDER011] LOAD %s Dora=%s hH=%.8f soleY=%.8f scale=%.8f yaw=%d materials=%d vHps=%.8f",
          data.id,D.App.version,h,sole,scale,actor.angleY,actor.materialCount,data.speed))
end
if capture then assert(Director:beginGameCapture(), "Dora capture is busy") end

local cut, endVideo, fps = 3.30, 10.50, 24
local elapsed,nextFrame,frames,nextTrack = 0,0,0,0
local pending,mode,cameraShot,finished = false,nil,nil,false
local walkAt,talkAt = nil,nil
local played={}

local function play(clip,loop)
    for _,data in ipairs(actors) do
        local seconds=data.actor:play(clip,loop)
        assert(seconds>0, "Clip unavailable " .. data.id .. "/" .. clip)
        if clip=="Walk" then
            assert(math.abs(seconds-data.period)<.001, "Wrong walk clip")
        end
        played[data.id .. "/" .. clip]=true
        print(string.format("[ELDER011] PLAY %s %s %.6f",data.id,clip,seconds))
    end
    mode=clip
end

local function cameraView(t)
    if t<cut then
        D.View.fieldOfView=15.3
        camera:lookAt(V(0,1.83,5.47),V(0,.445,0))
    else
        D.View.fieldOfView=12.9
        camera:lookAt(V(-2.74,2.55,6.54),V(0,.46,.22))
    end
end

Director.entry:schedule(function(dt)
    elapsed=elapsed+dt*rate
    if pending then return false end
    if finished then return true end
    if not mode then play("Idle",true) end
    if elapsed>=cut and not walkAt then
        walkAt=elapsed
        play("Walk",true)
    end
    if elapsed<endVideo then
        local shot=walkAt and "Walk" or "Stand"
        if shot~=cameraShot then
            print(string.format("[ELDER011] SHOT %s %.8f frame=%d",shot,elapsed,frames))
            cameraShot=shot
        end
        local z0,z1=0,0
        if walkAt then
            local t=elapsed-walkAt
            for _,data in ipairs(actors) do
                data.actor.position=V(data.x,0,t*data.speed)
            end
            z0,z1=actors[1].actor.position.z,actors[2].actor.position.z
            assert(z0>=z1 and actors[1].actor.position.y==0 and actors[2].actor.position.y==0)
            if elapsed>=nextTrack then
                print(string.format("[ELDER011] TRACK %.8f %.8f %.8f",t,z0,z1))
                nextTrack=elapsed+.46
            end
        end
        cameraView(elapsed)
        if capture and elapsed>=nextFrame then
            local idx,moment=frames,elapsed
            local filename=string.format("%s/frame_%04d.png",captureDir,idx)
            if Director:captureGameAsync(filename,function(ok)
                pending=false
                assert(ok,"Native frame failed at "..idx)
                print(string.format("[ELDER011] FRAME %04d %.8f %.8f %.8f",idx,moment,z0,z1))
            end) then
                pending=true
                frames=frames+1
                nextFrame=(math.floor(elapsed*fps)+1)/fps
            end
        end
    elseif not talkAt then
        talkAt=elapsed
        if capture then Director:endGameCapture() end
        play("Talk",false)
    elseif elapsed>=talkAt+1.65 then
        for _,id in ipairs({"m","f"}) do
            for _,clip in ipairs({"Idle","Walk","Talk"}) do
                assert(played[id.."/"..clip], "Missing playback check")
            end
        end
        print(string.format("[ELDER011] DONE frames=%d elapsed=%.8f",frames,elapsed))
        finished=true
        return true
    end
    return false
end)
