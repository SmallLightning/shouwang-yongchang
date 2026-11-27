local D = require("Dora")
local V, Director, App = D.Vec3, D.Director, D.App
local stage = Director.entry.scene
local camera = D.Camera3D()
Director:pushCamera(camera)
Director.clearColor = D.Color(0xffefe8da)
local function path(name)
    local source = debug.getinfo(1, "S").source
    local folder = source:match("^@(.+[/\\])")
    return folder and folder .. name or name
end
local capture = D.Content:exist(path("frames/capture.flag"))
if capture then assert(Director:beginGameCapture(), "Dora capture is busy") end
local light = D.DirectionalLight3D()
light.color = D.Color3(0xfffaf2)
light.intensity = 1.02
light.angleX, light.angleY = -52, 24
stage:addChild(light)
local ground = assert(D.Model3D(path("ground.glb")))
stage:addChild(ground)
print("[RESIDENTS] RUN capture=" .. tostring(capture))
local actors = {}
local ids = {"005", "001", "002", "003"}
local scale = 16 / 33.585
for index, id in ipairs(ids) do
    local figure = assert(D.Model3D(path("npc" .. id .. ".glb")), "GLB unavailable " .. id)
    stage:addChild(figure)
    local low, high = figure:getLocalBoundsMin(), figure:getLocalBoundsMax()
    figure.scale = V(scale, scale, scale)
    figure.position = V((index - 2.5) * 1.06, -low.y * scale, 0)
    assert(math.abs(low.y) < 0.0001 and math.abs(figure:getWorldBoundsMin().y) < 0.0001,
           "Rest soles do not meet Y=0 for " .. id)
    assert(figure.materialCount == 1, "Expected one packed atlas material for " .. id)
    figure.angleY = 180
    local h = (high.y - low.y) * scale
    assert(h > .994 and h < 1.006, "Unexpected common scale for " .. id)
    print(string.format("[RESIDENTS] LOAD id=%s heightH=%.8f solesY=%.8f scale=%.8f yaw=%d materials=%d Dora=%s",
        id, h, figure:getWorldBoundsMin().y, scale, figure.angleY, figure.materialCount, App.version))
    actors[index] = figure
end
local timeline = {
    {at=0, name="Lineup", look=0},
    {at=3.12, name="Boatman", look=1},
    {at=6.37, name="WangPei", look=2},
    {at=9.62, name="WangDe", look=3},
    {at=12.87, name="WangShugao", look=4},
    {at=16.12, name="WalkCheck", look=-1},
    {at=18.58, name="Final", look=0},
}
local rate, fps, total = capture and .28 or 1, 24, 20.02
local index, stageAt, elapsed, nextFrame, frame = 0,0,0,0,0
local pending, finished = false, false
local substage, counts = 0, {}
local function play(n,name,loop)
    local actor = actors[n]
    actor.speed = rate
    local len = actor:play(name,loop)
    assert(len>0,"Clip unavailable " .. ids[n] .. "/" .. name)
    print(string.format("[RESIDENTS] PLAY id=%s clip=%s duration=%.6f stage=%s",ids[n],name,len,timeline[index].name))
    counts[ids[n].."/"..name]=true
    return len
end
local function enter(shot)
    for actorIndex, figure in ipairs(actors) do
        figure.visible = shot.look <= 0 or shot.look == actorIndex
    end
    stageAt = shot.at
    substage = 0
    print(string.format("[RESIDENTS] SHOT %s %.6f frame=%d",shot.name,elapsed,frame))
    if shot.look <= 0 then
        for n in ipairs(actors) do play(n,shot.look == -1 and "Walk" or "Idle",true) end
    end
end
local function viewShot(shot,localT)
    if shot.look==0 then
        D.View.fieldOfView = 17.8
        local side = shot.name=="Final" and .88 or -.90+math.min(1,localT/2.8)*1.64
        camera:lookAt(V(side,1.92,8.28),V(0,.51,0))
    elseif shot.look==-1 then
        D.View.fieldOfView = 17.8
        camera:lookAt(V(.78,1.69,8.3),V(0,.49,0))
    else
        local target = actors[shot.look].x
        D.View.fieldOfView = 18.9
        local n = shot.look
        local drift = math.min(1,localT/3.10)
        -- The background neighbors are deliberately outside a close shot's center.
        local x = target + (n==1 and -.20+.25*drift or .50+.55*drift)
        camera:lookAt(V(x,1.22,3.69-.21*drift),V(target,.55,0))
    end
end
Director.entry:schedule(function(dt)
    if finished then return true end
    elapsed = elapsed + dt * rate
    if pending then return false end
    if elapsed >= total then
        for _,id in ipairs(ids) do
            for _,n in ipairs({"Idle","Talk","Gesture","Walk","TurnHead"}) do
                assert(counts[id.."/"..n],"Unchecked playback " .. id .. "/" .. n)
            end
        end
        print(string.format("[RESIDENTS] DONE frames=%d elapsed=%.7f",frame,elapsed))
        if capture then Director:endGameCapture() end
        finished=true
        return true
    end
    if index < #timeline and elapsed >= timeline[index+1].at then
        index=index+1
        enter(timeline[index])
    end
    local shot=timeline[index]
    local t=elapsed-stageAt
    viewShot(shot,t)
    if shot.look>0 then
        if substage==0 then
            play(shot.look,"Talk",false); substage=1
        elseif substage==1 and t>=1.24 then
            play(shot.look,"Gesture",false); substage=2
        elseif substage==2 and t>=2.79 then
            play(shot.look,"TurnHead",false); substage=3
        end
    end
    if capture and elapsed >= nextFrame then
        local ix,moment=frame,elapsed
        local file=path(string.format("frames/frame_%04d.png",ix))
        if Director:captureGameAsync(file,function(ok)
            pending=false
            assert(ok,"Frame capture failed at "..ix)
            print(string.format("[RESIDENTS] FRAME %04d %.8f",ix,moment))
        end) then
            pending=true
            frame=frame+1
            nextFrame=(math.floor(elapsed*fps)+1)/fps
        end
    end
    return false
end)

