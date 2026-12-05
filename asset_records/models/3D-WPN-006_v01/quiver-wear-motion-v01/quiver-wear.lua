
local D=require("Dora")
local V,director=D.Vec3,D.Director
local scene=director.entry.scene
local folder=D.Path(D.Content.assetPath,"SmokeAssets","quiver-wear-motion-v01")
local track=assert(load(D.Content:load(D.Path(folder,"wear-track.lua")),"wear-track"))()
local function loadModel(file)
    local m=assert(D.Model3D(D.Path(folder,file)),file)
    assert(m.materialCount>0,file.." has no material")
    return m
end
local function childOf(parent,x,y,z)
    local part=D.Node3D()
    part.angleX,part.angleY,part.angleZ=x or 0,y or 0,z or 0
    parent:addChild(part)
    return part
end

D.App.devMode=false
D.App.winSize=D.Size(980,760)
director.clearColor=D.Color(0xffeee9df)
local camera=D.Camera3D()
director:pushCamera(camera)
D.View.fieldOfView=32
local light=D.DirectionalLight3D()
light.color,light.intensity=D.Color3(0xfffff5),.95
light.angleX,light.angleY=-44,28
scene:addChild(light)
local actor=loadModel("actor.glb")
actor.angleY=180
scene:addChild(actor)
local pivot=childOf(scene)
local yaw=childOf(pivot)
local pitch=childOf(yaw)
local roll=childOf(pitch)
local yoff=childOf(roll,0,track.angle[1],0)
local xoff=childOf(yoff,track.angle[2],0,0)
local zoff=childOf(xoff,0,0,track.angle[3])
local quiver=loadModel("wear-quiver.glb")
quiver.scale=V(track.scale,track.scale,track.scale)
zoff:addChild(quiver)

local function valueAt(frame,t)
    local n=math.max(0,math.min(#frame-1,t*track.rate))
    local index=math.min(math.floor(n)+1,#frame-1)
    local f=n+1-index
    local a,b=frame[index],frame[index+1]
    local out={}
    for j=1,#a do out[j]=a[j]+(b[j]-a[j])*f end
    local q=math.sqrt(out[4]^2+out[5]^2+out[6]^2+out[7]^2)
    for j=4,7 do out[j]=out[j]/q end
    return out
end
local function move(clip,t,shot)
    local p=valueAt(track.tracks[clip],t)
    local x,y,z,w=p[4],p[5],p[6],p[7]
    pivot.position=actor:convertToWorldSpace(V(p[1],p[2],p[3]))
    pivot.angleY=actor.angleY
    pitch.angleX=math.deg(math.asin(math.max(-1,math.min(1,2*(w*x-y*z)))))
    yaw.angleY=math.deg(math.atan(2*(x*z+w*y),1-2*(x*x+y*y)))
    roll.angleZ=math.deg(math.atan(2*(x*y+w*z),1-2*(x*x+z*z)))
    if not shot then return end
    for j,point in ipairs(track.points) do
        local i=8+3*(j-1)
        local ref=actor:convertToWorldSpace(V(p[i],p[i+1],p[i+2]))
        local live=quiver:convertToWorldSpace(V(point[1],point[2],point[3]))
        local error=math.sqrt((live.x-ref.x)^2+(live.y-ref.y)^2+(live.z-ref.z)^2)
        print(string.format("[QWEAR] POINT %s %d %.7f %.7f %.7f %.8f",shot,j,live.x,live.y,live.z,error))
        assert(error<.0004, "quiver transform differed")
    end
end

local rows={
    {key="IDLE_REAR",clip="Idle",at=.2,eye={1.43,1.81,-3.67}},
    {key="WALK_START",clip="Walk",at=.016,eye={-1.37,1.65,-3.66}},
    {key="WALK_REAR",clip="Walk",at=.5,eye={1.48,1.64,-3.61}},
    {key="RAISE",clip="RaiseHand",at=.5,eye={2.50,1.79,-3.10}},
    {key="CROSS",clip="CrossArms",at=.5,eye={1.90,1.75,-3.47}},
    {key="LOOK_REAR",clip="TurnHead",at=.5,eye={1.68,2.15,-3.43},pause=true},
    {key="TURN_REAR",clip="TurnHead",at=.5,eye={-.97,2.07,-3.83},turn=true},
}
local index,pending,activeClip=1,false,nil
assert(director:beginGameCapture(),"capture unavailable")
print(string.format("[QWEAR] BOOT %s materials=%d",D.App.version,quiver.materialCount))
director.entry:schedule(function()
    if index>#rows then
        director:endGameCapture()
        print("[QWEAR] DONE")
        D.App:shutdown()
        return true
    end
    if pending then return false end
    local shot=rows[index]
    if activeClip~=shot.clip then
        activeClip=shot.clip
        assert(math.abs(actor:play(activeClip,true)-1)<1e-4)
        return false
    end
    local t=actor.elapsed
    if not shot.turn and t<shot.at then
        move(activeClip,t)
        return false
    end
    actor:pause()
    if shot.turn then
        actor.angleY=105
        actor.position=V(.21,0,-.13)
    end
    local pos=actor.position
    camera:lookAt(V(shot.eye[1]+pos.x,shot.eye[2],shot.eye[3]+pos.z),V(pos.x,1.12,pos.z))
    print(string.format("[QWEAR] POSE %s %s %.6f %.1f %.7f %.7f",shot.key,activeClip,t,actor.angleY,pos.x,pos.z))
    move(activeClip,t,shot.key)
    pending=true
    assert(director:captureGameAsync(D.Path(folder,shot.key..".png"),function(ok,tick,size)
        assert(ok,"capture failed")
        print(string.format("[QWEAR] FRAME %s %.6f %dx%d",shot.key,tick,size.width,size.height))
        if not shot.pause and not shot.turn then actor:resume() end
        index=index+1
        pending=false
    end))
    return false
end)
