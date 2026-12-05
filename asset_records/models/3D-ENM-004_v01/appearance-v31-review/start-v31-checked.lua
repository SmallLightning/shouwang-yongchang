local D = require("Dora")
local V, director = D.Vec3, D.Director
local scene = director.entry.scene
local dir = D.Path(D.Content.assetPath,"SmokeAssets","enm004-transition-v31-checked")
D.App.devMode = false
D.App.winSize = D.Size(720,576)
director.clearColor = D.Color(0xffeae3d7)
local camera = D.Camera3D()
director:pushCamera(camera)
local light = D.DirectionalLight3D()
light.color,light.intensity = D.Color3(0xfffff2),.92
light.angleX,light.angleY,light.castShadow = -47,29,false
scene:addChild(light)
scene:addChild(assert(D.Model3D(D.Path(dir,"ground.glb"))))
local m = assert(D.Model3D(D.Path(dir,"character.glb")))
local size = 16/33.585
m.scale = V(size,size,size)
m.angleY = 180
scene:addChild(m)
local tune = dofile(D.Path(dir,"root-config.lua"))
local start = "Walk_Start_DRAFT"
print(string.format("[START] BOOT Dora=%s clips=%d modelScale=%.9f",D.App.version,m.animationCount,size))
for i=0,m.animationCount-1 do print("[START] CLIP "..m:getAnimationName(i)) end

local jobs = {
    {id="UNCAPTURED",trigger=.30,root=true,render=false},
    {id="HARD_CUT",trigger=.30,hard=true,render=true},
    {id="NEUTRAL_START",trigger=0,render=true},
    {id="SIDE_TRAVEL",trigger=.30,root=true,render=true},
    {id="GAME_TRAVEL",trigger=.47,root=true,render=true,game=true},
}

local function place(p)
    m.position = V(0,0,p)
end

local function offset(job,progress)
    if not job.root then return 0 end
    return tune.distance * math.min(1,math.max(0,progress/tune.duration))^tune.exponent
end

local function poseCamera(job)
    if job.game then
        D.View.fieldOfView = 27
        camera:lookAt(V(2.90,2.40,-2.90),V(0,.43,.16))
    else
        D.View.fieldOfView = 27
        camera:lookAt(V(3.55,1.05,.63),V(0,.48,.15))
    end
end

local nextJob, phase, warm, frame, mid = 1,"warm",0,0,0
local function observe(job, label)
    print(string.format("[START] POSE %s %s %.8f %.8f",job.id,label,m.elapsed,m.position.z))
end

local function checkpoint(job,label,resumeTo,freeze)
    observe(job,label)
    phase = resumeTo
    if not job.render then return end
    if freeze then m:pause() end
    local file = job.id.."_"..label..".png"
    phase = "capturing"
    assert(director:captureGameAsync(D.Path(dir,"frames",file),function(ok,_,extent)
        assert(ok)
        print(string.format("[START] FRAME %s elapsed=%.8f root=%.8f %dx%d",file,m.elapsed,m.position.z,extent.width,extent.height))
        phase = resumeTo
    end))
end

local function playing(name,loop)
    local length = m:play(name,loop)
    assert(length>0,"unavailable clip "..name)
    if m.paused then m:resume() end
    return length
end

local function advance(job)
    nextJob,phase=nextJob+1,"setup"
    print("[START] END "..job.id)
end

assert(director:beginGameCapture())
director.entry:schedule(function()
    local j=jobs[nextJob]
    if not j then
        director:endGameCapture()
        print("[START] DONE "..#jobs)
        D.App:shutdown()
        return true
    end
    if phase == "warm" then
        warm=warm+1
        if warm>=20 then phase="setup" end
    elseif phase == "setup" then
        m:stop()
        m.speed=1
        place(0)
        poseCamera(j)
        playing("Idle",true)
        phase="wait_idle"
    elseif phase == "wait_idle" and m.elapsed>=j.trigger then
        checkpoint(j,"IDLE_BEFORE","act",true)
    elseif phase == "act" then
        frame,mid=0,0
        if j.hard then
            playing("Walk",true)
            phase="after_hard_cut"
        else
            playing(start,false)
            phase="start_first"
        end
    elseif phase == "after_hard_cut" and m.elapsed>0 then
        checkpoint(j,"WALK_FIRST","finish_job",true)
    elseif phase == "start_first" and m.elapsed>0 then
        place(offset(j,m.elapsed))
        checkpoint(j,"START_FIRST","move",true)
    elseif phase == "move" then
        if m.paused then m:resume() end
        frame=frame+1
        place(offset(j,m.elapsed))
        if not j.render then observe(j,"SIM_"..frame) end
        if mid==0 and m.elapsed>=.22 then
            mid=1
            checkpoint(j,"START_SWING","move",true)
        elseif mid==1 and m.elapsed>=.47 then
            mid=2
            checkpoint(j,"START_PLANT","move",true)
        elseif mid==2 and m.elapsed>=tune.duration*.875 then
            mid=3
            checkpoint(j,"START_LANDED","move",true)
        elseif not m.playing then
            place(j.root and tune.distance or 0)
            checkpoint(j,"START_END","begin_walk",false)
        end
    elseif phase == "begin_walk" then
        playing("Walk",true)
        phase="after_walk"
    elseif phase == "after_walk" and m.elapsed>0 then
        if j.root then place(tune.distance+tune.speed*m.elapsed) end
        checkpoint(j,"WALK_FIRST","finish_job",true)
    elseif phase == "finish_job" then
        advance(j)
    end
    return false
end)
