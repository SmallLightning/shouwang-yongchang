local D = require("Dora")
local V, Director = D.Vec3, D.Director
local function path(name) return D.Path(D.Content.assetPath, "SmokeAssets", name) end
local captureRoot = path("archer-r1-captures")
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
print(string.format("[AR1] BOOT version=%s data=%s", D.App.version, D.Content.writablePath))

local viewScale = 16 / 33.585
local specs = {{"archer_r1","archer-r1.glb",0,true,false}}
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
    print(string.format("[AR1] LOAD %s height=%.7f sole=%.7f materials=%d", spec[1], h, sole, actor.materialCount))
end

local function play(name, clip)
    local length = actors[name]:play(clip, true)
    assert(length > 0, name .. " missing " .. clip)
    print(string.format("[AR1] PLAY %s %s %.4f", name, clip, length))
end

local clips = {
  {name="R1_FRONT",eye={0.56,1.03,2.57},center={0,0.51,0},fov=27,regular="Idle"},
  {name="R1_REAR",eye={0.56,1.03,-2.57},center={0,0.51,0},fov=27,regular="Idle"},
  {name="R1_WALK",eye={-0.82,0.93,2.63},center={0,0.49,0},fov=27,regular="Walk"},
}
local current,elapsed,requested=1,0,false
local entered,finished=false,false
assert(Director:beginGameCapture(), "capture start failed")
Director.entry:schedule(function(dt)
    if current > #clips then
        if not finished then
            finished=true
            Director:endGameCapture()
            print("[AR1] DONE captured=" .. #clips)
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
        print("[AR1] PHASE " .. clip.name)
    end
    elapsed=elapsed+dt
    if not requested and elapsed>=0.56 then
        requested=Director:captureGameAsync(captureRoot.."/"..clip.name..".png",function(ok,when,size)
            assert(ok,"capture failed: "..clip.name)
            print(string.format("[AR1] FRAME %s %.5f %dx%d",clip.name,when,size.width,size.height))
            current=current+1
            entered=false
            requested=false
        end)
    end
    return false
end)

