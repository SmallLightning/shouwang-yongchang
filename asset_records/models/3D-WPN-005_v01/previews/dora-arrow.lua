local D = require("Dora")
local V, Director = D.Vec3, D.Director
local function path(name) return D.Path(D.Content.assetPath, "SmokeAssets", name) end
local captureRoot = path("arrow-captures")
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
print(string.format("[WPN005] BOOT version=%s data=%s", D.App.version, D.Content.writablePath))

local viewScale = 16 / 33.585
local arrow = assert(D.Model3D(path("arrow-prop.glb")), "arrow model failed")
stage:addChild(arrow)
local quiver = assert(D.Model3D(path("arrow-trial-empty-quiver.glb")), "quiver model failed")
stage:addChild(quiver)
quiver.scale = V(viewScale, viewScale, viewScale)
quiver.angleY = 180
arrow.scale = quiver.scale
arrow.angleY = 180
local lower, upper = arrow:getWorldBoundsMin(), arrow:getWorldBoundsMax()
assert(math.abs(lower.y) < 0.0001 and upper.y > 0 and arrow.materialCount > 0, "invalid arrow bounds or materials")
print(string.format("[WPN005] LOAD width=%.7f height=%.7f depth=%.7f base=%.7f materials=%d",
    upper.x-lower.x, upper.y-lower.y, upper.z-lower.z, lower.y, arrow.materialCount))
local quiverHeight = quiver:getWorldBoundsMax().y
local nativeUnitsToWorld = upper.y / 22.2
local scaleFactor = 0.28
local insertScale = viewScale * scaleFactor
local offset = nativeUnitsToWorld * 5.68
print(string.format("[WPN005] FIT scale=%.2f offsetY=%.7f rim=%.7f lowestTail=%.7f",
    scaleFactor, offset, quiverHeight, offset+nativeUnitsToWorld*16.55*scaleFactor))
local height = upper.y
local clips = {
    {name="ARROW", eye={height*1.0,height*0.75,height*3.30}, center={0,height*0.5,0}, fov=24, fit=false},
    {name="QUIVER_FIT", eye={quiverHeight*1.9,quiverHeight*3.95,quiverHeight*2.50}, center={0,quiverHeight*0.88,0}, fov=19, fit=true},
    {name="QUIVER_TOP", eye={quiverHeight*1.55,quiverHeight*4.15,-quiverHeight*1.15}, center={0,quiverHeight*0.92,0}, fov=20, fit=true},
}
local current,elapsed,requested=1,0,false
local entered,finished=false,false
assert(Director:beginGameCapture(), "capture start failed")
Director.entry:schedule(function(dt)
    if current > #clips then
        if not finished then
            finished=true
            Director:endGameCapture()
            print("[WPN005] DONE captured=" .. #clips)
            D.App:shutdown()
        end
        return true
    end
    local clip=clips[current]
    if not entered then
        entered=true
        elapsed=0
        quiver.visible = clip.fit
        local scale = clip.fit and insertScale or viewScale
        arrow.scale = V(scale, scale, scale)
        arrow.position = V(0, clip.fit and offset or 0, 0)
        local eye,center=clip.eye,clip.center
        camera:lookAt(V(eye[1],eye[2],eye[3]),V(center[1],center[2],center[3]))
        D.View.fieldOfView=clip.fov
        print("[WPN005] PHASE " .. clip.name)
    end
    elapsed=elapsed+dt
    if not requested and elapsed>=0.56 then
        requested=Director:captureGameAsync(captureRoot.."/"..clip.name..".png",function(ok,when,size)
            assert(ok,"capture failed: "..clip.name)
            print(string.format("[WPN005] FRAME %s %.5f %dx%d",clip.name,when,size.width,size.height))
            current=current+1
            entered=false
            requested=false
        end)
    end
    return false
end)

