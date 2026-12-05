local D=require("Dora")
local V,director=D.Vec3,D.Director
local scene=director.entry.scene
local folder=D.Path(D.Content.assetPath,"SmokeAssets","yongchang-v05-shoulder-route-smooth")
local function model(path)
    local m=assert(D.Model3D(D.Path(folder,path)),path)
    assert(m.materialCount>0,path)
    return m
end
local actors={old=model("base-full.glb"),new=model("v05-full.glb"),
              oldworn=model("base-worn.glb"),newworn=model("v05-worn.glb")}
for _,m in pairs(actors) do
    m.angleY=180
    m.visible=false
    scene:addChild(m)
end
scene:addChild(model("ground.glb"))
director.clearColor=D.Color(0xffeee9df)
local camera=D.Camera3D()
director:pushCamera(camera)
D.View.fieldOfView=34
local light=D.DirectionalLight3D()
light.color,light.intensity=D.Color3(0xfffff5),.95
light.angleX,light.angleY=-44,28
scene:addChild(light)
local front={-.2,1.62,3.91,1.10}
local left={1.79,1.64,.26,1.47}
local frontnear={1.10,1.70,1.82,1.46}
local rear={1.34,1.82,-1.70,1.47}
local top={.49,2.82,1.17,1.44}
local stages={
    {clip="Idle",t=.25,held=true,shots={
       {"FRONT_OLD",front,"old"},{"FRONT_NEW",front,"new"},
       {"LEFT_OLD",left,"old"},{"LEFT_NEW",left,"new"},
       {"REAR_OLD",rear,"old"},{"REAR_NEW",rear,"new"},
       {"TOP_OLD",top,"old"},{"TOP_NEW",top,"new"}}},
    {clip="Walk",t=.49,held=true,shots={{"WALK_OLD",left,"old"},{"WALK_NEW",left,"new"}}},
    {clip="RaiseHand",t=.51,shots={{"RAISE_OLD",frontnear,"oldworn"},{"RAISE_NEW",frontnear,"newworn"}}},
    {clip="CrossArms",t=.231,shots={{"CROSS_OLD",frontnear,"oldworn"},{"CROSS_NEW",frontnear,"newworn"}}},
    {clip="TurnHead",t=.5,shots={{"TURN_OLD",rear,"oldworn"},{"TURN_NEW",rear,"newworn"}}},
    {clip="BendKnee",t=.52,shots={{"KNEE_NEW",left,"newworn"}}},
    {clip="DeepBend",t=.5,shots={{"DEEP_NEW",left,"newworn"}}},
}
local step,j,wait,playing,busy=1,1,nil,false,false
assert(director:beginGameCapture())
print("[SHOULDER] VERSION "..D.App.version)
assert(actors.new:hasNode("v05 continuous crossbody hemp"))
assert(not actors.new:hasNode("hemp shoulder bridge 5-6"))
assert(actors.new:hasNode("front sash pocket facing") and actors.new:hasNode("arrow_slot_3"))
assert(not actors.newworn:hasNode("bow_grip"))
director.entry:schedule(function()
    if busy then return false end
    local test=stages[step]
    if not test then
        director:endGameCapture()
        print("[SHOULDER] DONE 18")
        D.App:shutdown()
        return true
    end
    local old=test.held and actors.old or actors.oldworn
    local new=test.held and actors.new or actors.newworn
    local shot=test.shots[j]
    if not playing then
        assert(math.abs(old:play(test.clip,true)-1)<1e-4)
        assert(math.abs(new:play(test.clip,true)-1)<1e-4)
        playing="running"
        return false
    end
    if playing=="running" then
        if old.elapsed<test.t then return false end
        assert(math.abs(old.elapsed-new.elapsed)<.0001)
        old:pause(); new:pause()
        playing="paused"
    end
    if wait==nil then
        local p=shot[2]
        camera:lookAt(V(p[1],p[2],p[3]),V(0,p[4],0))
        for id,m in pairs(actors) do m.visible=id==shot[3] end
        print(string.format("[SHOULDER] POSE %s %s %.9f %s",shot[1],test.clip,old.elapsed,shot[3]))
        wait=2
        return false
    elseif wait>0 then
        wait=wait-1
        return false
    end
    busy=true
    assert(director:captureGameAsync(D.Path(folder,shot[1]..".png"),function(ok,t,size)
        assert(ok,shot[1])
        print(string.format("[SHOULDER] FRAME %s %.7f %dx%d",shot[1],t,size.width,size.height))
        j=j+1
        if j>#test.shots then step=step+1;j=1;playing=false end
        busy=false
        wait=nil
    end))
    return false
end)
