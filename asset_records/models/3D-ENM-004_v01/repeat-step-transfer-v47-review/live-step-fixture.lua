local D=require("Dora")
local V, director=D.Vec3, D.Director
local dir=D.Path(D.Content.assetPath,"SmokeAssets","enm004-repeat-step-v47-r2")
local Controller=dofile(D.Path(dir,"locomotion.lua"))
local Driver=dofile(D.Path(dir,"capsule-driver.lua"))
local Support=dofile(D.Path(dir,"live-foot-support.lua"))
local profiles=dofile(D.Path(dir,"foot-profile.lua"))
local Transfer=dofile(D.Path(dir,"live-step-transfer.lua"))
local transferProfile=dofile(D.Path(dir,"step-transfer-profile.lua"))
local tune=dofile(D.Path(dir,"root-profile.lua"))
local resume=dofile(D.Path(dir,"resume-profile.lua"))
local scene=director.entry.scene
D.App.devMode=false

local cases={
    {name="FLAT",keys={{.20,0},{1.40}},finish=3.2},
    {name="TURN_90",keys={{.20,0},{1.25,90},{2.10}},finish=3.9},
    {name="WALL_HOLD",wall=true,keys={{.20,0},{2.75}},finish=3.6},
    {name="WALL_TURN",wall=true,keys={{.20,0},{2.25,90},{3.45}},finish=5.2},
    {name="LOW_STEP",step=true,keys={{.20,0},{2.25}},finish=4.0},
    {name="STEP_SHIFTED",step=true,offsetX=.32,offsetZ=.36,keys={{.20,0},{2.25}},finish=3.6},
    {name="STEP_HEIGHT_MISS",step=true,stepHeight=.17,rejectOnly=true,keys={{.20,0},{2.25}},finish=3.6},
    {name="STEP_PHASE_MISS",step=true,edgeShift=.08,keys={{.20,0},{2.25}},finish=3.6},
    {name="STEP_INTERRUPT",step=true,early=true,keys={{.20,0},{1.08}},finish=2.9},
    {name="TWO_STEPS",step=true,upperEdge=1.71423,keys={{.20,0},{3.18}},finish=5.10},
    {name="TWO_STEPS_PHASE_MISS",step=true,upperEdge=1.79423,keys={{.20,0},{3.18}},finish=5.10},
    {name="REARM_AFTER_CANCEL",step=true,upperEdge=1.71423,
        keys={{.20,0},{.99,15},{1.01,0},{3.18}},finish=5.10},
    {name="RAMP",ramp=true,keys={{.20,0},{2.15}},finish=3.9},
    {name="RAMP_RESTART",longRamp=true,keys={{.20,0},{1.60},{2.80,0},{3.55}},finish=5.3},
    {name="REVERSE_IDLE",idleSlope={19,0},keys={},finish=2.3},
    {name="SIDE_IDLE",idleSlope={-25,14},keys={},finish=2.3},
    {name="SLOPE_JUMP",idleSlope={-14,0},jumpAt=.70,keys={},finish=2.8},
}
local world,carrier,model,capsule,driver,controller,bodies,job
local frame,elapsed,key,hitCount,walkCount,groundedCount,peakY,peakZ,turnAt
local i=1
local support,transfer
local jumped,apex,airborneAfterJump
local gravity, physicsStep, maxSlope = 9.81, 1/60, 45
local function addBox(name,p,h,rotation)
    local def=D.BodyDef3D()
    def.type=D.PhysicsWorld3D.Static
    assert(def:attach(D.FixtureDef3D:box(h)))
    local body=assert(D.Body3D(def,world,p,rotation or V(0,0,0)))
    bodies[name]=body
end

local function ray(label,p)
    return world:raycast(V(p.x,p.y+.45,p.z),V(p.x,p.y-.45,p.z),function(body,hit,normal)
        local tag="unknown"
        for name,target in pairs(bodies) do if body==target then tag=name end end
        print(string.format("[PHYS] RAY %s %s %s %.8f %.8f %.8f",job.name,label,tag,hit.y,normal.y,normal.z))
        return true
    end)
end

local function reset(test)
    job=test
    world=D.PhysicsWorld3D()
    director.entry:addChild(world)
    world.gravity=V(0,-gravity,0)
    bodies={}
    addBox("floor",V(0,-.10,0),V(7,.10,7))
    if job.wall then addBox("wall",V(0,.58,1.10),V(4,.58,.10)) end
    local sx,sz=job.offsetX or 0,job.offsetZ or 0
    if job.step then
        local half=(job.stepHeight or .12)*.5
        addBox("step",V(sx,half,1.90+sz+(job.edgeShift or 0)),V(3,half,1.15))
    end
    if job.upperEdge then
        addBox("step2",V(sx,.18,job.upperEdge+sz+1.15),V(3,.06,1.15))
    end
    if job.ramp then addBox("ramp",V(0,.151,1.45),V(3,.075,.90),V(-14,0,0)) end
    if job.longRamp then addBox("longRamp",V(0,.536,2.92),V(3,.075,2.5),V(-14,0,0)) end
    if job.idleSlope then
        addBox("standingRamp",V(0,0,0),V(4,.1,4),V(job.idleSlope[1],0,job.idleSlope[2]))
    end
    carrier=D.Node3D()
    carrier.position=V(sx,job.idleSlope and .28 or .04,sz)
    jumped,apex,airborneAfterJump=false,0,0
    scene:addChild(carrier)
    capsule=assert(world:createCharacter(carrier,.33,.17,maxSlope,.20))
    model=assert(D.Model3D(D.Path(dir,"character.glb")))
    local size=16/33.585
    model.scale=V(size,size,size)
    model.angleY=180
    carrier:addChild(model)
    frame,elapsed,key,hitCount,walkCount,groundedCount,peakY,peakZ=0,0,1,0,0,0,0,0
    turnAt=nil
    controller=Controller.new(model,tune,resume,0,function() end,function(kind,t,state,action,distance,value)
        print(string.format("[PHYS] EVENT %s %s %.8f %s %s %.8f %.8f",job.name,kind,t,state,action,distance,value))
        if kind=="STATE" and state=="Walk" then walkCount=walkCount+1 end
    end)
    local static={}
    for _,body in pairs(bodies) do static[body]=true end
    support=Support.new(D,world,profiles,static)
    local stepModel=assert(D.Model3D(D.Path(dir,"character.glb")))
    stepModel.scale=V(size,size,size)
    carrier:addChild(stepModel)
    transfer=Transfer.new(D,world,static,model,stepModel,transferProfile,function(tag,time,phase,distance,height)
        print(string.format("[TRANSFER] %s %d %s %.8f %.8f %.8f %.8f",job.name,frame,tag,time,phase,distance,height))
    end)
    driver=Driver.new(D,capsule,carrier,model,controller,function(t,pos,progress)
        hitCount=hitCount+1
        print(string.format("[PHYS] BLOCK %s %.8f %.8f %.8f %.8f",job.name,t,pos.x,pos.z,progress))
    end,{gravity=gravity,physicsStep=physicsStep,minimumSupportY=math.cos(math.rad(maxSlope))})
end

local function finish()
    local p=carrier.position
    assert(controller.state=="Idle",job.name.." did not settle")
    if job.early then
        assert(capsule.grounded,job.name.." did not regain ground after release")
    elseif not job.idleSlope and not job.rejectOnly then
        assert(groundedCount>frame*.95,job.name.." ground contact lost")
    end
    assert(ray("END",p),job.name.." no ground ray")
    if job.wall then
        assert(hitCount==1,job.name.." wall contact count")
        assert(peakZ<.86,job.name.." wall crossed")
        if job.name=="WALL_TURN" then assert(p.x>.58 and walkCount==2,"wall turn did not escape") end
    elseif job.name=="TURN_90" then
        assert(p.x>.58 and p.z>.48 and turnAt~=nil,"turn did not move both axes")
    elseif job.step then
        if job.upperEdge then assert(p.y>.23 and p.z>2.2,"upper step not crossed")
        elseif not job.early and not job.rejectOnly then assert(p.y>.10 and p.z>1.05,"step not crossed") end
    elseif job.ramp then
        assert(p.y>.12 and p.z>1.15,"ramp not climbed")
    elseif job.longRamp then
        assert(p.y>.20 and p.z>1.55 and walkCount==2,"restart on ramp failed")
    elseif job.jumpAt then
        assert(airborneAfterJump>10 and apex>.22 and capsule.grounded,"jump did not leave and regain contact")
    elseif job.idleSlope then
        assert(capsule.grounded and capsule.groundNormal.y<.99,"stand test did not settle on slope")
    else
        assert(p.z>.80 and math.abs(p.x)<.005,"flat travel wrong")
    end
    print(string.format("[PHYS] PASS %s %d %d %d %.8f %.8f %.8f %.8f %.8f",job.name,frame,groundedCount,hitCount,
        p.x,p.y,p.z,peakY,peakZ))
    capsule:destroy()
    carrier:removeFromParent()
    world:removeFromParent()
end

local warm=20
print("[PHYS] BOOT "..D.App.version)
director.entry:schedule(function(dt)
    if warm>0 then
        warm=warm-1
        if warm==0 then reset(cases[i]) end
        return false
    end
    elapsed=elapsed+dt
    local nextCommand=job.keys[key]
    if nextCommand and elapsed>=nextCommand[1] then
        driver:setCommand(nextCommand[2])
        print(string.format("[PHYS] KEY %s %.8f %s",job.name,elapsed,tostring(nextCommand[2])))
        if nextCommand[2]==90 then turnAt=elapsed end
        key=key+1
    end
    if job.jumpAt and not jumped and elapsed>=job.jumpAt then
        assert(capsule.grounded,"jump fixture lacked initial ground")
        jumped=true
        print(string.format("[PHYS] JUMP %s %.8f",job.name,elapsed))
        capsule:jump(2.10)
    end
    local p,along,speed,holdX,holdZ=driver:tick(dt)
    local g=capsule.grounded
    frame=frame+1
    if jumped and not g then
        airborneAfterJump=airborneAfterJump+1
        apex=math.max(apex,p.y)
        assert(holdX==0 and holdZ==0,"airborne received ground correction")
    end
    print(string.format("[PHYS] HOLD %s %d %.8f %.8f %.8f",job.name,frame,holdX,holdZ,capsule.groundNormal.x))
    if g then groundedCount=groundedCount+1 end
    peakY=math.max(peakY,p.y)
    peakZ=math.max(peakZ,p.z)
    print(string.format("[PHYS] SAMPLE %s %d %.8f %.8f %s %s %.8f %.8f %.8f %.8f %.8f %d %.8f %.8f %.8f",
        job.name,frame,elapsed,dt,controller.state,controller.clip,model.elapsed,p.x,p.y,p.z,driver.heading,
        g and 1 or 0,capsule.groundNormal.y,along,speed))
    local lift,target,near,mode,gap,cost,rays=support:tick(dt,p,driver.heading,controller.clip,model.elapsed,
        controller.state=="Idle" or controller.state=="Walk",speed,g)
    model.position=V(0,lift,0)
    print(string.format("[SUPPORT] %s %d %d %d %.8f %.8f %.8f %.8f",
        job.name,frame,near and 1 or 0, near and 1 or 0,model.position.y,target,gap,cost))
    print(string.format("[VISUAL] %s %d %s %d",job.name,frame,mode,rays))
    local activeClip,activeTime,activeY,on=transfer:tick(p,driver.heading,driver.requested,controller.state,controller.clip,speed,g,dt)
    print(string.format("[VISIBLE] %s %d %s %.8f %.8f %d",job.name,frame,activeClip,activeTime,activeY,on))
    if elapsed<job.finish then return false end
    finish()
    i=i+1
    if not cases[i] then
        print("[PHYS] DONE "..#cases)
        D.App:shutdown()
        return true
    end
    warm=4
    return false
end)







