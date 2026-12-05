local D=require("Dora")
local V,director=D.Vec3,D.Director
local dir=D.Path(D.Content.assetPath,"SmokeAssets","enm004-sleeve-taper-v29")
local scene=director.entry.scene
D.App.devMode=false
D.App.winSize=D.Size(1080,720)
director.clearColor=D.Color(0xffeae3d7)
local camera=D.Camera3D()
director:pushCamera(camera)
local light=D.DirectionalLight3D()
light.color,light.intensity=D.Color3(0xfffff2),.88
light.angleX,light.angleY,light.castShadow=-47,29,false
scene:addChild(light)
scene:addChild(assert(D.Model3D(D.Path(dir,"ground.glb"))))
local scale=16/33.585
local function load(file)
    local model=assert(D.Model3D(D.Path(dir,file)))
    model.scale=V(scale,scale,scale)
    model.angleY=180
    scene:addChild(model)
    assert(model.materialCount==1 and math.abs(model:getWorldBoundsMin().y)<1e-5)
    print(string.format("[SASH] INPUT %s restFloor=%.8f top=%.8f",file,model:getWorldBoundsMin().y,model:getWorldBoundsMax().y))
    return model
end
print(string.format("[SASH] BOOT Dora=%s sharedScale=%.9f",D.App.version,scale))
local old,new=load("previous.glb"),load("candidate.glb")
local jobs={}
for _, p in ipairs({
    {id="CLOSE_FRONT",height=1.04,pitch=12,yaw=0,fov=28,center=.50},
    {id="CLOSE_LEFT",height=1.04,pitch=12,yaw=90,fov=28,center=.50},
    {id="CLOSE_REAR",height=1.04,pitch=12,yaw=180,fov=28,center=.50},
    {id="CLOSE_OBL",height=1.04,pitch=12,yaw=34,fov=28,center=.50},
    {id="HIGH8",height=8,pitch=56,yaw=24,fov=50,center=.34},
    {id="FAR15",height=15,pitch=56,yaw=-34,fov=52,center=.34},
    {id="FAR15_FRONT",height=15,pitch=56,yaw=0,fov=52,center=.34},
    {id="FAR15_RIGHT",height=15,pitch=56,yaw=36,fov=52,center=.34},
}) do
    jobs[#jobs+1]={name=p.id,view=p,clip="Idle",time=.30,empty=true}
end
local motion={id="MOTION",height=1.10,pitch=13,yaw=35,fov=31,center=.49}
for _,p in ipairs({
    {"WALK_20","Walk",.20},{"WALK_50","Walk",.49},{"WALK_80","Walk",.80},
    {"BEND_23","DeepBend",.23},{"BEND_50","DeepBend",.49},{"BEND_77","DeepBend",.76},
    {"KNEE_50","BendKnee",.49},{"RAISE_50","RaiseHand",.49},{"CROSS_50","CrossArms",.49},
    {"CUE_18","Command_Cue_DRAFT",.17},{"CUE_35","Command_Cue_DRAFT",.349},
    {"CUE_65","Command_Cue_DRAFT",.649},{"CUE_95","Command_Cue_DRAFT",.946},
}) do
    jobs[#jobs+1]={name=p[1],view=motion,clip=p[2],time=p[3],empty=false}
end

local phaseIndex,state,role=1,"setup",1
local oldPhase,newPhase
local function set_view(shot)
    local yaw,pitch=math.rad(shot.yaw),math.rad(shot.pitch)
    local distance=(shot.height-shot.center)/math.tan(pitch)
    camera:lookAt(V(distance*math.sin(yaw),shot.height,distance*math.cos(yaw)),V(0,shot.center,0))
    D.View.fieldOfView=shot.fov
end

local function show(first,second)
    old.visible,new.visible=first,second
end
assert(director:beginGameCapture())
director.entry:schedule(function()
    if phaseIndex>#jobs then
        director:endGameCapture()
        print("[SASH] DONE jobs="..#jobs)
        D.App:shutdown()
        return true
    end
    local job=jobs[phaseIndex]
    local tags=job.empty and {"EMPTY","V28","V29"} or {"V28","V29"}
    if state=="setup" then
        set_view(job.view)
        show(true,true)
        old:stop()
        new:stop()
        assert(old:play(job.clip,true)>job.time)
        assert(new:play(job.clip,true)>job.time)
        state="wait"
    elseif state=="wait" and math.min(old.elapsed,new.elapsed)>=job.time then
        old:pause()
        new:pause()
        oldPhase,newPhase=old.elapsed,new.elapsed
        assert(math.abs(oldPhase-newPhase)<.002)
        show(tags[role]=="V28",tags[role]=="V29")
        state="settle"
    elseif state=="settle" then
        state="capture"
    elseif state=="capture" then
        local name=job.name.."_"..tags[role]..".png"
        state="await"
        assert(director:captureGameAsync(D.Path(dir,"frames",name),function(ok,_,size)
            assert(ok,name)
            print(string.format("[SASH] FRAME %s %.6f %.6f %dx%d",name,oldPhase,newPhase,size.width,size.height))
            if role<#tags then
                role=role+1
                show(tags[role]=="V28",tags[role]=="V29")
                state="settle"
            else
                phaseIndex,role,state=phaseIndex+1,1,"setup"
            end
        end))
    end
    return false
end)
