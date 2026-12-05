local D = require("Dora")
local V, director = D.Vec3, D.Director
local dir = D.Path(D.Content.assetPath, "SmokeAssets", "b-first-wave-review20")
D.App.devMode = false
D.App.winSize = D.Size(1080,720)
director.clearColor = D.Color(0xffeae3d7)
local stage = director.entry.scene
local camera = D.Camera3D()
director:pushCamera(camera)
local light = D.DirectionalLight3D()
light.color, light.intensity = D.Color3(0xfffff2), .88
light.angleX, light.angleY, light.castShadow = -47, 29, false
stage:addChild(light)
stage:addChild(assert(D.Model3D(D.Path(dir,"ground.glb"))))

local order = {"SOL001","SOL002","SOL003","ENM001"}
local models, phases = {}, {}
local scale = 16/33.585
for _,name in ipairs(order) do
    local m = assert(D.Model3D(D.Path(dir,name..".glb")))
    m.scale, m.angleY, m.speed = V(scale,scale,scale),180,.2
    stage:addChild(m)
    assert(m.materialCount==1)
    print(string.format("[B20] LOAD %s bottom=%.8f top=%.8f",name,m:getWorldBoundsMin().y,m:getWorldBoundsMax().y))
    models[name]=m
end
local function show(name)
    for key,m in pairs(models) do
        m.position=key==name and V(0,0,0) or V(0,-32,0)
    end
end
local views={
    {"FRONT",0,2.30,.49,.49,31}, {"LEFT",90,2.30,.49,.49,31},
    {"RIGHT",-90,2.30,.49,.49,31}, {"BACK",180,2.30,.49,.49,31},
    {"OBLIQUE",34,2.32,.68,.49,31}, {"HEAD",0,1.20,.85,.82,25},
    {"HIGH8",24,5.17,8,.34,50},
}
local function look(view)
    local a=math.rad(view[2])
    camera:lookAt(V(view[3]*math.sin(a),view[4],view[3]*math.cos(a)),V(0,view[5],0))
    D.View.fieldOfView=view[6]
end
local jobs={}
for _,view in ipairs(views) do
    jobs[#jobs+1]={name="EMPTY",view=view,clip="Idle"}
    for _,name in ipairs(order) do jobs[#jobs+1]={name=name,view=view,clip="Idle"} end
end
for _,name in ipairs({"SOL003","ENM001"}) do
    jobs[#jobs+1]={name=name,view=views[1],clip="StanceDraft",time=.48,suffix="_STANCE"}
end

local index,state,warm = 1,"idleStart",24
assert(director:beginGameCapture())
director.entry:schedule(function()
    if warm>0 then warm=warm-1; return false end
    if state=="idleStart" then
        show(nil)
        for _,name in ipairs(order) do assert(models[name]:play("Idle",true)>.30) end
        state="idlePose"
    elseif state=="idlePose" then
        for _,name in ipairs(order) do
            local m=models[name]
            if not phases[name] and m.elapsed>=.298 then
                m:pause()
                phases[name]=m.elapsed
                assert(math.abs(m.elapsed-.30)<.006)
                print(string.format("[B20] IDLE %s %.8f",name,m.elapsed))
            end
            if not phases[name] then return false end
        end
        state="setup"
    elseif index > #jobs then
        director:endGameCapture()
        print("[B20] DONE jobs="..#jobs.." Dora="..D.App.version)
        D.App:shutdown()
        return true
    else
        local job=jobs[index]
        if state=="setup" then
            show(job.name)
            look(job.view)
            if job.time then
                local m=models[job.name]
                m:stop()
                assert(m:play(job.clip,false)>job.time)
                state="stancePose"
            else state="settle" end
        elseif state=="stancePose" then
            local m=models[job.name]
            if m.elapsed>=job.time-.002 then
                m:pause()
                assert(math.abs(m.elapsed-job.time)<.006)
                print(string.format("[B20] STANCE %s %.8f",job.name,m.elapsed))
                state="settle"
            end
        elseif state=="settle" then
            state="capture"
        elseif state=="capture" then
            local file=job.name.."_"..job.view[1]..(job.suffix or "")..".png"
            state="pending"
            assert(director:captureGameAsync(D.Path(dir,"frames",file),function(ok,_,size)
                assert(ok,file)
                print(string.format("[B20] FRAME %s %dx%d",file,size.width,size.height))
                index,state=index+1,"setup"
            end))
        end
    end
    return false
end)
