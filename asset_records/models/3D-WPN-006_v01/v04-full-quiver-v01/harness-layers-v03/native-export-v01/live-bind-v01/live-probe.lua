local D=require("Dora")
local V,director=D.Vec3,D.Director
local scene=director.entry.scene
local folder=D.Path(D.Content.assetPath,"SmokeAssets","yongchang-v03-live-bind")
local data=assert(load(D.Content:load(D.Path(folder,"live-tracks.lua")),"track"))()
local bind=assert(load(D.Content:load(D.Path(folder,"live-rig.lua")),"live-rig"))()
local function model(name)
    local part=assert(D.Model3D(D.Path(folder,name)),name)
    assert(part.materialCount>0,name)
    return part
end
director.clearColor=D.Color(0xffeee9df)
local camera=D.Camera3D()
director:pushCamera(camera)
D.View.fieldOfView=36
local light=D.DirectionalLight3D()
light.color,light.intensity=D.Color3(0xfffff5),.95
light.angleX,light.angleY=-44,28
scene:addChild(light)
scene:addChild(model("ground.glb"))
local actor=model("live-actor.glb")
local reference=model("reference-complete.glb")
actor.angleY,reference.angleY=180,180
scene:addChild(actor)
scene:addChild(reference)
reference.visible=false
local rig=bind(actor,folder,data)
assert(not pcall(function()rig:setArrowPresent(6,false)end))
assert(not pcall(function()rig:setArrowMask(32)end))
assert(rig:arrowMask()==31 and not actor:hasNode("arrow_slot_3") and reference:hasNode("arrow_slot_3"))
print(string.format("[LIVE] MODEL %d %d",actor.materialCount,reference.materialCount))
local front={-.20,1.62,3.91}
local rear={1.20,1.86,-3.68}
local side={-2.65,1.42,1.61}
local stages={
    {clip="Idle",stop=.25,shots={
       {"REF_FRONT",front,"ref",31},{"LIVE_FRONT",front,"live",31},
       {"REF_REAR",rear,"ref",31},{"LIVE_REAR",rear,"live",31},
       {"ONE_REAR",rear,"live",27},{"EMPTY_REAR",rear,"live",0},{"RESTORE_REAR",rear,"live",31}}},
    {clip="Walk",shots={
       {"WALK_FULL",rear,"live",31,.12},{"WALK_ONE",rear,"live",27,.34},
       {"WALK_EMPTY",rear,"live",0,.56},{"WALK_RESTORE",rear,"live",31,.78}}},
    {clip="CrossArms",stop=.231,shots={{"CROSS_WORN",side,"live",31}}},
    {clip="TurnHead",rotate=true,shots={
       {"TURN_START",rear,"live",31,.12},{"TURN_MID",rear,"live",31,.40},{"TURN_END",rear,"live",31,.81}}},
}
local i,j,wait,active,busy,starts,images=1,1,nil,false,false,0,0
local function setState(mask)
    if mask==27 then
        rig:setArrowMask(31)
        rig:setArrowPresent(3,false)
    else
        rig:setArrowMask(mask)
    end
    assert(rig:arrowMask()==mask and rig.bag.visible)
end
local function tickPhase(test)
    if test.rotate then
        local f=math.min(1,math.max(0,actor.elapsed/.8))
        actor.angleY=180-75*f
        actor.position=V(.16*f,0,-.05*f)
    end
    return rig:update(test.clip)
end
local function writeControls(name)
    for _,bone in ipairs({"Chest","HandL"}) do
        for n,p in ipairs(data.controls) do
            local pos=rig.mounts[bone].tip:convertToWorldSpace(V(table.unpack(p)))
            print(string.format("[LIVE] POINT %s %s %d %.9f %.9f %.9f",name,bone,n,pos.x,pos.y,pos.z))
        end
    end
end
assert(director:beginGameCapture())
print("[LIVE] VERSION "..D.App.version)
director.entry:schedule(function()
    local test=stages[i]
    if not test then
        director:endGameCapture()
        assert(images==15 and starts==4)
        print("[LIVE] DONE 15")
        D.App:shutdown()
        return true
    end
    local shot=test.shots[j]
    if not active then
        actor.angleY=180
        actor.position=V(0,0,0)
        actor.visible=true
        reference.visible=false
        assert(math.abs(actor:play(test.clip,true)-1)<1e-4,test.clip)
        if i==1 then assert(math.abs(reference:play(test.clip,true)-1)<1e-4) end
        starts=starts+1
        setState(31)
        active="playing"
        print(string.format("[LIVE] START %s %d",test.clip,starts))
        return false
    end
    local t=tickPhase(test)
    if busy then return false end
    if test.stop and active=="playing" then
        if t<test.stop then return false end
        actor:pause()
        if i==1 then
            assert(math.abs(reference.elapsed-actor.elapsed)<.0001)
            reference:pause()
        end
        active="frozen"
    elseif not test.stop and t<shot[5] then
        return false
    end
    if wait==nil then
        camera:lookAt(V(table.unpack(shot[2])),V(0,1.10,0))
        setState(shot[4])
        reference.visible=shot[3]=="ref"
        actor.visible=not reference.visible
        wait=2
        return false
    elseif wait>0 then
        wait=wait-1
        return false
    end
    local name=shot[1]
    local pos=actor.position
    local angle=actor.angleY
    local request=actor.elapsed
    print(string.format("[LIVE] POSE %s %s %.9f %s %d %d %.9f %.9f %.9f %.9f %s",
        name,test.clip,request,shot[3],rig:arrowMask(),starts,angle,pos.x,pos.y,pos.z,tostring(actor.paused)))
    writeControls(name)
    busy=true
    assert(director:captureGameAsync(D.Path(folder,name..".png"),function(ok,time,size)
        assert(ok,name)
        local ended=actor.elapsed
        print(string.format("[LIVE] FRAME %s %.9f %.7f %dx%d",name,ended,time,size.width,size.height))
        images=images+1
        j=j+1
        if j>#test.shots then i=i+1;j=1;active=false end
        busy=false
        wait=nil
    end))
    return false
end)
