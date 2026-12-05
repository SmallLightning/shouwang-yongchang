
local D=require("Dora")
local V,director=D.Vec3,D.Director
local scene=director.entry.scene
local folder=D.Path(D.Content.assetPath,"SmokeAssets","attachment-probe-v01","equipment-follow")
local track=assert(load(D.Content:load(D.Path(folder,"equipment_track.lua")),"equipment_track"))()
local function model(file)
    local m=assert(D.Model3D(D.Path(folder,file)))
    assert(m.materialCount>0,"empty model: "..file)
    return m
end

D.App.devMode=false
D.App.winSize=D.Size(960,720)
director.clearColor=D.Color(0xffebe5da)
local camera=D.Camera3D()
director:pushCamera(camera)
local light=D.DirectionalLight3D()
light.color,light.intensity=D.Color3(0xfffff6),.97
light.angleX,light.angleY=-45,28
scene:addChild(light)
local actor=model("actor.glb")
actor.angleY=180
scene:addChild(actor)

local parts={}
local names={"bow","quiver","scabbard"}
for _,name in ipairs(names) do
    local cfg=track.config[name]
    local pivot,yaw,pitch,roll=D.Node3D(),D.Node3D(),D.Node3D(),D.Node3D()
    local mesh=model(name..".glb")
    pivot:addChild(yaw)
    yaw:addChild(pitch)
    pitch:addChild(roll)
    scene:addChild(pivot)
    mesh.scale=V(cfg.scale,cfg.scale,cfg.scale)
    local offY,offX,offZ=D.Node3D(),D.Node3D(),D.Node3D()
    roll:addChild(offY)
    offY:addChild(offX)
    offX:addChild(offZ)
    offZ:addChild(mesh)
    offY.angleY=cfg.angle[1]
    offX.angleX=cfg.angle[2]
    offZ.angleZ=cfg.angle[3]
    parts[name]={pivot=pivot,yaw=yaw,pitch=pitch,roll=roll,mesh=mesh,
        test=cfg.points,n_materials=mesh.materialCount}
    print(string.format("[GEAR] SOURCE %s materials=%d",name,mesh.materialCount))
end
local function sample(frames,t)
    local n=math.max(0,math.min(#frames-1,t*track.rate))
    local index=math.min(math.floor(n)+1,#frames-1)
    local k=n+1-index
    local a,b=frames[index],frames[index+1]
    local p={}
    for j=1,#a do p[j]=a[j]+(b[j]-a[j])*k end
    local len=math.sqrt(p[4]^2+p[5]^2+p[6]^2+p[7]^2)
    for j=4,7 do p[j]=p[j]/len end
    return p
end
local function drive(clip,t,label)
    for _,name in ipairs(names) do
        local item=parts[name]
        local p=sample(track.tracks[name][clip],t)
        local x,y,z,w=p[4],p[5],p[6],p[7]
        item.pivot.position=actor:convertToWorldSpace(V(p[1],p[2],p[3]))
        item.pivot.angleY=actor.angleY
        item.pitch.angleX=math.deg(math.asin(math.max(-1,math.min(1,2*(w*x-y*z)))))
        item.yaw.angleY=math.deg(math.atan(2*(x*z+w*y),1-2*(x*x+y*y)))
        item.roll.angleZ=math.deg(math.atan(2*(x*y+w*z),1-2*(x*x+z*z)))
        if label then
            local maxError=0
            for j,c in ipairs(item.test) do
                local i=8+(j-1)*3
                local expected=actor:convertToWorldSpace(V(p[i],p[i+1],p[i+2]))
                local actual=item.mesh:convertToWorldSpace(V(c[1],c[2],c[3]))
                local err=math.sqrt((actual.x-expected.x)^2+(actual.y-expected.y)^2+(actual.z-expected.z)^2)
                maxError=math.max(maxError,err)
                print(string.format("[GEAR] POINT %s %s %d %.7f %.7f %.7f %.8f",label,name,j,actual.x,actual.y,actual.z,err))
            end
            assert(maxError<.0004,"attachment error: "..name)
            print(string.format("[GEAR] MIN_Y %s %s %.7f",label,name,item.mesh:getWorldBoundsMin().y))
        end
    end
end

local views={
    {name="REST_REAR",clip="Idle",at=.20,eye={2.18,1.74,-3.7}},
    {name="WALK_FRONT",clip="Walk",at=.18,eye={-1.50,1.58,3.48}},
    {name="WALK_SIDE",clip="Walk",at=.40,eye={-3.50,1.62,1.65}},
    {name="WALK_HIGH",clip="Walk",at=.52,eye={1.43,4.53,-1.50}},
    {name="TURN_EQUIPPED",clip="Walk",at=.63,eye={1.98,1.66,-3.50},turn=true},
    {name="TURN_REMOVED",clip="Walk",at=.63,eye={1.98,1.66,-3.50},change="off"},
    {name="TURN_REEQUIPPED",clip="Walk",at=.63,eye={1.98,1.66,-3.50},change="on"},
}
local function change(mode)
    for _,name in ipairs(names) do
        local node=parts[name].pivot
        if mode=="off" then node:removeFromParent(false) else scene:addChild(node) end
    end
end
local clipName="Idle"
assert(math.abs(actor:play(clipName,true)-1)<1e-4)
assert(director:beginGameCapture(),"capture unavailable")
print(string.format("[GEAR] BOOT %s",D.App.version))
local index,waiting=1,false
director.entry:schedule(function()
    if index>#views then
        director:endGameCapture()
        print("[GEAR] DONE")
        D.App:shutdown()
        return true
    end
    if waiting then return false end
    local shot=views[index]
    if shot.clip~=clipName then
        clipName=shot.clip
        assert(math.abs(actor:play(clipName,true)-1)<1e-4)
        return false
    end
    local t=actor.elapsed
    if not shot.change and t<shot.at then
        drive(clipName,t)
        return false
    end
    actor:pause()
    if shot.turn then
        actor.angleY=135
        actor.position=V(.23,0,-.19)
    end
    if shot.change then change(shot.change) end
    local focus=actor.position
    camera:lookAt(V(shot.eye[1]+focus.x,shot.eye[2],shot.eye[3]+focus.z),V(focus.x,1.03,focus.z))
    D.View.fieldOfView=36
    print(string.format("[GEAR] POSE %s %s %.6f %.1f %.7f %.7f",shot.name,shot.clip,t,actor.angleY,focus.x,focus.z))
    if shot.change~="off" then drive(clipName,t,shot.name) end
    waiting=true
    assert(director:captureGameAsync(D.Path(folder,shot.name..".png"),function(ok,clock,size)
        assert(ok,"capture failed")
        print(string.format("[GEAR] FRAME %s %.6f %dx%d",shot.name,clock,size.width,size.height))
        if not shot.turn and not shot.change then actor:resume() end
        index=index+1
        waiting=false
    end))
    return false
end)
