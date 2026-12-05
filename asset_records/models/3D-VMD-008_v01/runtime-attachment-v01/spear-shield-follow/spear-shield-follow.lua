
local D=require("Dora")
local V,director=D.Vec3,D.Director
local scene=director.entry.scene
local root=D.Path(D.Content.assetPath,"SmokeAssets","attachment-probe-v01","spear-shield-follow")
local cases={"spear","shield"}
local shots={
 {name="IDLE",clip="Idle",at=.20,camera={1.45,1.65,4.78}},
 {name="WALK_FRONT",clip="Walk",at=.20,camera={-1.15,1.65,4.68}},
 {name="WALK_SIDE",clip="Walk",at=.36,camera={-4.38,1.7,1.65}},
 {name="WALK_HIGH",clip="Walk",at=.49,camera={-1.45,4.92,1.2}},
 {name="TURN",clip="Walk",at=.64,camera={1.75,1.57,4.62},turn=true},
 {name="UNMOUNT",clip="Walk",at=.64,camera={1.75,1.57,4.62},mount=false},
 {name="REMOUNT",clip="Walk",at=.64,camera={1.75,1.57,4.62},mount=true},
}

D.App.devMode=false
D.App.winSize=D.Size(960,720)
director.clearColor=D.Color(0xffebe5da)
local camera=D.Camera3D()
director:pushCamera(camera)
local light=D.DirectionalLight3D()
light.color,light.intensity=D.Color3(0xfffff6),.97
light.angleX,light.angleY=-45,28
scene:addChild(light)
D.View.fieldOfView=36

local function model(folder,file)
    local node=assert(D.Model3D(D.Path(folder,file)))
    assert(node.materialCount>0,"empty model: "..file)
    return node
end
local function node(parent,x,y,z)
    local child=D.Node3D()
    child.angleX=x or 0
    child.angleY=y or 0
    child.angleZ=z or 0
    parent:addChild(child)
    return child
end
local function create(name)
    local folder=D.Path(root,name)
    local parsed=assert(load(D.Content:load(D.Path(folder,"equipment_track.lua")),"track"))()
    local cfg=parsed.config[name]
    local actor=model(folder,"actor.glb")
    scene:addChild(actor)
    actor.angleY=180
    assert(math.abs(actor:play("Idle",true)-1)<1e-4)
    local rootNode=node(scene)
    local yaw=node(rootNode)
    local pitch=node(yaw)
    local roll=node(pitch)
    local offsetY=node(roll,0,cfg.angle[1],0)
    local offsetX=node(offsetY,cfg.angle[2],0,0)
    local offsetZ=node(offsetX,0,0,cfg.angle[3])
    local equipment=model(folder,name..".glb")
    equipment.scale=V(cfg.scale,cfg.scale,cfg.scale)
    offsetZ:addChild(equipment)
    print(string.format("[ROLES] SOURCE %s materials=%d",name,equipment.materialCount))
    return {name=name,actor=actor,rootNode=rootNode,yaw=yaw,pitch=pitch,roll=roll,mesh=equipment,
            cfg=cfg,track=parsed.tracks[name],rate=parsed.rate,mounted=true,clip="Idle"}
end
local function sample(frames,rate,t)
    local n=math.max(0,math.min(#frames-1,t*rate))
    local i=math.min(math.floor(n)+1,#frames-1)
    local weight=n+1-i
    local a,b=frames[i],frames[i+1]
    local pose={}
    for j=1,#a do pose[j]=a[j]+(b[j]-a[j])*weight end
    local qlen=math.sqrt(pose[4]^2+pose[5]^2+pose[6]^2+pose[7]^2)
    for j=4,7 do pose[j]=pose[j]/qlen end
    return pose
end
local function drive(trial,t,key)
    if not trial.mounted then return end
    local p=sample(trial.track[trial.clip],trial.rate,t)
    local x,y,z,w=p[4],p[5],p[6],p[7]
    trial.rootNode.position=trial.actor:convertToWorldSpace(V(p[1],p[2],p[3]))
    trial.rootNode.angleY=trial.actor.angleY
    trial.pitch.angleX=math.deg(math.asin(math.max(-1,math.min(1,2*(w*x-y*z)))))
    trial.yaw.angleY=math.deg(math.atan(2*(x*z+w*y),1-2*(x*x+y*y)))
    trial.roll.angleZ=math.deg(math.atan(2*(x*y+w*z),1-2*(x*x+z*z)))
    if not key then return end
    local maxError=0
    for j,c in ipairs(trial.cfg.points) do
        local i=8+(j-1)*3
        local expected=trial.actor:convertToWorldSpace(V(p[i],p[i+1],p[i+2]))
        local actual=trial.mesh:convertToWorldSpace(V(c[1],c[2],c[3]))
        local err=math.sqrt((actual.x-expected.x)^2+(actual.y-expected.y)^2+(actual.z-expected.z)^2)
        maxError=math.max(maxError,err)
        print(string.format("[ROLES] POINT %s %d %.7f %.7f %.7f %.8f",key,j,actual.x,actual.y,actual.z,err))
    end
    assert(maxError<.0004,"equipment transform differed: "..key)
    print(string.format("[ROLES] MIN_Y %s %.7f",key,trial.mesh:getWorldBoundsMin().y))
end

assert(director:beginGameCapture(),"capture unavailable")
print(string.format("[ROLES] BOOT %s",D.App.version))
local caseId,shotId,waiting=1,1,false
local trial=create(cases[1])
director.entry:schedule(function()
    if caseId>#cases then
        director:endGameCapture()
        print("[ROLES] DONE")
        D.App:shutdown()
        return true
    end
    if waiting then return false end
    if not trial then
        trial=create(cases[caseId])
        return false
    end
    local shot=shots[shotId]
    if trial.clip~=shot.clip then
        trial.clip=shot.clip
        assert(math.abs(trial.actor:play(shot.clip,true)-1)<1e-4)
        return false
    end
    local t=trial.actor.elapsed
    if shot.mount==nil and t<shot.at then
        drive(trial,t)
        return false
    end
    trial.actor:pause()
    if shot.turn then
        trial.actor.angleY=135
        trial.actor.position=V(.23,0,-.19)
    end
    if shot.mount==false then
        trial.rootNode:removeFromParent(false)
        trial.mounted=false
    elseif shot.mount==true then
        scene:addChild(trial.rootNode)
        trial.mounted=true
    end
    local focus=trial.actor.position
    local eye=shot.camera
    camera:lookAt(V(eye[1]+focus.x,eye[2],eye[3]+focus.z),V(focus.x,1.17,focus.z))
    local target=string.upper(trial.name).."_"..shot.name
    print(string.format("[ROLES] POSE %s %s %.6f %.1f %.7f %.7f",target,shot.clip,t,trial.actor.angleY,focus.x,focus.z))
    drive(trial,t,target)
    waiting=true
    assert(director:captureGameAsync(D.Path(root,target..".png"),function(ok,clock,size)
        assert(ok,"capture failed")
        print(string.format("[ROLES] FRAME %s %.6f %dx%d",target,clock,size.width,size.height))
        if shotId==#shots then
            trial.rootNode:removeFromParent()
            trial.actor:removeFromParent()
            trial=nil
            caseId=caseId+1
            shotId=1
        else
            if not shot.turn and shot.mount==nil then trial.actor:resume() end
            shotId=shotId+1
        end
        waiting=false
    end))
    return false
end)
