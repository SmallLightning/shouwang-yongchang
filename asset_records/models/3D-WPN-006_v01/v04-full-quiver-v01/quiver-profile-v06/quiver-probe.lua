local D=require("Dora")
local V,director=D.Vec3,D.Director
local scene=director.entry.scene
local folder=D.Path(D.Content.assetPath,"SmokeAssets","yongchang-v06-beveled-quiver-final")
local function model(path)
    local m=assert(D.Model3D(D.Path(folder,path)),path)
    assert(m.materialCount>0,path)
    return m
end
scene:addChild(model("ground.glb"))
local modes={
    bagold=model("old-loose.glb"),bagnew=model("new-loose.glb"),
    emptyold=model("old-empty.glb"),emptynew=model("new-empty.glb"),
    old=model("old-worn-full.glb"),new=model("new-worn-full.glb"),
    oldnobow=model("old-no-bow.glb"),newnobow=model("new-no-bow.glb")
}
for key,v in pairs(modes) do
    v.visible=false
    if key=="bagold" or key=="emptyold" then
        v.position=V(0,.355,0)
    elseif key~="bagnew" and key~="emptynew" then
        v.angleY=180
    end
    scene:addChild(v)
end
assert(modes.bagnew:hasNode("arrow_slot_3") and modes.bagnew:hasNode("quiver_body"))
assert(not modes.emptynew:hasNode("arrow_slot_3") and modes.emptynew:hasNode("quiver_body"))
assert(not modes.newnobow:hasNode("bow_grip"))
director.clearColor=D.Color(0xffeee9df)
local camera=D.Camera3D()
director:pushCamera(camera)
D.View.fieldOfView=34
local light=D.DirectionalLight3D()
light.color,light.intensity=D.Color3(0xfffff5),.95
light.angleX,light.angleY=-44,28
scene:addChild(light)

local face={.035,.45,-1.30,.43}
local side={1.30,.47,.01,.43}
local back={.1,.49,1.31,.43}
local top={.32,1.35,-.38,.57}
local opening={.42,.90,-.88,.48}
local frontActor={-.20,1.62,3.91,1.10}
local rear={1.20,1.86,-3.68,1.10}
local close={-.91,1.57,-2.68,1.21}
local stages={
    {clip="rest",shots={
      {"OBJECT_FRONT_OLD",face,"bagold"},{"OBJECT_FRONT_NEW",face,"bagnew"},
      {"OBJECT_SIDE_OLD",side,"bagold"},{"OBJECT_SIDE_NEW",side,"bagnew"},
      {"OBJECT_REAR_NEW",back,"bagnew"},{"OBJECT_TOP_NEW",top,"bagnew"},
      {"OPEN_OLD",opening,"emptyold"},{"OPEN_NEW",opening,"emptynew"},
      {"FULL_OLD",opening,"bagold"},{"FULL_NEW",opening,"bagnew"},
      {"TOP_EMPTY_NEW",top,"emptynew"}}},
    {clip="Idle",t=.25,held=true,shots={
      {"ACTOR_FRONT_OLD",frontActor,"old"},{"ACTOR_FRONT_NEW",frontActor,"new"},
      {"ACTOR_REAR_OLD",rear,"old"},{"ACTOR_REAR_NEW",rear,"new"}}},
    {clip="Walk",t=.49,held=true,shots={{"WALK_OLD",close,"old"},{"WALK_NEW",close,"new"}}},
    {clip="CrossArms",t=.231,shots={{"CROSS_OLD",close,"oldnobow"},{"CROSS_NEW",close,"newnobow"}}},
    {clip="TurnHead",t=.5,shots={{"TURN_OLD",close,"oldnobow"},{"TURN_NEW",close,"newnobow"}}},
}
local step,index,wait,state,busy=1,1,nil,nil,false
assert(director:beginGameCapture())
print("[QUIVER] VERSION "..D.App.version)
director.entry:schedule(function()
    if busy then return false end
    local run=stages[step]
    if not run then
        director:endGameCapture()
        print("[QUIVER] DONE 21")
        D.App:shutdown()
        return true
    end
    local old=run.held and modes.old or modes.oldnobow
    local new=run.held and modes.new or modes.newnobow
    local t=0
    if run.clip~="rest" then
        if not state then
            assert(math.abs(old:play(run.clip,true)-1)<1e-4)
            assert(math.abs(new:play(run.clip,true)-1)<1e-4)
            state="play"
            return false
        end
        t=old.elapsed
        if state=="play" then
            if t<run.t then return false end
            assert(math.abs(t-new.elapsed)<.0001)
            old:pause();new:pause()
            state="frozen"
        end
    end
    local shot=run.shots[index]
    if wait==nil then
        for k,v in pairs(modes) do v.visible=k==shot[3] end
        local c=shot[2]
        camera:lookAt(V(c[1],c[2],c[3]),V(0,c[4],0))
        print(string.format("[QUIVER] POSE %s %s %.9f %s",shot[1],run.clip,t,shot[3]))
        wait=2
        return false
    elseif wait>0 then
        wait=wait-1
        return false
    end
    busy=true
    assert(director:captureGameAsync(D.Path(folder,shot[1]..".png"),function(ok,clock,size)
        assert(ok,shot[1])
        print(string.format("[QUIVER] FRAME %s %.7f %dx%d",shot[1],clock,size.width,size.height))
        index=index+1
        if index>#run.shots then step=step+1;index=1;state=nil end
        busy=false
        wait=nil
    end))
    return false
end)
