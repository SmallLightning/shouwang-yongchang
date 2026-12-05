local D=require("Dora")
local V,director=D.Vec3,D.Director
local scene=director.entry.scene
local folder=D.Path(D.Content.assetPath,"SmokeAssets","yongchang-v12-skirt-slit-refined")
local function model(path)
    local m=assert(D.Model3D(D.Path(folder,path)),path)
    assert(m.materialCount>0,path)
    return m
end
scene:addChild(model("ground.glb"))
local modes={
    old=model("old-worn-full.glb"),new=model("new-worn-full.glb"),
    oldnobow=model("old-no-bow.glb"),newnobow=model("new-no-bow.glb")
}
for key,v in pairs(modes) do
    v.visible=false
    v.angleY=180
    scene:addChild(v)
end
assert(not modes.newnobow:hasNode("bow_grip"))
director.clearColor=D.Color(0xffeee9df)
local camera=D.Camera3D()
director:pushCamera(camera)
D.View.fieldOfView=34
local light=D.DirectionalLight3D()
light.color,light.intensity=D.Color3(0xfffff5),.95
light.angleX,light.angleY=-44,28
scene:addChild(light)

local front={0,1.13,2.55,.88}
local rear={.1,1.15,-2.52,.89}
local right={2.3,1.16,.49,.89}
local left={-2.3,1.16,.53,.89}
local angle={1.56,1.36,1.85,.86}
local function pair(label,camera,held)
    return {{label.."_OLD",camera,held and "old" or "oldnobow"},
            {label.."_NEW",camera,held and "new" or "newnobow"}}
end
local stages={
    {clip="Idle",t=.25,held=true,shots=pair("STAND_FRONT",front,true)},
    {clip="Idle",t=.25,held=true,shots=pair("STAND_REAR",rear,true)},
    {clip="Idle",t=.25,held=true,shots=pair("STAND_R",right,true)},
    {clip="Walk",t=.23,held=true,shots=pair("WALK_R",right,true)},
    {clip="Walk",t=.49,held=true,shots=pair("WALK_L",left,true)},
    {clip="Walk",t=.49,held=true,shots=pair("WALK_FRONT",front,true)},
    {clip="Walk",t=.72,held=true,shots=pair("WALK_REAR",rear,true)},
    {clip="BendKnee",t=.497,shots=pair("BEND_R",right,false)},
    {clip="DeepBend",t=.497,shots=pair("DEEP_R",right,false)},
    {clip="DeepBend",t=.497,shots=pair("DEEP_L",left,false)},
    {clip="CrossArms",t=.497,shots=pair("CROSS",angle,false)},
}

local step,index,wait,state,busy=1,1,nil,nil,false
assert(director:beginGameCapture())
print("[SKIRT] VERSION "..D.App.version)
director.entry:schedule(function()
    if busy then return false end
    local run=stages[step]
    if not run then
        director:endGameCapture()
        print("[SKIRT] DONE 22")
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
        print(string.format("[SKIRT] POSE %s %s %.9f %s",shot[1],run.clip,t,shot[3]))
        wait=2
        return false
    elseif wait>0 then
        wait=wait-1
        return false
    end
    busy=true
    assert(director:captureGameAsync(D.Path(folder,shot[1]..".png"),function(ok,clock,size)
        assert(ok,shot[1])
        print(string.format("[SKIRT] FRAME %s %.7f %dx%d",shot[1],clock,size.width,size.height))
        index=index+1
        if index>#run.shots then step=step+1;index=1;state=nil end
        busy=false
        wait=nil
    end))
    return false
end)
