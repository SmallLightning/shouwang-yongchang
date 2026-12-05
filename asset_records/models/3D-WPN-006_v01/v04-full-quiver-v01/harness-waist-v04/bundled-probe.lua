local D=require("Dora")
local V,director=D.Vec3,D.Director
local scene=director.entry.scene
local folder=D.Path(D.Content.assetPath,"SmokeAssets","yongchang-v04-waist-retainer-bundled")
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
local bundled=model("3D-SOL-001_v04_WAIST_NATIVE.glb")
bundled.angleY=180
bundled.visible=false
scene:addChild(bundled)
assert(bundled:hasNode("front sash pocket facing") and bundled:hasNode("rear sash pocket facing"))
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
local rear={-1.51,1.37,-1.41}
local side={-1.81,1.29,.59}
local stages={
    {clip="Idle",t=.25,shots={
       {"FRONT_PARTS",front,true,1.07,false},{"FRONT_NATIVE",front,false,1.07,true},
       {"REAR_PARTS",rear,true,1.06,false},{"REAR_NATIVE",rear,false,1.06,true}}},
    {clip="Walk",t=.49,shots={
       {"WALK_PARTS",side,true,1.10,false},{"WALK_NATIVE",side,false,1.10,true}}}
}
local step,j,ready,hold,busy=1,1,false,nil,false
assert(director:beginGameCapture())
print("[WAIST] VERSION "..D.App.version)
director.entry:schedule(function()
    if busy then return false end
    local s=stages[step]
    if not s then
        director:endGameCapture()
        print("[WAIST] DONE 6")
        D.App:shutdown()
        return true
    end
    local shot=s.shots[j]
    if not ready then
        rig:setArrowMask(31)
        assert(math.abs(actor:play(s.clip,true)-1)<1e-4,s.clip)
        assert(math.abs(bundled:play(s.clip,true)-1)<1e-4,s.clip)
        ready="playing"
        return false
    end
    local t=rig:update(s.clip)
    placePocket(s.clip,t,shot[3])
    actor.visible=not shot[5]
    bundled.visible=shot[5]
    if ready=="playing" then
        if t<s.t then return false end
        assert(math.abs(bundled.elapsed-actor.elapsed)<.0001)
        actor:pause()
        bundled:pause()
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
