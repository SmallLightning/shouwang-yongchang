local D = require("Dora")
local V, Director = D.Vec3, D.Director
local camera = D.Camera3D()
local stage = Director.entry.scene
Director:pushCamera(camera)
Director.clearColor = D.Color(0xffe9e3d7)

local function path(name)
    local folder = debug.getinfo(1, "S").source:match("^@(.+[/\\])")
    return folder and folder .. name or name
end

local flag = path("frames/capture.flag")
local capture = D.Content:exist(flag)
local captureDir = capture and D.Content:load(flag):match("^%s*(.-)%s*$") or nil
local ground = assert(D.Model3D(path("ground.glb")), "Ground unavailable")
stage:addChild(ground)
local light = D.DirectionalLight3D()
light.color = D.Color3(0xfff8f0)
light.intensity = .88
light.angleX, light.angleY = -52, 26
light.castShadow = true
stage:addChild(light)

local scale, rate = 1/2.095, capture and .37 or 1
local cast = {
    {key="relaxed",x=-.58}, {key="rod",x=0}, {key="tray",x=.58},
    {key="rod_bare",x=0,hidden=true},{key="tray_bare",x=.58,hidden=true},
}
local actors = {}
for _, row in ipairs(cast) do
    local actor = assert(D.Model3D(path(row.key..".glb")), "Asset failed " .. row.key)
    stage:addChild(actor)
    actor.scale, actor.position, actor.angleY = V(scale,scale,scale),V(row.x,0,0),180
    actor.speed,actor.visible = rate, not row.hidden
    local lo,hi = actor:getLocalBoundsMin(),actor:getLocalBoundsMax()
    local sole = actor:getWorldBoundsMin().y
    assert(math.abs(sole)<.0001 and math.abs((hi.y-lo.y)*scale-1)<.0001)
    assert(actor.materialCount==1)
    actors[row.key]=actor
    print(string.format("[SHR003] LOAD %s Dora=%s height=%.8f sole=%.8f yaw=%d materials=%d",
          row.key,D.App.version,(hi.y-lo.y)*scale,sole,actor.angleY,actor.materialCount))
end

if capture then assert(Director:beginGameCapture(), "Dora capture busy") end
local elapsed,nextFrame,frames=0,0,0
local phase,pending,complete=nil,false,false
local walkAt=nil

local function play(id,clip,loop,speed)
    local actor=actors[id]
    actor.speed=rate*(speed or 1)
    local duration=actor:play(clip,loop)
    assert(duration>0,id .. " failed " .. clip)
    print(string.format("[SHR003] PLAY %s %s %.6f",id,clip,duration))
end

local function moment(name)
    if phase==name then return false end
    phase=name
    print(string.format("[SHR003] SHOT %s %.8f %d",name,elapsed,frames))
    return true
end

local function take(t)
    if t < 2 then
        if moment("Stand") then
            for _,id in ipairs({"relaxed","rod","tray"}) do play(id,"Idle",true) end
        end
        D.View.fieldOfView=14.7
        camera:lookAt(V(-.72,1.43,5.05),V(0,.51,0))
    elseif t < 5.3 then
        if moment("Wrist") then
            for _,id in ipairs({"relaxed","rod","tray"}) do play(id,"WristFit",false,.57) end
        end
        D.View.fieldOfView=13.5
        camera:lookAt(V(-.97,1.20,3.54),V(-.045,.51,.17))
    elseif t < 8.1 then
        if moment("Props") then
            actors.relaxed.visible=false
            play("rod","WristFit",false,.77)
            play("tray","WristFit",false,.77)
        end
        D.View.fieldOfView=13.2
        camera:lookAt(V(-.74,.91,2.66),V(.22,.48,.20))
    else
        if moment("Walk") then
            actors.relaxed.visible=true
            actors.rod.visible,actors.tray.visible=false,false
            actors.relaxed.position=V(0,0,0)
            walkAt=elapsed
            play("relaxed","Walk",true)
        end
        local z=math.max(0,t-walkAt)*.48276
        actors.relaxed.position=V(0,0,z)
        D.View.fieldOfView=18.5
        camera:lookAt(V(-1.67,1.31,3.64+z*.33),V(0,.49,.28+z*.63))
    end
end

Director.entry:schedule(function(dt)
    elapsed=elapsed+dt*rate
    if pending then return false end
    if complete then return true end
    if elapsed >= 10.9 then
        if capture then Director:endGameCapture() end
        play("rod_bare","WristFit",false)
        play("tray_bare","WristFit",false)
        play("relaxed","Talk",false)
        print(string.format("[SHR003] DONE frames=%d t=%.8f z=%.8f",frames,elapsed,actors.relaxed.position.z))
        complete=true
        return true
    end
    take(elapsed)
    if capture and elapsed>=nextFrame then
        local frame,t=frames,elapsed
        local target=string.format("%s/frame_%04d.png",captureDir,frame)
        if Director:captureGameAsync(target,function(ok)
            pending=false
            assert(ok,"Frame capture failed " .. frame)
            print(string.format("[SHR003] FRAME %04d %.8f",frame,t))
        end) then
            pending=true
            frames=frames+1
            nextFrame=(math.floor(elapsed*24)+1)/24
        end
    end
    return false
end)

