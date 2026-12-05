local D = require("Dora")
local V, director = D.Vec3, D.Director
local stage = director.entry.scene
local root = D.Path(D.Content.assetPath,"SmokeAssets","reserve-formation-v01")

D.App.devMode = false
D.App.winSize = D.Size(1200,800)
director.clearColor = D.Color(0xffe9e4d9)
local camera = D.Camera3D()
director:pushCamera(camera)
local ground = assert(D.Model3D(D.Path(root,"ground.glb")))
stage:addChild(ground)
assert(math.abs(ground:getWorldBoundsMax().y)<1e-6,"incorrect ground top")
local lamp = D.DirectionalLight3D()
lamp.color, lamp.intensity = D.Color3(0xffffff),0.96
lamp.angleX,lamp.angleY = -47,27
stage:addChild(lamp)

local specs={{"3D-SOL-001",-1.62},{"3D-SOL-002",0},{"3D-SOL-003",1.62}}
local scale=16/33.585
local models={}
print("[BRESERVE] BOOT " .. D.App.version)
for _,spec in ipairs(specs) do
    for row,dz in ipairs({0.37,-0.37}) do
        for column,dx in ipairs({-0.25,0.25}) do
            local actor=assert(D.Model3D(D.Path(root,spec[1] .. ".glb")))
            local x,z=spec[2]+dx,dz
            stage:addChild(actor)
            actor.position=V(x,0,z)
            actor.scale=V(scale,scale,scale)
            actor.angleY=180
            local floor=actor:getWorldBoundsMin().y
            assert(math.abs(floor)<1e-5 and actor.materialCount>0,"invalid trial load")
            assert(math.abs(actor:play("Idle",true)-1)<1e-4,"unexpected Idle")
            models[#models+1]=actor
            print(string.format("[BRESERVE] MEMBER %s %d %d %.4f %.7f %.4f %d",spec[1],row,column,x,floor,z,actor.materialCount))
        end
    end
end

local views={
    {name="FRONT",eye={0,2.30,6.9},center={0,0.51,0},fov=32},
    {name="LEFT",eye={-5.0,3.45,3.3},center={0,0.51,0},fov=36},
    {name="RIGHT",eye={5.0,3.45,3.3},center={0,0.51,0},fov=36},
    {name="REAR",eye={0,2.30,-6.9},center={0,0.51,0},fov=32},
    {name="TOP",eye={0,5.70,0.25},center={0,0.44,0},fov=37},
    {name="HIGH",eye={3.1,5.0,4.8},center={0,0.49,0},fov=33},
    {name="FAR15",eye={-5.65,15,8.33},center={0,0.49,0},fov=52},
    {name="WALK",eye={0,2.30,6.9},center={0,0.51,0},fov=32,walk=true},
}
local index,setup,pending=1,false,false
assert(director:beginGameCapture(),"capture unavailable")
director.entry:schedule(function()
    if index>#views then
        director:endGameCapture()
        print("[BRESERVE] DONE")
        D.App:shutdown()
        return true
    end
    if pending then return false end
    local view=views[index]
    if not setup then
        camera:lookAt(V(table.unpack(view.eye)),V(table.unpack(view.center)))
        D.View.fieldOfView=view.fov
        if view.walk then
            for _,actor in ipairs(models) do
                assert(math.abs(actor:play("Walk",true)-1)<1e-4,"unexpected Walk")
            end
        end
        setup=true
        return false
    end
    if view.walk and models[1].elapsed<0.50 then return false end
    for _,actor in ipairs(models) do actor:pause() end
    local elapsed=models[1].elapsed
    pending=true
    assert(director:captureGameAsync(D.Path(root,view.name .. ".png"),function(ok,clock,size)
        assert(ok,"capture unavailable: " .. view.name)
        print(string.format("[BRESERVE] FRAME %s %s %.6f %.6f %dx%d",
            view.name,view.walk and "Walk" or "Idle",elapsed,clock,size.width,size.height))
        index=index+1
        setup,pending=false,false
    end))
    return false
end)
