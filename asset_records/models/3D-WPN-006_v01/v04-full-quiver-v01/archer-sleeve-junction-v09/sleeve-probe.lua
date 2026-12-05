local D=require("Dora")
local V,director=D.Vec3,D.Director
local scene=director.entry.scene
local folder=D.Path(D.Content.assetPath,"SmokeAssets","yongchang-v09-sleeve-junction")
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

local front={0,1.55,2.50,1.26}
local right={1.50,1.72,1.94,1.24}
local left={-1.68,1.68,1.70,1.24}
local shoulder={.84,2.28,1.70,1.36}
local low={1.62,.94,1.84,1.19}
local function pair(label,camera,held)
    return {{label.."_OLD",camera,held and "old" or "oldnobow"},
            {label.."_NEW",camera,held and "new" or "newnobow"}}
end
local stages={
    {clip="Idle",t=.25,held=true,shots=pair("STAND_FRONT",front,true)},
    {clip="Idle",t=.25,held=true,shots=pair("STAND_HIGH",shoulder,true)},
    {clip="Walk",t=.49,held=true,shots=pair("WALK",right,true)},
    {clip="RaiseHand",t=.497,shots=pair("RAISE_L",left,false)},
    {clip="RaiseHand",t=.497,shots=pair("RAISE_R",right,false)},
    {clip="CrossArms",t=.497,shots=pair("CROSS_FRONT",front,false)},
    {clip="CrossArms",t=.497,shots=pair("CROSS_L",left,false)},
    {clip="CrossArms",t=.497,shots=pair("CROSS_R",right,false)},
    {clip="CrossArms",t=.497,shots=pair("CROSS_LOW",low,false)},
    {clip="CrossArms",t=.497,shots=pair("CROSS_HIGH",shoulder,false)},
    {clip="BendKnee",t=.53,shots=pair("BEND",left,false)},
}

local step,index,wait,state,busy=1,1,nil,nil,false
assert(director:beginGameCapture())
print("[SLEEVE] VERSION "..D.App.version)
director.entry:schedule(function()
    if busy then return false end
    local run=stages[step]
    if not run then
        director:endGameCapture()
        print("[SLEEVE] DONE 22")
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
        print(string.format("[SLEEVE] POSE %s %s %.9f %s",shot[1],run.clip,t,shot[3]))
        wait=2
        return false
    elseif wait>0 then
        wait=wait-1
        return false
    end
    busy=true
    assert(director:captureGameAsync(D.Path(folder,shot[1]..".png"),function(ok,clock,size)
        assert(ok,shot[1])
        print(string.format("[SLEEVE] FRAME %s %.7f %dx%d",shot[1],clock,size.width,size.height))
        index=index+1
        if index>#run.shots then step=step+1;index=1;state=nil end
        busy=false
        wait=nil
    end))
    return false
end)
