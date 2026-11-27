
local D = require("Dora")
local V, Director, App = D.Vec3, D.Director, D.App
local camera = D.Camera3D()
local stage = Director.entry.scene
Director:pushCamera(camera)
Director.clearColor = D.Color(0xffeee5d7)

local function path(name)
    local source = debug.getinfo(1, "S").source
    local folder = source:match("^@(.+[/\\])")
    return folder and folder .. name or name
end

local captureFile = path("frames/capture.flag")
local capture = D.Content:exist(captureFile)
local captureDir = capture and D.Content:load(captureFile):match("^%s*(.-)%s*$") or nil
if capture then assert(Director:beginGameCapture(), "Dora capture is busy") end
local light = D.DirectionalLight3D()
light.color = D.Color3(0xfffaf3)
light.intensity = 1.02
light.angleX, light.angleY = -54, 27
stage:addChild(light)
local ground = assert(D.Model3D(path("ground.glb")), "Missing trial ground")
stage:addChild(ground)

local ids = {"006", "007", "008"}
local actors = {}
local scale = 16 / 33.585
print("[OCCUPATIONS] RUN capture=" .. tostring(capture))
for i, id in ipairs(ids) do
    local actor = assert(D.Model3D(path("npc" .. id .. ".glb")), "GLB unavailable " .. id)
    stage:addChild(actor)
    local lo, hi = actor:getLocalBoundsMin(), actor:getLocalBoundsMax()
    actor.scale = V(scale, scale, scale)
    actor.position = V((i-2)*.99, -lo.y*scale, 0)
    actor.angleY = 180
    local height = (hi.y-lo.y)*scale
    local soles = actor:getWorldBoundsMin().y
    assert(math.abs(lo.y)<.0001 and math.abs(soles)<.0001, "Rest soles do not meet ground " .. id)
    assert(actor.materialCount==1 and math.abs(height-1)<.001, "Unexpected material or common scale " .. id)
    print(string.format("[OCCUPATIONS] LOAD id=%s heightH=%.8f solesY=%.8f scale=%.8f yaw=%d materials=%d Dora=%s",
        id,height,soles,scale,actor.angleY,actor.materialCount,App.version))
    actors[i]=actor
end

local sequence = {
    {at=0, name="Lineup", actor=0, mode="Idle"},
    {at=2.52, name="Farmer", actor=1},
    {at=6.10, name="Merchant", actor=2},
    {at=9.68, name="Smith", actor=3},
    {at=13.26, name="BendCheck", actor=3, mode="BendKnee"},
    {at=15.08, name="WalkCheck", actor=0, mode="Walk"},
    {at=18.25, name="Final", actor=0, mode="Idle"},
}
local rate, fps, total = capture and .28 or 1, 24, 19.93
local current, entered, elapsed, nextFrame, frames = 0,0,0,0,0
local phase, pending = 0, false
local checked = {}

local function play(who, clip, loop)
    local actor = actors[who]
    actor.speed = rate
    local duration = actor:play(clip, loop)
    assert(duration>0,"Clip unavailable " .. ids[who] .. "/" .. clip)
    print(string.format("[OCCUPATIONS] PLAY id=%s clip=%s duration=%.6f stage=%s", ids[who],clip,duration,sequence[current].name))
    checked[ids[who].."/"..clip]=true
end

local function enter(shot)
    for i, actor in ipairs(actors) do
        actor.visible = shot.actor==0 or shot.actor==i
    end
    entered=shot.at
    phase=0
    print(string.format("[OCCUPATIONS] SHOT %s %.6f frame=%d", shot.name,elapsed,frames))
    if shot.mode then
        if shot.actor==0 then
            for i in ipairs(actors) do play(i,shot.mode,true) end
        else
            play(shot.actor,shot.mode,false)
        end
    end
end

local function view(shot, t)
    if shot.actor==0 then
        D.View.fieldOfView = 17.5
        local offset = shot.name=="Lineup" and -.71+.94*math.min(1,t/2.4) or
                       (shot.name=="Final" and .54 or .52)
        camera:lookAt(V(offset,1.85,6.9),V(0,.515,0))
    elseif shot.name=="BendCheck" then
        D.View.fieldOfView = 19
        local x=actors[shot.actor].x
        camera:lookAt(V(x+2.38,1.23,2.37),V(x,.51,0))
    else
        D.View.fieldOfView = 19.2
        local x=actors[shot.actor].x
        local t1=math.min(1,t/3.55)
        local offset=shot.actor==1 and -.37-.57*t1 or .46+.58*t1
        camera:lookAt(V(x+offset,1.22,3.64-.12*t1),V(x,.535,0))
    end
end

Director.entry:schedule(function(dt)
    elapsed=elapsed+dt*rate
    if pending then return false end
    if elapsed>=total then
        for _, id in ipairs(ids) do
            for _, clip in ipairs({"Idle","Talk","Gesture","TurnHead","Walk"}) do
                assert(checked[id.."/"..clip],"Unchecked playback "..id.."/"..clip)
            end
        end
        assert(checked["008/BendKnee"],"Unchecked smith knee")
        print(string.format("[OCCUPATIONS] DONE frames=%d elapsed=%.7f",frames,elapsed))
        if capture then Director:endGameCapture() end
        return true
    end
    if current<#sequence and elapsed>=sequence[current+1].at then
        current=current+1
        enter(sequence[current])
    end
    local shot=sequence[current]
    local playing=elapsed-entered
    view(shot,playing)
    if shot.actor>0 and not shot.mode then
        if phase==0 then play(shot.actor,"Talk",false); phase=1
        elseif phase==1 and playing>=1.13 then play(shot.actor,"Gesture",false); phase=2
        elseif phase==2 and playing>=2.49 then play(shot.actor,"TurnHead",false); phase=3 end
    end
    if capture and elapsed>=nextFrame then
        local i,moment=frames,elapsed
        local name=string.format("%s/frame_%04d.png",captureDir,i)
        if Director:captureGameAsync(name,function(ok)
            pending=false
            assert(ok,"Frame capture failed at "..i)
            print(string.format("[OCCUPATIONS] FRAME %04d %.8f",i,moment))
        end) then
            pending=true
            frames=frames+1
            nextFrame=(math.floor(elapsed*fps)+1)/fps
        end
    end
    return false
end)

