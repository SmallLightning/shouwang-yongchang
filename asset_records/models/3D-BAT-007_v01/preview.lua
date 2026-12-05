local D = require("Dora")
local V, director = D.Vec3, D.Director
local function path(name)
    return D.Path(D.Content.assetPath, "SmokeAssets", name)
end
D.App.devMode = false
D.App.winSize = D.Size(1080, 720)
local camera = D.Camera3D()
local stage = director.entry.scene
director:pushCamera(camera)
director.clearColor = D.Color(0xffeae3d7)
local light = D.DirectionalLight3D()
light.color, light.intensity = D.Color3(0xfffff2), 0.88
light.angleX, light.angleY, light.castShadow = -47, 29, true
stage:addChild(light)
stage:addChild(assert(D.Model3D(path("ground.glb"))))
print("[BAT007] ENGINE " .. D.App.version)

local scale = 16 / 33.585
local entries = {
    {name="saber", x=-0.76, z=0},
    {name="scabbard", x=-0.28, z=0},
    {name="arrow", x=0.20, z=0},
    {name="shield", x=0.68, z=0},
}
for _, entry in ipairs(entries) do
    local actor=assert(D.Model3D(path("bat007-" .. entry.name .. ".glb")), "load failed")
    stage:addChild(actor)
    actor.scale=V(scale,scale,scale)
    actor.angleX=90
    local min,max=actor:getWorldBoundsMin(),actor:getWorldBoundsMax()
    assert(max.y-min.y > 0 and max.y-min.y < max.z-min.z)
    actor.position=V(entry.x-(min.x+max.x)/2,-min.y,entry.z-(min.z+max.z)/2)
    min,max=actor:getWorldBoundsMin(),actor:getWorldBoundsMax()
    assert(math.abs(min.y) < 0.00001)
    assert(math.abs((min.x+max.x)/2-entry.x)<0.00001 and math.abs((min.z+max.z)/2-entry.z)<0.00001)
    print(string.format("[BAT007] ITEM %s contact=(%.8f,%.8f,%.8f) bounds=(%.8f,%.8f,%.8f) to (%.8f,%.8f,%.8f) mat=%d",
        entry.name,entry.x,min.y,entry.z,min.x,min.y,min.z,max.x,max.y,max.z,actor.materialCount))
end

local scenes={
    {name="TOP", eye=V(0,2.30,0.12), target=V(-0.02,0,0), fov=35},
    {name="OBLIQUE", eye=V(-0.16,1.24,1.53), target=V(-0.02,0,0), fov=42},
    {name="CONTACT", eye=V(0,0.27,2.23), target=V(-0.02,0.04,0), fov=37},
}
local idx,elapsed,changed,pending=1,0,false,false
assert(director:beginGameCapture())
director.entry:schedule(function(dt)
    if idx>#scenes then
        director:endGameCapture()
        print("[BAT007] DONE frames=" .. #scenes)
        D.App:shutdown()
        return true
    end
    local scene=scenes[idx]
    if not changed then
        camera:lookAt(scene.eye,scene.target)
        D.View.fieldOfView=scene.fov
        changed=true
    end
    elapsed=elapsed+dt
    if not pending and elapsed>=0.55 then
        pending=director:captureGameAsync(path("bat007-captures/"..scene.name..".png"),function(ok,t,size)
            assert(ok)
            print(string.format("[BAT007] FRAME %s %.6f %dx%d",scene.name,t,size.width,size.height))
            idx,elapsed,changed,pending=idx+1,0,false,false
        end)
    end
    return false
end)

