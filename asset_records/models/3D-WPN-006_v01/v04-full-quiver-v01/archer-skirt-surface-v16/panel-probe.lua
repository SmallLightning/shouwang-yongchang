local D=require("Dora")
local V,director=D.Vec3,D.Director
local scene=director.entry.scene
local folder=D.Path(D.Content.assetPath,"SmokeAssets","yongchang-v16-panel-surface-probe")
local function model(path)
    local m=assert(D.Model3D(D.Path(folder,path)),path)
    assert(m.materialCount>0,path)
    scene:addChild(m)
    return m
end
model("ground.glb")
local models={old=model("old.glb"),morph=model("morph.glb"),baked=model("baked.glb")}
for _,m in pairs(models) do
    m.visible=false
    m.angleY=180
    assert(math.abs(m:play("DeepBend",true)-1)<1e-4)
end
director.clearColor=D.Color(0xffeee9df)
local camera=D.Camera3D()
director:pushCamera(camera)
D.View.fieldOfView=34
local light=D.DirectionalLight3D()
light.color,light.intensity=D.Color3(0xfffff5),.95
light.angleX,light.angleY=-44,28
scene:addChild(light)

local front={0,1.24,2.64,.92}
local high={1.06,1.78,2.22,1.02}
local right={2.08,1.30,.95,.94}
local shots={}
for _,view in ipairs({{"front",front},{"high",high},{"right",right}}) do
    for _,name in ipairs({"old","baked","morph"}) do
        shots[#shots+1]={view[1].."_"..name,view[2],name}
    end
end

assert(director:beginGameCapture())
local index,wait,busy,frozen=1,nil,false,false
director.entry:schedule(function()
    if busy then return false end
    if not frozen then
        local t=models.old.elapsed
        if t<.495 then return false end
        assert(math.abs(t-models.baked.elapsed)<.0001 and math.abs(t-models.morph.elapsed)<.0001)
        for _,m in pairs(models) do m:pause() end
        frozen=true
        print(string.format("[PANEL] PAUSE %.9f",t))
    end
    local shot=shots[index]
    if shot==nil then
        director:endGameCapture()
        print("[PANEL] DONE 9")
        D.App:shutdown()
        return true
    end
    if wait==nil then
        for name,m in pairs(models) do m.visible=name==shot[3] end
        local c=shot[2]
        camera:lookAt(V(c[1],c[2],c[3]),V(0,c[4],0))
        wait=2
        return false
    elseif wait>0 then
        wait=wait-1
        return false
    end
    busy=true
    assert(director:captureGameAsync(D.Path(folder,shot[1]..".png"),function(ok,clock,size)
        assert(ok,shot[1])
        print(string.format("[PANEL] FRAME %s %.7f %dx%d",shot[1],clock,size.width,size.height))
        index=index+1
        busy=false
        wait=nil
    end))
    return false
end)

