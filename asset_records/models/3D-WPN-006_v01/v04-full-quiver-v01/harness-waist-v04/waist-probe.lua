local D=require("Dora")
local V,director=D.Vec3,D.Director
local scene=director.entry.scene
local folder=D.Path(D.Content.assetPath,"SmokeAssets","yongchang-v04-waist-retainer-final")
local track=assert(load(D.Content:load(D.Path(folder,"live-tracks.lua")),"track"))()
local pockets=assert(load(D.Content:load(D.Path(folder,"pocket-track.lua")),"pocket-track"))()
local bind=assert(load(D.Content:load(D.Path(folder,"live-rig.lua")),"live-rig"))()
local function model(file)
    local m=assert(D.Model3D(D.Path(folder,file)),file)
    assert(m.materialCount>0,file)
    return m
end
director.clearColor=D.Color(0xffeee9df)
local camera=D.Camera3D()
director:pushCamera(camera)
D.View.fieldOfView=35
local light=D.DirectionalLight3D()
light.color,light.intensity=D.Color3(0xfffff5),.95
light.angleX,light.angleY=-44,28
scene:addChild(light)
scene:addChild(model("ground.glb"))
local actor=model("live-actor.glb")
actor.angleY=180
scene:addChild(actor)
local rig=bind(actor,folder,track)
local anchor,pitch,tip=D.Node3D(),D.Node3D(),D.Node3D()
actor:addChild(anchor); anchor:addChild(pitch); pitch:addChild(tip)
local sash=model("waist-pockets.glb")
tip:addChild(sash)
local function placePocket(clip,t,visible)
    local rows=pockets.tracks[clip]
    local s=math.max(0,math.min(#rows-1,t*pockets.rate))
    local i=math.min(math.floor(s)+1,#rows-1)
    local f=s-i+1
    local a,b=rows[i],rows[i+1]
    local function mix(k)return a[k]+(b[k]-a[k])*f end
    local x,y,z,w=mix(4),mix(5),mix(6),mix(7)
    local m=math.sqrt(x*x+y*y+z*z+w*w)
    x,y,z,w=x/m,y/m,z/m,w/m
    anchor.position=V(mix(1),mix(2),mix(3))
    anchor.angleY=math.deg(math.atan(2*(x*z+w*y),1-2*(x*x+y*y)))
    pitch.angleX=math.deg(math.asin(math.max(-1,math.min(1,2*(w*x-y*z)))))
    tip.angleZ=math.deg(math.atan(2*(x*y+w*z),1-2*(x*x+z*z)))
    sash.visible=visible
end
local front={-.38,1.26,1.92}
local rear={.26,1.33,-1.95}
local side={-1.81,1.29,.59}
local wide={-.20,1.62,3.91}
local stages={
    {clip="Idle",t=.25,shots={
        {"FRONT_OLD",front,false,1.07},{"FRONT_FIT",front,true,1.07},
        {"REAR_OLD",rear,false,1.08},{"REAR_FIT",rear,true,1.08},
        {"SIDE_OLD",side,false,1.08},{"SIDE_FIT",side,true,1.08},
        {"FULL_FIT",wide,true,1.10}}},
    {clip="Walk",t=.49,shots={{"WALK_FIT",side,true,1.10}}},
    {clip="CrossArms",t=.19,shots={{"ELBOW_EARLY",front,true,1.10}}},
    {clip="CrossArms",t=.231,shots={{"CROSS_OLD",side,false,1.09},{"CROSS_FIT",side,true,1.09}}},
    {clip="CrossArms",t=.801,shots={{"ELBOW_LATE",front,true,1.10}}},
    {clip="BendKnee",t=.194,shots={{"KNEE_FIT",front,true,1.025}}},
    {clip="DeepBend",t=.49,shots={{"DEEP_FIT",side,true,.99}}},
    {clip="TurnHead",t=.5,shots={{"TURN_FIT",rear,true,1.06}}},
}
local step,j,ready,hold,busy=1,1,false,nil,false
assert(director:beginGameCapture())
print("[WAIST] VERSION "..D.App.version)
director.entry:schedule(function()
    if busy then return false end
    local s=stages[step]
    if not s then
        director:endGameCapture()
        print("[WAIST] DONE 15")
        D.App:shutdown()
        return true
    end
    local shot=s.shots[j]
    if not ready then
        rig:setArrowMask(31)
        assert(math.abs(actor:play(s.clip,true)-1)<1e-4,s.clip)
        ready="playing"
        return false
    end
    local t=rig:update(s.clip)
    placePocket(s.clip,t,shot[3])
    if ready=="playing" then
        if t<s.t then return false end
        actor:pause()
        ready="frozen"
    end
    if hold==nil then
        camera:lookAt(V(table.unpack(shot[2])),V(0,shot[4],0))
        print(string.format("[WAIST] POSE %s %s %.9f %s",shot[1],s.clip,t,tostring(shot[3])))
        hold=2
        return false
    elseif hold>0 then
        hold=hold-1
        return false
    end
    for i,point in ipairs(pockets.controls) do
        local w=sash:convertToWorldSpace(V(table.unpack(point)))
        print(string.format("[WAIST] POINT %s %d %.9f %.9f %.9f",shot[1],i,w.x,w.y,w.z))
    end
    busy=true
    assert(director:captureGameAsync(D.Path(folder,shot[1]..".png"),function(ok,clock,size)
        assert(ok,shot[1])
        print(string.format("[WAIST] FRAME %s %.7f %dx%d",shot[1],clock,size.width,size.height))
        j=j+1
        if j>#s.shots then step=step+1;j=1;ready=false end
        hold=nil
        busy=false
    end))
    return false
end)
