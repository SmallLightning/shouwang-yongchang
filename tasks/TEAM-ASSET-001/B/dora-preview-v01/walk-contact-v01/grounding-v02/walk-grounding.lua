local D=require("Dora")
local V,director=D.Vec3,D.Director
local scene=director.entry.scene
local folder=D.Path(D.Content.assetPath,"SmokeAssets","b-r1-walk-grounding-v02-r3")
D.App.devMode=false
D.App.winSize=D.Size(1152,648)
director.clearColor=D.Color(0xffe6e0d7)
local camera=D.Camera3D()
director:pushCamera(camera)
camera:lookAt(V(0,.14,2.8),V(0,.14,0))
D.View.fieldOfView=27
local light=D.DirectionalLight3D()
light.color,light.intensity=D.Color3(0xffffff),1
light.angleX,light.angleY=-42,28
scene:addChild(light)
local ground=assert(D.Model3D(D.Path(folder,"ground.glb")))
scene:addChild(ground)
assert(math.abs(ground:getWorldBoundsMax().y)<1e-6)

local roles={"3D-SOL-001","3D-SOL-002","3D-SOL-003","3D-ENM-001"}
local names={"original","grounded"}
local models={}
local scale=16/33.585
for i,role in ipairs(roles) do
    models[i]={}
    for _,name in ipairs(names) do
        local actor=assert(D.Model3D(D.Path(folder,role,name..".glb")))
        scene:addChild(actor)
        actor.position=V((i-2.5)*.56,0,0)
        actor.scale=V(scale,scale,scale)
        actor.angleY=140
        actor.visible=false
        assert(actor.materialCount>0,role)
        assert(math.abs(actor:play("Idle",true)-1)<1e-4,role)
        models[i][name]=actor
        print(string.format("[GROUND] MODEL %s %s %d",role,name,actor.materialCount))
    end
end
local samples={
    {name="EMPTY",clip="Idle",time=0,blank=true},
    {name="IDLE",clip="Idle",time=.115},
    {name="START",clip="Walk",time=.014},
    {name="EARLY",clip="Walk",time=.298},
    {name="MID",clip="Walk",time=.490},
    {name="LATE",clip="Walk",time=.805},
    {name="SECOND_LOOP",clip="Walk",time=.014,wrap=true},
}
local captures={
    {name="ORIGINAL_CLEAR",actor="original",ground=false},
    {name="GROUNDED_CLEAR",actor="grounded",ground=false},
    {name="ORIGINAL_FLOOR",actor="original",ground=true},
    {name="GROUNDED_FLOOR",actor="grounded",ground=true},
}
local emptyCaptures={{name="CLEAR",ground=false},{name="FLOOR",ground=true}}
local index,state,settle,waiting,clip=1,1,nil,false,"Idle"
local frozen,wrap_seen,previous=false,false,0
assert(director:beginGameCapture())
print("[GROUND] BOOT "..D.App.version)
director.entry:schedule(function()
    if waiting then return false end
    local sample=samples[index]
    if not sample then
        director:endGameCapture()
        print("[GROUND] DONE 26")
        D.App:shutdown()
        return true
    end
    if sample.clip~=clip then
        clip=sample.clip
        for _,pair in ipairs(models) do
            for _,actor in pairs(pair) do assert(math.abs(actor:play(clip,true)-1)<1e-4) end
        end
        return false
    end
    if not frozen then
        local t=models[1].original.elapsed
        if sample.wrap then
            if not wrap_seen and (t>=1 or previous>t) then
                wrap_seen=true
                print(string.format("[GROUND] WRAP %.8f %.8f",previous,t))
            end
            previous=t
            if not wrap_seen or t%1<sample.time then return false end
        elseif t<sample.time then
            return false
        end
        for i,pair in ipairs(models) do
            for _,name in ipairs(names) do
                local actor=pair[name]
                actor:pause()
                assert(math.abs(actor.elapsed-t)<.001,roles[i])
                print(string.format("[GROUND] PHASE %s %s %s %.8f",sample.name,roles[i],name,actor.elapsed))
            end
        end
        frozen=true
    end
    local sequence=sample.blank and emptyCaptures or captures
    local capture=sequence[state]
    local filename=sample.name.."_"..capture.name
    if settle==nil then
        ground.visible=capture.ground
        for _,pair in ipairs(models) do
            for _,name in ipairs(names) do pair[name].visible=not sample.blank and capture.actor==name end
        end
        settle=2
        return false
    elseif settle>0 then
        settle=settle-1
        return false
    end
    waiting=true
    assert(director:captureGameAsync(D.Path(folder,filename..".png"),function(ok,clock,size)
        assert(ok,filename)
        print(string.format("[GROUND] FRAME %s %.7f %dx%d",filename,clock,size.width,size.height))
        state=state+1
        if state>#sequence then
            state=1
            index=index+1
            previous=models[1].original.elapsed
            frozen=false
            for _,pair in ipairs(models) do
                for _,actor in pairs(pair) do actor:resume() end
            end
        end
        settle=nil
        waiting=false
    end))
    return false
end)
