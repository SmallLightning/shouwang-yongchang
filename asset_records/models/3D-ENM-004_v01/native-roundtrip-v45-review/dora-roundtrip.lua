local D = require("Dora")
local V, director = D.Vec3, D.Director
local dir = D.Path(D.Content.assetPath, "SmokeAssets", "enm004-v45-native-roundtrip")
D.App.devMode = false
D.App.winSize = D.Size(1080,720)
director.clearColor = D.Color(0xffeae3d7)
local scene = director.entry.scene
local camera = D.Camera3D()
director:pushCamera(camera)
local light = D.DirectionalLight3D()
light.color, light.intensity = D.Color3(0xfffff2), .88
light.angleX, light.angleY, light.castShadow = -47, 29, false
scene:addChild(light)
scene:addChild(assert(D.Model3D(D.Path(dir,"ground.glb"))))
local models = {}
local scale = 16/33.585
for i, file in ipairs({"v45.glb", "repacked.glb"}) do
    local m = assert(D.Model3D(D.Path(dir,file)))
    m.scale, m.angleY, m.speed = V(scale,scale,scale), 180, .2
    scene:addChild(m)
    assert(m.materialCount == 1)
    models[i] = m
    print(string.format("[NATIVE] LOAD %s floor=%.8f top=%.8f",file,m:getWorldBoundsMin().y,m:getWorldBoundsMax().y))
end
local function show(role)
    local kept, parked = models[role], models[3-role]
    kept.position, parked.position = V(0,0,0), V(0,-32,0)
end
local jobs = {
    {"IDLE","Idle",.30,0,.65,2.5},
    {"WALK","Walk",.55,1.0,.8,2.4},
    {"BEND","DeepBend",.50,1.0,.8,2.4},
    {"RAMP","Ramp_Stop_Entry_DRAFT",.55,1.4,.8,2.4},
    {"STEP","Low_Step_Transfer_Trace_DRAFT",.21667,1.4,.8,2.4},
}
local index, role, state, warm = 1, 1, "setup", 24
local phases
assert(director:beginGameCapture())
director.entry:schedule(function()
    if warm > 0 then warm=warm-1; return false end
    if index > #jobs then
        director:endGameCapture()
        print("[NATIVE] DONE pairs="..#jobs.." Dora="..D.App.version)
        D.App:shutdown()
        return true
    end
    local j = jobs[index]
    if state == "setup" then
        camera:lookAt(V(j[4],j[5],j[6]),V(0,.49,0))
        D.View.fieldOfView = 30
        show(1)
        for _, m in ipairs(models) do m:stop(); assert(m:play(j[2],true)>j[3]) end
        phases={}
        state="play"
    elseif state == "play" then
        for i,m in ipairs(models) do
            if not phases[i] and m.elapsed>=j[3]-.001 then
                m:pause()
                phases[i] = m.elapsed
            end
        end
        if #phases == 2 then
            assert(math.abs(phases[1]-phases[2])<.00001 and math.abs(phases[1]-j[3])<.006)
            print(string.format("[NATIVE] PHASE %s %s %.8f %.8f",j[1],j[2],phases[1],phases[2]))
            state="settle"
        end
    elseif state == "settle" then
        state="capture"
    elseif state == "capture" then
        local name=j[1]..(role==1 and "_V45.png" or "_R1.png")
        state="pending"
        assert(director:captureGameAsync(D.Path(dir,"frames",name),function(ok,_,size)
            assert(ok,name)
            print(string.format("[NATIVE] FRAME %s %dx%d",name,size.width,size.height))
            if role==1 then
                role=2
                show(role)
                state="settle"
            else
                index,role,state=index+1,1,"setup"
            end
        end))
    end
    return false
end)
