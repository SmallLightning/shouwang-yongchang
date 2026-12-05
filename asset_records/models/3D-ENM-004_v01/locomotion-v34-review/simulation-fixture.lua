local D = require("Dora")
local V, director = D.Vec3, D.Director
local dir = D.Path(D.Content.assetPath,"SmokeAssets","enm004-locomotion-v34-sim")
local Controller = dofile(D.Path(dir,"locomotion.lua"))
local tune = dofile(D.Path(dir,"root-profile.lua"))
local resumeProfiles = dofile(D.Path(dir,"resume-profile.lua"))
local scene = director.entry.scene
D.App.devMode = false
D.App.winSize = D.Size(960,540)
director.clearColor = D.Color(0xffeae3d7)
local camera = D.Camera3D()
director:pushCamera(camera)
camera:lookAt(V(4.20,1.35,-.70),V(0,.45,1.20))
D.View.fieldOfView = 33
local light = D.DirectionalLight3D()
light.color,light.intensity = D.Color3(0xfffff2),.92
light.angleX,light.angleY,light.castShadow = -47,29,false
scene:addChild(light)
scene:addChild(assert(D.Model3D(D.Path(dir,"ground.glb"))))
local model = assert(D.Model3D(D.Path(dir,"character.glb")))
local scale = 16/33.585
model.scale = V(scale,scale,scale)
model.angleY = 180
scene:addChild(model)

local cases = {
    {id="NORMAL_A",keys={{"Idle",.13,true},{"Walk",.13,false}},stops={"Walk_Stop_A_DRAFT"},starts=1},
    {id="NORMAL_B",keys={{"Idle",.13,true},{"Walk",.66,false}},stops={"Walk_Stop_B_DRAFT"},starts=1},
    {id="CANCEL_EARLY",keys={{"Idle",.13,true},{"Start",.11,false}},stops={},aborts={"Start_Abort_Early_DRAFT"},starts=1},
    {id="CANCEL_MID",keys={{"Idle",.13,true},{"Start",.27,false}},stops={},aborts={"Start_Abort_Mid_DRAFT"},starts=1},
    {id="CANCEL_LATE",keys={{"Idle",.13,true},{"Start",.49,false}},stops={},aborts={"Start_Abort_Late_DRAFT"},starts=1},
    {id="REPRESS_ABORT_EARLY",keys={{"Idle",.13,true},{"Start",.11,false},{"Abort",.10,true},{"Walk",.14,false}},
        stops={"Walk_Stop_A_DRAFT"},aborts={"Start_Abort_Early_DRAFT"},resumes={"Resume_Abort_Early_DRAFT"},starts=1},
    {id="REPRESS_ABORT_MID",keys={{"Idle",.13,true},{"Start",.27,false},{"Abort",.10,true},{"Walk",.14,false}},
        stops={"Walk_Stop_A_DRAFT"},aborts={"Start_Abort_Mid_DRAFT"},resumes={"Resume_Abort_Mid_DRAFT"},starts=1},
    {id="REPRESS_ABORT_LATE",keys={{"Idle",.13,true},{"Start",.49,false},{"Abort",.10,true},{"Walk",.14,false}},
        stops={"Walk_Stop_A_DRAFT"},aborts={"Start_Abort_Late_DRAFT"},resumes={"Resume_Abort_Late_DRAFT"},starts=1},
    {id="REPRESS_STOP_A",keys={{"Idle",.13,true},{"Walk",.13,false},{"Stop",.12,true},{"Walk",.66,false,2}},
        stops={"Walk_Stop_A_DRAFT","Walk_Stop_B_DRAFT"},resumes={"Resume_Stop_A_DRAFT"},starts=1},
    {id="REPRESS_STOP_B",keys={{"Idle",.13,true},{"Walk",.66,false},{"Stop",.12,true},{"Walk",.14,false,2}},
        stops={"Walk_Stop_B_DRAFT","Walk_Stop_A_DRAFT"},resumes={"Resume_Stop_B_DRAFT"},starts=1},
    {id="FALLBACK_LATE_PRESS",keys={{"Idle",.13,true},{"Walk",.13,false},{"Stop",.26,true},{"Walk",.14,false,2}},
        stops={"Walk_Stop_A_DRAFT","Walk_Stop_A_DRAFT"},starts=2},
    {id="RELEASE_BEFORE_RESUME",keys={{"Idle",.13,true},{"Walk",.13,false},{"Stop",.06,true},{"Stop",.10,false}},
        stops={"Walk_Stop_A_DRAFT"},starts=1,cancels=1},
    {id="RELEASE_DURING_RESUME",keys={{"Idle",.13,true},{"Walk",.13,false},{"Stop",.12,true},{"Resume",.20,false}},
        stops={"Walk_Stop_A_DRAFT","Walk_Stop_B_DRAFT"},resumes={"Resume_Stop_A_DRAFT"},starts=1},
    {id="CROSS_WRAP",keys={{"Idle",.13,true},{"Walk",.90,false}},stops={"Walk_Stop_A_DRAFT"},starts=1},
}
local controller, job, key, states, stops, aborts, resumes, starts, walks, cancels, seen, jobNumber, frame, settle
local requestedImage = nil
local pendingShots = 0
local function event(kind,t,state,tag,z,value)
    print(string.format("[MOVE] EVENT %s %s %.8f %s %s %.8f %.8f",job.id,kind,t,state,tag,z,value))
    if kind=="CANCEL" then cancels=cancels+1 end
    if kind~="STATE" then return end
    states[#states+1]=state
    if state=="Walk" then walks=walks+1 end
    if state=="Start" then starts=starts+1 end
    if state=="Resume" then
        resumes[#resumes+1]=tag
        assert(math.abs(value)<=.0007,"bad resume alignment")
    end
    if state=="Abort" then
        aborts[#aborts+1]=tag
        assert(math.abs(value)<=.0007,"bad start-abort alignment")
    end
    if state=="Stop" then
        stops[#stops+1]=tag
        assert(math.abs(value)<=.0007,"bad stop alignment")
    end
    requestedImage=state
end

local function setup(i)
    job=cases[i]
    if not job then return false end
    key,states,stops,aborts,resumes,starts,walks,cancels,seen,frame,settle=1,{},{},{},{},0,0,0,{},0,0
    model:stop()
    model.position=V(0,0,0)
    controller=Controller.new(model,tune,resumeProfiles,0,function(z) model.position=V(0,0,z) end,event)
    requestedImage=nil
    return true
end

local function capture(label)
    pendingShots=pendingShots+1
    local name=job.id .. "_" .. label .. ".png"
    assert(director:captureGameAsync(D.Path(dir,"frames",name),function(ok,_,extent)
        assert(ok,"Capture failed")
        pendingShots=pendingShots-1
        print(string.format("[MOVE] FRAME %s %dx%d",name,extent.width,extent.height))
    end))
end

print(string.format("[MOVE] BOOT %s %d",D.App.version,model.animationCount))

jobNumber=1
local warmup=20
director.entry:schedule(function(dt)
    if warmup>0 then
        warmup=warmup-1
        if warmup==0 then setup(jobNumber) end
        return false
    end
    local row=job.keys[key]
    local ready=row and (not row[4] or walks>=row[4])
    if ready and controller.state==row[1] and model.elapsed>=row[2] then
        controller:setIntent(row[3],controller.clock+dt)
        key=key+1
    end
    controller:tick(dt)
    frame=frame+1
    print(string.format("[MOVE] SAMPLE %s %d %.8f %s %s %.8f %.8f %.8f",job.id,frame,controller.clock,
          controller.state,controller.clip,model.elapsed,model.position.z,model.speed))

    if job.visual and requestedImage and pendingShots==0 and model.elapsed>=(requestedImage=="Resume" and .215 or .067) then
        local stage=requestedImage
        requestedImage=nil
        seen[stage]=(seen[stage] or 0)+1
        capture(stage..seen[stage])
    end
    if key>#job.keys and controller.state=="Idle" then settle=settle+dt end
    assert(controller.clock<8,"case timeout " .. job.id)
    if settle<.32 or pendingShots~=0 then return false end
    assert(starts==job.starts,"unexpected start count")
    assert(type(stops)=="table" and table.concat(stops,",")==table.concat(job.stops,","),"unexpected stop sequence "..job.id)
    assert(table.concat(aborts,",")==table.concat(job.aborts or {},","),"unexpected abort sequence "..job.id)
    assert(table.concat(resumes,",")==table.concat(job.resumes or {},","),"unexpected recovery sequence "..job.id)
    assert(cancels==(job.cancels or 0),"unexpected cancel count")
    print(string.format("[MOVE] PASS %s %d %d %d %d %d %.8f",job.id,starts,#stops,#aborts,#resumes,cancels,model.position.z))
    jobNumber=jobNumber+1
    if setup(jobNumber) then return false end

    print("[MOVE] DONE "..tostring(#cases))
    D.App:shutdown()
    return true
end)
