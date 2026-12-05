local D = require("Dora")
local V, Director = D.Vec3, D.Director
local function path(name) return D.Path(D.Content.assetPath, "SmokeAssets", name) end
local captureRoot = path("equipment-captures-v02")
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
print(string.format("[EQB] BOOT version=%s data=%s", D.App.version, D.Content.writablePath))

local actors = {}
local viewScale = 16 / 33.585
local names = {"saber","spear","bow","armor","flags"}
local clips = {}
for _, name in ipairs(names) do
    local actor = assert(D.Model3D(path("equipment-" .. name .. ".glb")), "asset load failed: " .. name)
    stage:addChild(actor)
    actor.scale = V(viewScale, viewScale, viewScale)
    actor.angleY = 180
    actor.visible = false
    actors[name] = actor
    local lo, hi = actor:getWorldBoundsMin(), actor:getWorldBoundsMax()
    local w,h,d = hi.x-lo.x,hi.y-lo.y,hi.z-lo.z
    assert(math.abs(lo.y)<0.0001 and h>0 and actor.materialCount>0, "invalid bounds or materials: " .. name)
    print(string.format("[EQB] LOAD %s width=%.7f height=%.7f depth=%.7f base=%.7f materials=%d",
        name,w,h,d,lo.y,actor.materialCount))
    local x, y=(hi.x+lo.x)*0.5,(hi.y+lo.y)*0.5
    local extent=math.max(w*0.85,h)
    local cameraY = name=="armor" and y-h*0.22 or y+extent*0.24
    clips[#clips+1]={name=name,eye={x+extent*(name=="armor" and 0.65 or 0.68),cameraY,extent*3.15},center={x,y,0},fov=25}
end
local current,elapsed,requested=1,0,false
local entered,finished=false,false
assert(Director:beginGameCapture(), "capture start failed")
Director.entry:schedule(function(dt)
    if current > #clips then
        if not finished then
            finished=true
            Director:endGameCapture()
            print("[EQB] DONE captured=" .. #clips)
            D.App:shutdown()
        end
        return true
    end
    local clip=clips[current]
    if not entered then
        entered=true
        elapsed=0
        for name, actor in pairs(actors) do actor.visible = name == clip.name end
        local eye,center=clip.eye,clip.center
        camera:lookAt(V(eye[1],eye[2],eye[3]),V(center[1],center[2],center[3]))
        D.View.fieldOfView=clip.fov
        print("[EQB] PHASE " .. clip.name)
    end
    elapsed=elapsed+dt
    if not requested and elapsed>=0.56 then
        requested=Director:captureGameAsync(captureRoot.."/"..clip.name..".png",function(ok,when,size)
            assert(ok,"capture failed: "..clip.name)
            print(string.format("[EQB] FRAME %s %.5f %dx%d",clip.name,when,size.width,size.height))
            current=current+1
            entered=false
            requested=false
        end)
    end
    return false
end)

