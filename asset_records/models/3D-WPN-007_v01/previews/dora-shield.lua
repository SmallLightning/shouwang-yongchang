local D = require("Dora")
local V, Director = D.Vec3, D.Director
local function path(name) return D.Path(D.Content.assetPath, "SmokeAssets", name) end
local captureRoot = path("shield-captures")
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
print(string.format("[WPN007] BOOT version=%s data=%s", D.App.version, D.Content.writablePath))

local actor = assert(D.Model3D(path("shield-prop.glb")), "shield model failed")
stage:addChild(actor)
local viewScale = 16 / 33.585
actor.scale = V(viewScale, viewScale, viewScale)
actor.angleY = 180
local lower, upper = actor:getWorldBoundsMin(), actor:getWorldBoundsMax()
local height = upper.y - lower.y
assert(math.abs(lower.y) < 0.0001 and height > 0 and actor.materialCount > 0, "invalid shield bounds or material")
print(string.format("[WPN007] LOAD isolated_shield width=%.7f height=%.7f depth=%.7f base=%.7f materials=%d",
    upper.x-lower.x, height, upper.z-lower.z, lower.y, actor.materialCount))
local centerY = height * 0.5
local clips = {
    {name="FRONT", eye={0,height*0.67,height*3.35}, center={0,centerY,0}, fov=25},
    {name="REAR", eye={height*0.92,height*0.85,-height*3.10}, center={0,centerY,0}, fov=25},
    {name="PROFILE", eye={height*3.38,height*0.92,height*0.10}, center={0,centerY,0}, fov=25},
}
local current,elapsed,requested=1,0,false
local entered,finished=false,false
assert(Director:beginGameCapture(), "capture start failed")
Director.entry:schedule(function(dt)
    if current > #clips then
        if not finished then
            finished=true
            Director:endGameCapture()
            print("[WPN007] DONE captured=" .. #clips)
            D.App:shutdown()
        end
        return true
    end
    local clip=clips[current]
    if not entered then
        entered=true
        elapsed=0
        local eye,center=clip.eye,clip.center
        camera:lookAt(V(eye[1],eye[2],eye[3]),V(center[1],center[2],center[3]))
        D.View.fieldOfView=clip.fov
        print("[WPN007] PHASE " .. clip.name)
    end
    elapsed=elapsed+dt
    if not requested and elapsed>=0.56 then
        requested=Director:captureGameAsync(captureRoot.."/"..clip.name..".png",function(ok,when,size)
            assert(ok,"capture failed: "..clip.name)
            print(string.format("[WPN007] FRAME %s %.5f %dx%d",clip.name,when,size.width,size.height))
            current=current+1
            entered=false
            requested=false
        end)
    end
    return false
end)

