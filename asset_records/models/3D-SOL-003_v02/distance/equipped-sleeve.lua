local D=require("Dora")
local V,Director=D.Vec3,D.Director
local folder=D.Path(D.Content.assetPath,"SmokeAssets","sol003-sleeve-v02-distance-a")
local scene=Director.entry.scene
local roles={"3D-SOL-001","3D-SOL-002","3D-SOL-003","3D-ENM-001"}
local gearNames={"bow","spear","shield"}
local scale=16/33.585
D.App.devMode=false
D.App.winSize=D.Size(1080,720)
Director.clearColor=D.Color(0xffeae3d7)
local camera=D.Camera3D()
Director:pushCamera(camera)
local light=D.DirectionalLight3D()
light.color,light.intensity=D.Color3(0xfffff2),.88
light.angleX,light.angleY,light.castShadow=-47,29,false
scene:addChild(light)
scene:addChild(assert(D.Model3D(D.Path(folder,"ground.glb"))))

local function node(parent,x,y,z)
    local child=D.Node3D()
    child.angleX,child.angleY,child.angleZ=x or 0,y or 0,z or 0
    parent:addChild(child)
    return child
end
local actors={}
for i,role in ipairs(roles) do
    local path=D.Path(folder,role)
    local actor=assert(D.Model3D(D.Path(path,"actor.glb")))
    assert(actor.materialCount>0,role)
    actor.scale=V(scale,scale,scale)
    actor.angleY=180
    actor.visible=false
    scene:addChild(actor)
    assert(actor:play("Idle",true)>0)
    local trial={actor=actor}
    if i==3 then
      trial.variants={ARCHIVE=actor}
      for _,k in ipairs({"BASE","NEW"}) do
        local m=assert(D.Model3D(D.Path(path,k:lower()..".glb")));assert(m.materialCount>0)
        m.scale=V(scale,scale,scale);m.angleY=180;m.visible=false;scene:addChild(m)
        assert(m:play("Idle",true)>0);trial.variants[k]=m
      end
    end
    if gearNames[i] then
        local data=assert(load(D.Content:load(D.Path(path,"equipment_track.lua")),"track"))()
        local name=gearNames[i]
        local cfg=data.config[name]
        local mesh=assert(D.Model3D(D.Path(path,"held.glb")))
        assert(mesh.materialCount>0,name)
        mesh.visible=false
        local root=node(scene)
        local yaw=node(root)
        local pitch=node(yaw)
        local roll=node(pitch)
        local offY=node(roll,0,cfg.angle[1],0)
        local offX=node(offY,cfg.angle[2],0,0)
        local offZ=node(offX,0,0,cfg.angle[3])
        local size=scale*cfg.scale
        mesh.scale=V(size,size,size)
        offZ:addChild(mesh)
        trial.root,trial.yaw,trial.pitch,trial.roll,trial.mesh=root,yaw,pitch,roll,mesh
        trial.samples,trial.rate,trial.points=data.tracks[name].Idle,data.rate,cfg.points
    end
    actors[i]=trial
    print(string.format("[EQUIPVIEW] LOADED %s %s",role,gearNames[i] or "none"))
end

local function place(trial,t)
    if not trial.mesh then return 0 end
    local frames=trial.samples
    local n=math.min(#frames-1,math.max(0,t*trial.rate))
    local i=math.min(math.floor(n)+1,#frames-1)
    local k=n+1-i
    local row={}
    for j=1,#frames[i] do row[j]=frames[i][j]+(frames[i+1][j]-frames[i][j])*k end
    local length=math.sqrt(row[4]^2+row[5]^2+row[6]^2+row[7]^2)
    for j=4,7 do row[j]=row[j]/length end
    local x,y,z,w=row[4],row[5],row[6],row[7]
    local owner=trial.actor
    trial.root.position=owner:convertToWorldSpace(V(row[1],row[2],row[3]))
    trial.root.angleY=owner.angleY
    trial.pitch.angleX=math.deg(math.asin(math.max(-1,math.min(1,2*(w*x-y*z)))))
    trial.yaw.angleY=math.deg(math.atan(2*(x*z+w*y),1-2*(x*x+y*y)))
    trial.roll.angleZ=math.deg(math.atan(2*(x*y+w*z),1-2*(x*x+z*z)))
    local error=0
    for j,p in ipairs(trial.points) do
        local k=8+(j-1)*3
        local a=owner:convertToWorldSpace(V(row[k],row[k+1],row[k+2]))
        local b=trial.mesh:convertToWorldSpace(V(p[1],p[2],p[3]))
        error=math.max(error,math.sqrt((a.x-b.x)^2+(a.y-b.y)^2+(a.z-b.z)^2))
    end
    assert(error<.0004,"control point alignment")
    return error
end

local views={
    {name="FAR15",height=15,pitch=56,yaw=-34,fov=52,step=1.80,order={3,1,4,2}},
    {name="FAR15_REAR",height=15,pitch=56,yaw=146,fov=52,step=1.80,order={2,4,1,3}},
}
local states={"EMPTY","ARCHIVE","BASE","NEW","BASE_BARE","NEW_BARE","EMPTY_AGAIN","BASE_AGAIN"}
local index,state,settle,waiting=1,1,nil,false
local capturedPose={}
assert(Director:beginGameCapture())
print("[EQUIPVIEW] BOOT "..D.App.version)
Director.entry:schedule(function()
    if waiting then return false end
    local shot=views[index]
    if not shot then
        Director:endGameCapture()
        print("[EQUIPVIEW] DONE 16")
        D.App:shutdown()
        return true
    end
    if #capturedPose==0 then
        if actors[1].actor.elapsed<.24 then return false end
        for i,trial in ipairs(actors) do
            trial.actor:pause()
            capturedPose[i]=trial.actor.elapsed
            if trial.variants then for k,m in pairs(trial.variants) do m:pause();assert(math.abs(m.elapsed-capturedPose[i])<.000001);print(string.format("[SLEEVE] IDLE %s %.8f",k,m.elapsed)) end end
            print(string.format("[EQUIPVIEW] IDLE %s %.8f",roles[i],capturedPose[i]))
        end
    end
    local mode=states[state]
    local name=shot.name.."_"..mode
    if settle==nil then
        local yaw,angle=math.rad(shot.yaw),math.rad(shot.pitch)
        local center=.34
        local distance=(shot.height-center)/math.tan(angle)
        camera:lookAt(V(distance*math.sin(yaw),shot.height,distance*math.cos(yaw)),V(0,center,0))
        D.View.fieldOfView=shot.fov
        local maximum=0
        for slot,i in ipairs(shot.order) do
            local x=(slot-2.5)*shot.step
            local trial=actors[i]
            trial.actor.position=V(x*math.cos(yaw),0,-x*math.sin(yaw))
            local isempty=mode=="EMPTY" or mode=="EMPTY_AGAIN"
            trial.actor.visible=not isempty
            if trial.variants then
              local label=(mode=="BASE_AGAIN" and "BASE" or mode:gsub("_BARE",""))
              for k,m in pairs(trial.variants) do m.position=trial.actor.position;m.visible=not isempty and k==label end
            end
            if trial.mesh then trial.mesh.visible=not isempty and not mode:find("_BARE") end
            maximum=math.max(maximum,place(trial,capturedPose[i]))
        end
        print(string.format("[EQUIPVIEW] PHASE %s %.2f %.2f %.2f %.2f %.2f %s %.9f",
            name,shot.height,shot.pitch,shot.yaw,shot.fov,shot.step,table.concat(shot.order,","),maximum))
        settle=2
        return false
    elseif settle>0 then
        settle=settle-1
        return false
    end
    waiting=true
    assert(Director:captureGameAsync(D.Path(folder,name..".png"),function(ok,when,size)
        assert(ok,name)
        print(string.format("[EQUIPVIEW] FRAME %s %.7f %dx%d",name,when,size.width,size.height))
        state=state+1
        if state>#states then
            state=1
            index=index+1
        end
        settle=nil
        waiting=false
    end))
    return false
end)
