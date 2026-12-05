local D=require("Dora")
local V,director=D.Vec3,D.Director
local scene=director.entry.scene
local folder=D.Path(D.Content.assetPath,"SmokeAssets","yongchang-v32-eyelid-clearance")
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

local front={0,1.24,2.64,.92}
local rear={0,1.24,-2.64,.92}
local strictR={2.64,1.24,0,.92}
local strictL={-2.64,1.24,0,.92}
local lowLeft={-2.18,.97,1.15,.94}
local right={2.08,1.30,.95,.94}
local left={-2.22,1.32,.94,.94}
local high={1.06,1.78,2.22,1.02}
local function pair(label,camera,held)
    return {{label.."_OLD",camera,held and "old" or "oldnobow"},
            {label.."_NEW",camera,held and "new" or "newnobow"}}
end
local headFront={0,1.91,1.48,1.86}
local headL={-1.46,1.91,0,1.86}
local headR={1.46,1.91,0,1.86}
local headBack={0,1.95,-1.46,1.87}
local head3Q={.90,1.99,1.21,1.87}
local headHigh={.73,2.40,1.38,1.86}
local fullFront={0,1.38,4.03,1.08}
local fullHigh={1.89,3.12,3.78,1.12}
local deepHead={.70,1.93,1.43,1.81}
local stages={
    {clip="Idle",t=.25,shots=pair("HEAD_FRONT",headFront,false)},
    {clip="Idle",t=.25,shots=pair("HEAD_LEFT",headL,false)},
    {clip="Idle",t=.25,shots=pair("HEAD_RIGHT",headR,false)},
    {clip="Idle",t=.25,shots=pair("HEAD_REAR",headBack,false)},
    {clip="Idle",t=.25,shots=pair("HEAD_3Q",head3Q,false)},
    {clip="CrossArms",t=.474,held=true,shots=pair("CROSS_LID",headFront,true)},
    {clip="TurnHead",t=.497,shots=pair("TURN_FRONT",headFront,false)},
    {clip="DeepBend",t=.497,held=true,shots=pair("DEEP_HEAD",deepHead,true)},
    {clip="Idle",t=.25,held=true,shots=pair("FULL_FRONT",fullFront,true)},
    {clip="Idle",t=.25,held=true,shots=pair("FULL_HIGH",fullHigh,true)},
    {clip="Walk",t=.82,held=true,shots=pair("WALK_HIGH",fullHigh,true)},
}

local step,index,wait,state,busy=1,1,nil,nil,false
assert(director:beginGameCapture())
print("[FOLLOW] VERSION "..D.App.version)
director.entry:schedule(function()
    if busy then return false end
    local run=stages[step]
    if not run then
        director:endGameCapture()
        print("[FOLLOW] DONE 22")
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
        print(string.format("[FOLLOW] POSE %s %s %.9f %s",shot[1],run.clip,t,shot[3]))
        wait=2
        return false
    elseif wait>0 then
        wait=wait-1
        return false
    end
    busy=true
    assert(director:captureGameAsync(D.Path(folder,shot[1]..".png"),function(ok,clock,size)
        assert(ok,shot[1])
        print(string.format("[FOLLOW] FRAME %s %.7f %dx%d",shot[1],clock,size.width,size.height))
        index=index+1
        if index>#run.shots then step=step+1;index=1;state=nil end
        busy=false
        wait=nil
    end))
    return false
end)
