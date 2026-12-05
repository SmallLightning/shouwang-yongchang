local D = require("Dora")
local V, director = D.Vec3, D.Director
local dir = D.Path(D.Content.assetPath, "SmokeAssets", "enm004-design-compare-v45-r2")
D.App.devMode = false
D.App.winSize = D.Size(1080, 720)
director.clearColor = D.Color(0xffeae3d7)
local scene = director.entry.scene
local camera = D.Camera3D()
director:pushCamera(camera)
local light = D.DirectionalLight3D()
light.color, light.intensity = D.Color3(0xfffff2), .88
light.angleX, light.angleY, light.castShadow = -47, 29, false
scene:addChild(light)
scene:addChild(assert(D.Model3D(D.Path(dir, "ground.glb"))))
local model = assert(D.Model3D(D.Path(dir, "character.glb")))
local scale = 16/33.585
model.scale = V(scale, scale, scale)
model.angleY = 180
scene:addChild(model)
assert(model.materialCount == 1 and math.abs(model:getWorldBoundsMin().y) < 1e-5)
model.speed = .2
assert(model:play("Idle",true) > .30)
local jobs = {
    {"FRONT", 0,2.15,.49,.49,31}, {"SIDE_L",90,2.15,.49,.49,31},
    {"SIDE_R",-90,2.15,.49,.49,31}, {"BACK",180,2.15,.49,.49,31},
    {"OBLIQUE",34,2.15,.65,.49,31}, {"HEAD",0,1.20,.88,.83,25},
    {"HIGH8",24,5.17,8,.34,50}, {"FAR15",-34,9.88,15,.34,52}
}
assert(director:beginGameCapture())
local index, state, empty = 1, "pose", false
director.entry:schedule(function()
    if state == "pose" then
        if model.elapsed >= .298 then
            model:pause()
            print(string.format("[DESIGN] BOOT Dora=%s elapsed=%.8f height=%.8f", D.App.version, model.elapsed, model:getWorldBoundsMax().y))
            assert(math.abs(model.elapsed-.3)<.006)
            state = "view"
        end
        return false
    end
    if index > #jobs then
        director:endGameCapture()
        print("[DESIGN] DONE views="..#jobs)
        D.App:shutdown()
        return true
    end
    local j = jobs[index]
    if state == "view" then
        local yaw = math.rad(j[2])
        camera:lookAt(V(j[3]*math.sin(yaw),j[4],j[3]*math.cos(yaw)),V(0,j[5],0))
        D.View.fieldOfView = j[6]
        model.visible = not empty
        state = "settle"
    elseif state == "settle" then
        state = "capture"
    elseif state == "capture" then
        local name = j[1]..(empty and "_EMPTY" or "_V45")..".png"
        state = "pending"
        assert(director:captureGameAsync(D.Path(dir, "frames", name), function(ok, _, size)
            assert(ok, "Failed to capture "..name)
            print(string.format("[DESIGN] FRAME %s %dx%d", name,size.width,size.height))
            if empty then index = index + 1 end
            empty, state = not empty, "view"
        end))
    end
    return false
end)
