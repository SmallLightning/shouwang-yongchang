local D = require("Dora")
local Director,V = D.Director,D.Vec3
local stage=Director.entry.scene
local camera=D.Camera3D()
Director:pushCamera(camera)
Director.clearColor=D.Color(0xffeee8db)
local dir=debug.getinfo(1,"S").source:match("^@(.+[/\\])")
local function path(s) return (dir or "")..s end
local flag=path("frames/capture.flag")
local capture=D.Content:exist(flag)
local where=capture and D.Content:load(flag):match("^%s*(.-)%s*$")
local rate=capture and .36 or 1
local light=D.DirectionalLight3D()
light.color=D.Color3(0xfffaf0)
light.intensity=.85
light.angleX,light.angleY=-53,27
light.castShadow=true
stage:addChild(light)
stage:addChild(assert(D.Model3D(path("ground.glb"))))

local scale=16/33.52
local assets={"001","002","003","005","011m","011f","004","004map"}
local models={}
for _,tag in ipairs(assets) do
    local m=assert(D.Model3D(path("models/"..tag..".glb")))
    m.scale=V(scale,scale,scale)
    m.angleY=180
    m.visible=false
    m.speed=rate
    stage:addChild(m)
    assert(math.abs(m:getWorldBoundsMin().y)<.0001 and m.materialCount==1)
    local length=m:play("BendKnee",false)
    assert(math.abs(length-2.08)<.00001,tag)
    print(string.format("[KNEE] LOAD %s %s %d %.8f %.8f",tag,D.App.version,m.animationCount,length,m:getWorldBoundsMin().y))
    models[tag]=m
end
local pages={
    {"history","front",{"001","002","003","005"}},
    {"history","back",{"001","002","003","005"}},
    {"elder","front",{"011m","011f"}},
    {"elder","back",{"011m","011f"}},
    {"maps","front",{"004","004map"}},
    {"maps","back",{"004","004map"}},
}
local pageLen=2.38
local elapsed=0
local phase=0
local nextFrame=0
local idx=0
local waiting=false
local phaseStart=0
local active={}
local function setCamera(page)
    local family,angle=page[1],page[2]
    local width=#page[3]
    if angle=="front" then
        if family=="history" then
            camera:lookAt(V(-.43,1.65,7.18),V(0,.47,0))
            D.View.fieldOfView=15.4
        elseif family=="elder" then
            camera:lookAt(V(-.43,1.65,6.34),V(0,.47,0))
            D.View.fieldOfView=15.2
        else
            camera:lookAt(V(-.7,1.65,4.70),V(0,.47,0))
            D.View.fieldOfView=17.5
        end
    else
        camera:lookAt(V(width==4 and 3.0 or 2.8,1.5,width==4 and -5.75 or -4.15),V(0,.46,0))
        D.View.fieldOfView=width==4 and 17.5 or 16
    end
end
if capture then assert(Director:beginGameCapture()) end
Director.entry:schedule(function(dt)
    elapsed=elapsed+dt*rate
    if waiting then return false end
    local now=math.floor(elapsed/pageLen)+1
    if now>#pages then
        if capture then Director:endGameCapture() end
        print(string.format("[KNEE] DONE %d %.8f",idx,elapsed))
        return true
    end
    local page=pages[now]
    if phase~=now then
        phase=now
        phaseStart=elapsed
        for _,m in pairs(models) do m.visible=false end
        active=page[3]
        local spacing=#active==4 and .57 or .82
        for j,tag in ipairs(active) do
            local m=models[tag]
            m.position=V((j-(#active+1)*.5)*spacing,0,0)
            m.visible=true
            assert(m:play("BendKnee",false)>0)
        end
        setCamera(page)
        nextFrame=elapsed+.07
        print(string.format("[KNEE] SHOT %s %s %d %.8f",page[1],page[2],idx,elapsed))
    end
    if capture and elapsed>=nextFrame then
        local n,t=idx,elapsed-phaseStart
        local phase_times={}
        for i,tag in ipairs(active) do phase_times[i]=string.format("%.8f",models[tag].elapsed) end
        local dst=string.format("%s/frame_%04d.png",where,n)
        if Director:captureGameAsync(dst,function(ok)
            waiting=false
            assert(ok,dst)
            print(string.format("[KNEE] FRAME %s %s %d %.8f",page[1],page[2],n,t))
            print(string.format("[KNEE] PHASE %d %s",n,table.concat(phase_times,",")))
        end) then
            waiting=true
            idx=idx+1
            nextFrame=elapsed+1/40
        end
    end
    return false
end)
