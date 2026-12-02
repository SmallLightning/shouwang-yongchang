local D = require("Dora")
local V, Director = D.Vec3, D.Director
local function path(name) return D.Path(D.Content.assetPath, "SmokeAssets", name) end
local captureRoot = path("captures")
D.App.devMode = false
D.App.winSize = D.Size(1080, 720)
local camera = D.Camera3D()
local stage = Director.entry.scene
Director:pushCamera(camera)
Director.clearColor = D.Color(0xffeae3d7)
local light = D.DirectionalLight3D()
light.color, light.intensity = D.Color3(0xfffff2), 0.88
light.angleX, light.angleY, light.castShadow = -47, 29, true
stage:addChild(light)
stage:addChild(assert(D.Model3D(path("ground.glb"))))
print(string.format("[YCB] BOOT version=%s data=%s", D.App.version, D.Content.writablePath))

local viewScale = 16 / 33.585
local specs = {
    {"archer", "archer.glb", -0.92, true, false},
    {"spearman", "spearman.glb", -0.31, true, false},
    {"shield", "shield.glb", 0.30, true, true},
    {"infantry", "infantry.glb", 0.92, true, true},
    {"quiver", "quiver.glb", 1.50, false, false},
}
local actors = {}
for _, spec in ipairs(specs) do
    local actor = assert(D.Model3D(path(spec[2])), "model failed: " .. spec[1])
    actors[spec[1]] = actor
    stage:addChild(actor)
    actor.scale = V(viewScale, viewScale, viewScale)
    actor.position = V(spec[3], 0, 0)
    actor.angleY = 180
    local sole = actor:getWorldBoundsMin().y
    local h = (actor:getLocalBoundsMax().y - actor:getLocalBoundsMin().y) * viewScale
    assert(math.abs(sole) < 0.0001 and h > 0 and actor.materialCount > 0, spec[1] .. " invalid bounds or material")
    print(string.format("[YCB] LOAD %s height=%.7f sole=%.7f materials=%d", spec[1], h, sole, actor.materialCount))
end

local function play(name, clip)
    local length = actors[name]:play(clip, true)
    assert(length > 0, name .. " missing " .. clip)
    print(string.format("[YCB] PLAY %s %s %.4f", name, clip, length))
end

local clips = {
    {name="FRONT", eye={0.2,1.43,5.25}, center={0.26,0.48,0}, fov=21.6, regular="Idle"},
    {name="REAR", eye={1.62,1.75,-4.9}, center={0.22,0.49,0}, fov=22.8, regular="Idle"},
    {name="WALK", eye={-1.05,1.42,5.12}, center={0.11,0.42,0}, fov=21.0, regular="Walk"},
    {name="STANCE", eye={1.50,1.02,2.56}, center={0.66,0.50,0}, fov=24.0, regular="Idle", stance=true},
    {name="QUIVER", eye={2.08,0.87,1.65}, center={1.51,0.17,0}, fov=16.8, quiver=true},
}
local current,elapsed,requested=1,0,false
local entered,finished=false,false
assert(Director:beginGameCapture(), "capture start failed")
Director.entry:schedule(function(dt)
    if current > #clips then
        if not finished then
            finished=true
            Director:endGameCapture()
            print("[YCB] DONE captured=" .. #clips)
            D.App:shutdown()
        end
        return true
    end
    local clip=clips[current]
    if not entered then
        entered=true
        elapsed=0
        for _,spec in ipairs(specs) do
            local visible=clip.quiver and not spec[4] or not clip.quiver and (not clip.stance or spec[5])
            actors[spec[1]].visible=visible
            if spec[4] and visible then
                play(spec[1],clip.stance and "StanceDraft" or clip.regular)
            end
        end
        local eye,center=clip.eye,clip.center
        camera:lookAt(V(eye[1],eye[2],eye[3]),V(center[1],center[2],center[3]))
        D.View.fieldOfView=clip.fov
        print("[YCB] PHASE " .. clip.name)
    end
    elapsed=elapsed+dt
    if not requested and elapsed>=0.56 then
        requested=Director:captureGameAsync(captureRoot.."/"..clip.name..".png",function(ok,when,size)
            assert(ok,"capture failed: "..clip.name)
            print(string.format("[YCB] FRAME %s %.5f %dx%d",clip.name,when,size.width,size.height))
            current=current+1
            entered=false
            requested=false
        end)
    end
    return false
end)

