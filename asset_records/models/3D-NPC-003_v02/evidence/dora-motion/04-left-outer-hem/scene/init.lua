local D=require("Dora")
local Director,V=D.Director,D.Vec3
local stage=Director.entry.scene
local camera=D.Camera3D()
Director:pushCamera(camera)
Director.clearColor=D.Color(0xffeee8db)
local folder=debug.getinfo(1,"S").source:match("^@(.+[/\\])")
local function path(s) return (folder or "")..s end
local flag=path("frames/capture.flag")
local capture=D.Content:exist(flag)
local where=capture and D.Content:load(flag):match("^%s*(.-)%s*$")
local rate=capture and .34 or 1
local l=D.DirectionalLight3D()
l.color=D.Color3(0xfffaf0)
l.intensity=.85
l.angleX,l.angleY=-53,27
l.castShadow=true
stage:addChild(l)
stage:addChild(assert(D.Model3D(path("ground.glb"))))
local scale=16/33.52
local order={"003","004","004map"}
local modes={{"full","before"},{"full","after"},{"cut","before"},{"cut","after"}}
local stage_models={}
local pageLen=2.36
for i,run in ipairs(modes) do
    local kind,version=run[1],run[2]
    local dir=(kind=="cut" and "cut_" or "")..version
    local lane={}
    local spacing=kind=="full" and .62 or .29
    for j,tag in ipairs(order) do
        local m=assert(D.Model3D(path(dir.."/"..tag..".glb")))
        m.scale=V(scale,scale,scale)
        m.position=V((j-2)*spacing,0,0)
        m.angleY=180
        m.visible=false
        m.speed=rate
        stage:addChild(m)
        assert(m.materialCount==1)
        local duration=m:play("BendKnee",false)
        local walk=m:play("Walk",true)
        assert(math.abs(duration-2.08)<.00001 and walk>0)
        m:stop()
        print(string.format("[HEM] LOAD %s %s %s %s %.8f %.8f",kind,version,tag,D.App.version,duration,walk))
        lane[#lane+1]=m
    end
    stage_models[i]=lane
end
local step=0
local elapsed=0
local nextFrame=0
local start=0
local n=0
local waiting=false
local visible=nil
local function set(n)
    if visible then
        for _,m in ipairs(visible) do m.visible=false end
    end
    local mode=modes[n]
    if mode[1]=="full" then
        camera:lookAt(V(2.8,1.50,-4.15),V(0,.46,0))
        D.View.fieldOfView=20
    else
        camera:lookAt(V(-.83,.58,-1.55),V(0,.235,0))
        D.View.fieldOfView=32
    end
    visible=stage_models[n]
    for _,m in ipairs(visible) do
        m.visible=true
        assert(m:play("BendKnee",false)>0)
    end
    print(string.format("[HEM] SHOT %s %s %d %.8f",mode[1],mode[2],n,elapsed))
end
if capture then assert(Director:beginGameCapture()) end
Director.entry:schedule(function(dt)
    elapsed=elapsed+dt*rate
    if waiting then return false end
    local k=math.floor(elapsed/pageLen)+1
    if k>#modes then
        if capture then Director:endGameCapture() end
        print(string.format("[HEM] DONE %d %.8f",n,elapsed))
        return true
    end
    if k~=step then
        step=k
        set(step)
        start=elapsed
        nextFrame=elapsed+.065
    end
    if capture and elapsed>=nextFrame then
        local mode=modes[step]
        local index,t,mt=n,elapsed-start,visible[1].elapsed
        local file=string.format("%s/frame_%04d.png",where,index)
        if Director:captureGameAsync(file,function(ok)
            waiting=false
            assert(ok,file)
            print(string.format("[HEM] FRAME %s %s %d %.8f %.8f",mode[1],mode[2],index,t,mt))
        end) then
            n=n+1
            waiting=true
            nextFrame=elapsed+1/42
        end
    end
    return false
end)
