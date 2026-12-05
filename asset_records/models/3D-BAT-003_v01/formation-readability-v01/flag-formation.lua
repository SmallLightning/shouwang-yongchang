local D=require("Dora")
local V,director=D.Vec3,D.Director
local scene=director.entry.scene
local folder=D.Path(D.Content.assetPath,"SmokeAssets","b-flag-formation-v01-r2")
D.App.devMode=false
D.App.winSize=D.Size(1080,720)
director.clearColor=D.Color(0xffeae3d7)
local camera=D.Camera3D()
director:pushCamera(camera)
local light=D.DirectionalLight3D()
light.color,light.intensity=D.Color3(0xfffff2),.88
light.angleX,light.angleY,light.castShadow=-47,29,false
scene:addChild(light)

local function model(file)
    local item=assert(D.Model3D(D.Path(folder,file)))
    assert(item.materialCount>0,file)
    scene:addChild(item)
    return item
end
local ground=model("ground.glb")
assert(math.abs(ground:getWorldBoundsMax().y)<.00001)
local scale=16/33.585
local groups={
    {"3D-SOL-001",-1.50,.91},
    {"3D-SOL-002",1.50,.91},
    {"3D-SOL-003",-1.50,-.91},
    {"3D-ENM-001",1.50,-.91},
}
local actors,flags={}, {SQUAD={},ARMY={},SQUAD_FLANK={}}
for index,group in ipairs(groups) do
    for _,x in ipairs({-.25,.25}) do
        for _,z in ipairs({-.37,.37}) do
            local actor=model(group[1]..".glb")
            actor.position=V(group[2]+x,0,group[3]+z)
            actor.angleY=180
            actor.scale=V(scale,scale,scale)
            actor.visible=false
            assert(actor:play("Idle",true)>0)
            actors[#actors+1]=actor
            print(string.format("[FLAGVIEW] MEMBER %s %.3f %.3f",group[1],actor.position.x,actor.position.z))
        end
    end
    if index<=3 then
        for _,shape in ipairs({"SQUAD","ARMY","SQUAD_FLANK"}) do
            local file=shape=="ARMY" and "army.glb" or "squad.glb"
            local flag=model(file)
            flag.scale=V(scale,scale,scale)
            if shape=="SQUAD_FLANK" then
                flag.position=V(group[2]+.88,0,group[3])
            else
                flag.position=V(group[2],0,group[3]-.59)
            end
            flag.angleY=180
            flag.visible=false
            flags[shape][index]=flag
            assert(math.abs(flag:getWorldBoundsMin().y)<.00001)
            print(string.format("[FLAGVIEW] FLAG %s %s %.3f %.3f %.8f",shape,group[1],
                flag.position.x,flag.position.z,flag:getWorldBoundsMax().y))
        end
    end
end
local views={
    {name="HIGH8",height=8,pitch=56,yaw=24,fov=50},
    {name="FAR15",height=15,pitch=56,yaw=-34,fov=52},
    {name="FAR15_REAR",height=15,pitch=56,yaw=146,fov=52},
    {name="FAR15_EDGE",height=15,pitch=56,yaw=82,fov=52},
    {name="MAX45",height=45,pitch=72,yaw=-34,fov=56},
}
local states={"EMPTY","BARE","SQUAD","ARMY","SQUAD_ONLY","ARMY_ONLY","SQUAD_FLANK","SQUAD_FLANK_ONLY","BARE_AGAIN"}
local step,state,settle,waiting,paused=1,1,nil,false,false
assert(director:beginGameCapture())
print("[FLAGVIEW] BOOT "..D.App.version)
director.entry:schedule(function()
    if waiting then return false end
    local view=views[step]
    if not view then
        director:endGameCapture()
        print("[FLAGVIEW] DONE 45")
        D.App:shutdown()
        return true
    end
    if not paused then
        if actors[1].elapsed<.24 then return false end
        local first=actors[1].elapsed
        for _,actor in ipairs(actors) do
            actor:pause()
            assert(math.abs(actor.elapsed-first)<.002)
        end
        paused=true
        print(string.format("[FLAGVIEW] IDLE %.8f",first))
    end
    local mode=states[state]
    local name=view.name.."_"..mode
    if settle==nil then
        local yaw,angle=math.rad(view.yaw),math.rad(view.pitch)
        local center=.34
        local dist=(view.height-center)/math.tan(angle)
        camera:lookAt(V(dist*math.sin(yaw),view.height,dist*math.cos(yaw)),V(0,center,0))
        D.View.fieldOfView=view.fov
        for _,actor in ipairs(actors) do
            actor.visible=mode~="EMPTY" and not mode:find("_ONLY",1,true)
        end
        for shape,objects in pairs(flags) do
            for _,flag in ipairs(objects) do flag.visible=mode==shape or mode==shape.."_ONLY" end
        end
        print(string.format("[FLAGVIEW] PHASE %s %.2f %.2f %.2f %.2f",name,view.height,view.pitch,view.yaw,view.fov))
        settle=2
        return false
    elseif settle>0 then
        settle=settle-1
        return false
    end
    waiting=true
    assert(director:captureGameAsync(D.Path(folder,name..".png"),function(ok,clock,size)
        assert(ok,name)
        print(string.format("[FLAGVIEW] FRAME %s %.7f %dx%d",name,clock,size.width,size.height))
        state=state+1
        if state>#states then state=1
            step=step+1 end
        settle=nil
        waiting=false
    end))
    return false
end)
