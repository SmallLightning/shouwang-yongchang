local D=require("Dora")
local V,director=D.Vec3,D.Director
local scene=director.entry.scene
local folder=D.Path(D.Content.assetPath,"SmokeAssets","b-r1-walk-loop-v03")
D.App.devMode=false
D.App.winSize=D.Size(1152,648)
director.clearColor=D.Color(0xffe6e0d7)
local camera=D.Camera3D()
director:pushCamera(camera)
camera:lookAt(V(0,.56,2.95),V(0,.56,0))
D.View.fieldOfView=28
local light=D.DirectionalLight3D()
light.color,light.intensity=D.Color3(0xffffff),1
light.angleX,light.angleY=-42,28
scene:addChild(light)

local roles={"3D-SOL-001","3D-SOL-002","3D-SOL-003","3D-ENM-001"}
local names={"grounded","loop"}
local models={}
local scale=16/33.585
local function actors(callback)
    for i,pair in ipairs(models) do
        for _,name in ipairs(names) do callback(pair[name],roles[i],name) end
    end
end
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
        models[i][name]=actor
    end
end
actors(function(actor)
    assert(math.abs(actor:play("Walk",true)-1)<1e-4)
end)
local samples={
    {name="CENTRAL_CONTROL",time=.480},
    {name="BEFORE_TWO",time=.961},
    {name="BEFORE_ONE",time=.979},
    {name="AT_SEAM",time=.997},
    {name="AFTER_ONE",time=1.013},
    {name="AFTER_TWO",time=1.029},
    {name="SECOND_CENTRAL",time=1.480},
}
local index,state,settle,waiting,frozen=1,1,nil,false,false
assert(director:beginGameCapture())
print("[WLOOP] BOOT "..D.App.version)
director.entry:schedule(function()
    if waiting then return false end
    local sample=samples[index]
    if not sample then
        director:endGameCapture()
        print("[WLOOP] DONE 14")
        D.App:shutdown()
        return true
    end
    if not frozen then
        local master=models[1].grounded.elapsed
        if master<sample.time then return false end
        actors(function(actor,role,name)
            actor:pause()
            assert(math.abs(actor.elapsed-master)<.001,role)
            print(string.format("[WLOOP] PHASE %s %s %s %.8f",sample.name,role,name,actor.elapsed))
        end)
        frozen=true
    end
    local name=names[state]
    local filename=sample.name.."_"..name:upper()
    if settle==nil then
        actors(function(actor,_,kind) actor.visible=kind==name end)
        settle=2
        return false
    elseif settle>0 then
        settle=settle-1
        return false
    end
    waiting=true
    assert(director:captureGameAsync(D.Path(folder,filename..".png"),function(ok,clock,size)
        assert(ok,filename)
        print(string.format("[WLOOP] FRAME %s %.7f %dx%d",filename,clock,size.width,size.height))
        state=state+1
        if state>#names then
            state=1
            index=index+1
            frozen=false
            actors(function(actor) actor:resume() end)
        end
        waiting=false
        settle=nil
    end))
    return false
end)
