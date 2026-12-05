local D=require("Dora")
local V,director=D.Vec3,D.Director
local dir=D.Path(D.Content.assetPath,"SmokeAssets","b-first-wave-props20")
D.App.devMode=false
D.App.winSize=D.Size(1080,720)
director.clearColor=D.Color(0xffeae3d7)
local camera=D.Camera3D()
director:pushCamera(camera)
local scene=director.entry.scene
local function light(x,y,intensity)
    local lamp=D.DirectionalLight3D()
    lamp.color,lamp.intensity=D.Color3(0xfffff2),intensity
    lamp.angleX,lamp.angleY,lamp.castShadow=x,y,false
    scene:addChild(lamp)
end
light(-47,29,.88)
light(-30,-148,.50)
local items={"WPN002","WPN003","WPN004","WPN005","WPN006","WPN007","WPN008","BAT003"}
local views={
    {id="FRONT",yaw=0,pitch=0},{id="BACK",yaw=180,pitch=0},
    {id="SIDE",yaw=90,pitch=0},{id="OBLIQUE",yaw=35,pitch=18},
    {id="HIGH",yaw=-25,pitch=77},
}
local models,bounds={},{}
for _,name in ipairs(items) do
    local m=assert(D.Model3D(D.Path(dir,name..".glb")))
    m.angleY=180
    scene:addChild(m)
    local lo,hi=m:getWorldBoundsMin(),m:getWorldBoundsMax()
    local center=V((lo.x+hi.x)/2,(lo.y+hi.y)/2,(lo.z+hi.z)/2)
    local w,h,d=hi.x-lo.x,hi.y-lo.y,hi.z-lo.z
    assert(w>0 and h>0 and d>0 and m.materialCount>0)
    bounds[name]={center=center,radius=math.sqrt(w*w+h*h+d*d)*.5}
    models[name]=m
    m.visible=false
    print(string.format("[PROP20] LOAD %s materials=%d bounds=%.8f %.8f %.8f",name,m.materialCount,w,h,d))
end
local shots={}
for _,name in ipairs(items) do
    for _,view in ipairs(views) do shots[#shots+1]={name=name,view=view} end
end
local index,state=0,"setup"
assert(director:beginGameCapture())
director.entry:schedule(function()
    if index>#shots then
        director:endGameCapture()
        print("[PROP20] DONE views="..#shots.." blank=1 Dora="..D.App.version)
        D.App:shutdown()
        return true
    end
    local shot=shots[index]
    if state=="setup" then
        for name,m in pairs(models) do m.visible=shot and shot.name==name or false end
        if shot then
            local view,b=shot.view,bounds[shot.name]
            local c=b.center
            local yaw,pitch=math.rad(view.yaw),math.rad(view.pitch)
            local fov=34
            local distance=1.10*b.radius/math.sin(math.rad(fov/2))
            camera:lookAt(V(c.x+distance*math.sin(yaw)*math.cos(pitch),c.y+distance*math.sin(pitch),
                            c.z+distance*math.cos(yaw)*math.cos(pitch)),c)
            D.View.fieldOfView=fov
        end
        state="settle"
    elseif state=="settle" then
        state="capture"
    elseif state=="capture" then
        local png=shot and shot.name.."_"..shot.view.id..".png" or "EMPTY.png"
        state="pending"
        assert(director:captureGameAsync(D.Path(dir,"frames",png),function(ok,_,size)
            assert(ok,png)
            print(string.format("[PROP20] FRAME %s %dx%d",png,size.width,size.height))
            index,state=index+1,"setup"
        end))
    end
    return false
end)
