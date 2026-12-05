local D=require("Dora")
local V,director=D.Vec3,D.Director
local scene=director.entry.scene
local root=D.Path(D.Content.assetPath,"SmokeAssets","b-r1-forward-travel-v01-r3")
local config=assert(load(D.Content:load(D.Path(root,"travel-profile.lua")),"profile"))()
local roles={"3D-SOL-001","3D-SOL-002","3D-SOL-003","3D-ENM-001"}
local modes={"BASE","POSE","SYNC"}
D.App.devMode=false
D.App.winSize=D.Size(1152,648)
director.clearColor=D.Color(0xffe6e0d7)
local camera=D.Camera3D()
director:pushCamera(camera)
camera:lookAt(V(1.48,.31,3.23),V(0,.31,.56))
D.View.fieldOfView=35
local light=D.DirectionalLight3D()
light.color,light.intensity=D.Color3(0xffffff),1
light.angleX,light.angleY=-42,28
scene:addChild(light)
local floor=assert(D.Model3D(D.Path(root,"ground.glb")))
scene:addChild(floor)
assert(math.abs(floor:getWorldBoundsMax().y)<.000001)

local scale=16/33.585
local run={}
local function actor_list(fn)
    for _,actor in ipairs(run) do fn(actor) end
end
local function travelled(elapsed,tabledata,mode)
    if mode~="SYNC" then return tabledata.distance*elapsed end
    local whole=math.floor(elapsed)
    local n=(elapsed-whole)*config.rate
    local key=math.min(math.floor(n)+1,config.rate)
    local weight=n+1-key
    local values=tabledata.walk
    return whole*tabledata.distance+values[key]+(values[key+1]-values[key])*weight
end
for i,role in ipairs(roles) do
    for _,mode in ipairs(modes) do
        local path=mode=="BASE" and "loop.glb" or "moving-contact.glb"
        local actor=assert(D.Model3D(D.Path(root,role,path)))
        scene:addChild(actor)
        actor.position=V((i-2.5)*.58,0,0)
        actor.scale=V(scale,scale,scale)
        actor.angleY=180
        actor.visible=false
        assert(actor.materialCount>0)
        assert(math.abs(actor:play("Walk",true)-1)<.0001)
        run[#run+1]={role=role,mode=mode,actor=actor,lane=actor.position.x}
    end
end
local samples={
    {name="FIRST_SWING",elapsed=.17},
    {name="FIRST_STANCE",elapsed=.34},
    {name="SECOND_SWING",elapsed=.65},
    {name="SECOND_STANCE",elapsed=.83},
    {name="LOOP_REPEAT",elapsed=1.17},
}
local index,state,settle,waiting,frozen,frame=1,1,nil,false,false,0
local function drive()
    frame=frame+1
    actor_list(function(item)
        local actor=item.actor
        local elapsed=actor.elapsed
        local z=travelled(elapsed,config.roles[item.role],item.mode)
        actor.position=V(item.lane,0,z)
        print(string.format("[TRAVEL] PATH %d %s %s %.9f %.9f %.9f %.1f",
            frame,item.role,item.mode,elapsed,actor.position.x,actor.position.z,actor.angleY))
    end)
end
assert(director:beginGameCapture())
print("[TRAVEL] BOOT "..D.App.version)
director.entry:schedule(function()
    if waiting then return false end
    local sample=samples[index]
    if not sample then
        if run[1].actor.elapsed<1.52 then drive();return false end
        drive()
        director:endGameCapture()
        print(string.format("[TRAVEL] DONE %d 15",frame))
        D.App:shutdown()
        return true
    end
    if not frozen then
        drive()
        if run[1].actor.elapsed<sample.elapsed then return false end
        local elapsed=run[1].actor.elapsed
        actor_list(function(item)
            item.actor:pause()
            assert(math.abs(item.actor.elapsed-elapsed)<.001)
        end)
        frozen=true
    end
    local mode=modes[state]
    local name=sample.name.."_"..mode
    if settle==nil then
        actor_list(function(item) item.actor.visible=item.mode==mode end)
        settle=2
        return false
    elseif settle>0 then
        settle=settle-1
        return false
    end
    waiting=true
    assert(director:captureGameAsync(D.Path(root,name..".png"),function(ok,clock,size)
        assert(ok,name)
        print(string.format("[TRAVEL] FRAME %s %.7f %dx%d path=%d elapsed=%.9f",
            name,clock,size.width,size.height,frame,run[1].actor.elapsed))
        state=state+1
        if state>#modes then
            state=1
            index=index+1
            frozen=false
            actor_list(function(item) item.actor:resume() end)
        end
        waiting=false
        settle=nil
    end))
    return false
end)
