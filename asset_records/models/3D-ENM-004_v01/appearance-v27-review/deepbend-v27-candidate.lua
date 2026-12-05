local D=require("Dora")
local V, director = D.Vec3, D.Director
local assets = D.Path(D.Content.assetPath,"SmokeAssets","enm004-bend-drape-v27-candidate")
local scene=director.entry.scene
D.App.devMode=false
D.App.winSize=D.Size(720,576)
director.clearColor=D.Color(0xffe9e3d7)
local camera=D.Camera3D()
director:pushCamera(camera)
local key=D.DirectionalLight3D()
key.color, key.intensity = D.Color3(0xfffff2), 0.96
key.angleX, key.angleY, key.castShadow=-49,31,false
scene:addChild(key)
scene:addChild(assert(D.Model3D(D.Path(assets,"ground.glb"))))
local scale=16/33.585
local function load(file)
    local model=assert(D.Model3D(D.Path(assets,file)))
    model.scale=V(scale,scale,scale)
    model.angleY=180
    scene:addChild(model)
    local floor=model:getWorldBoundsMin().y
    assert(math.abs(floor)<1e-5 and model.materialCount==1)
    print(string.format("[DRAPE] INPUT %s static_floor=%.9f top=%.9f",file,floor,model:getWorldBoundsMax().y))
    return model
end

print(string.format("[DRAPE] BOOT %s cache=%s",D.App.version,D.Content.writablePath))
local old, new = load("previous.glb"),load("candidate.glb")
local jobs={}
for _,view in ipairs({
    {id="OBL", eye=V(1.42,0.94,3.08), target=V(0,0.48,0), fov=25},
    {id="SIDE",eye=V(3.34,0.92,0.42), target=V(0,0.48,0), fov=25},
}) do
    for _,phase in ipairs({.125,.25,.375,.5,.625,.75,.875}) do
        jobs[#jobs+1]={camera=view,clip="DeepBend",phase=phase,
                       name=view.id..string.format("_%03d",math.floor(phase*1000))}
    end
end
jobs[#jobs+1]={camera={id="CONTROL",eye=V(1.42,0.94,3.08),target=V(0,0.48,0),fov=25},
              clip="Idle",phase=.3,name="IDLE_CONTROL"}
local index,state=1,"prepare"
local oldPhase,newPhase
local function capture(job,version,nextState)
    local name=job.name.."_"..version..".png"
    state="waiting"
    assert(director:captureGameAsync(D.Path(assets,"frames",name),function(ok,_,size)
        assert(ok)
        print(string.format("[DRAPE] FRAME %s %.6f %.6f %dx%d",name,oldPhase,newPhase,size.width,size.height))
        state=nextState
    end))
end

assert(director:beginGameCapture())
director.entry:schedule(function()
    if index>#jobs then
        director:endGameCapture()
        print("[DRAPE] DONE jobs="..#jobs)
        D.App:shutdown()
        return true
    end
    local job=jobs[index]
    if state=="prepare" then
        camera:lookAt(job.camera.eye,job.camera.target)
        D.View.fieldOfView=job.camera.fov
        old.visible,new.visible=true,true
        old:stop()
        new:stop()
        assert(old:play(job.clip,true)>job.phase)
        assert(new:play(job.clip,true)>job.phase)
        state="advance"
    elseif state=="advance" and math.min(old.elapsed,new.elapsed)>=job.phase-.010 then
        old:pause()
        new:pause()
        oldPhase,newPhase=old.elapsed,new.elapsed
        assert(math.abs(oldPhase-newPhase)<.002)
        old.visible,new.visible=true,false
        state="before"
    elseif state=="before" then
        capture(job,"V26","swap")
    elseif state=="swap" then
        old.visible,new.visible=false,true
        state="after"
    elseif state=="after" then
        capture(job,"V27","advance_job")
    elseif state=="advance_job" then
        index,state=index+1,"prepare"
    end
    return false
end)
