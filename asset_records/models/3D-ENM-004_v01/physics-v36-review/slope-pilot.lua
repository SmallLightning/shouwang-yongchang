local D=require("Dora")
local V, director=D.Vec3,D.Director
local scene=director.entry.scene
D.App.devMode=false
local world, carrier, capsule, surface
local dtFixed=1/60
local gravity=9.81
local angles={{name="UP_14",pitch=-14,roll=0},{name="DOWN_19",pitch=19,roll=0},{name="DIAGONAL",pitch=-25,roll=14}}
local variants={"NONE","PROJECTED","UNPROJECTED"}
local cases={}
for _, slope in ipairs(angles) do
    for _, mode in ipairs(variants) do
        cases[#cases+1]={name=slope.name,mode=mode,pitch=slope.pitch,roll=slope.roll}
    end
end
local index,frame,from,job=1,0,nil,nil
local function setup()
    job=cases[index]
    world=D.PhysicsWorld3D()
    director.entry:addChild(world)
    world.gravity=V(0,-gravity,0)
    local d=D.BodyDef3D()
    d.type=D.PhysicsWorld3D.Static
    assert(d:attach(D.FixtureDef3D:box(V(4,.1,4))))
    surface=assert(D.Body3D(d,world,V(0,0,0),V(job.pitch,0,job.roll)))
    carrier=D.Node3D()
    carrier.position=V(0,.20,0)
    scene:addChild(carrier)
    capsule=assert(world:createCharacter(carrier,.33,.17,45,.20))
    frame,from=0,nil
end

print("[SLOPE-PILOT] BOOT "..D.App.version)
setup()
director.entry:schedule(function()
    frame=frame+1
    if frame==30 then
        assert(capsule.grounded)
        from=carrier.position
    end
    if frame>=30 and capsule.grounded and job.mode~="NONE" then
        local n=capsule.groundNormal
        local strength=-gravity*dtFixed*(job.mode=="PROJECTED" and 1/n.y or n.y)
        capsule.desiredVelocity=V(n.x*strength,0,n.z*strength)
    end
    if frame<90 then return false end
    local p,n=carrier.position,capsule.groundNormal
    print(string.format("[SLOPE-PILOT] STEP %s %s %.8f %.8f %.8f %.8f %.8f %.8f %s",
        job.name,job.mode,p.x-from.x,p.y-from.y,p.z-from.z,n.x,n.y,n.z,tostring(capsule.grounded)))
    capsule:destroy()
    carrier:removeFromParent()
    world:removeFromParent()
    index=index+1
    if not cases[index] then
        print("[SLOPE-PILOT] DONE "..#cases)
        D.App:shutdown()
        return true
    end
    setup()
    return false
end)
