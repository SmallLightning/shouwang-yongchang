local D=require("Dora")
local V,director=D.Vec3,D.Director
local scene=director.entry.scene
local folder=D.Path(D.Content.assetPath,"SmokeAssets","b-v04-equipped-walk-v01")
local proof=assert(load(D.Content:load(D.Path(folder,"travel-profile.lua")),"travel"))()
local roles={"3D-SOL-001","3D-SOL-002","3D-SOL-003"}
local mounts={{"bow","quiver","scabbard"},{"spear"},{"shield"}}
local scale=16/33.585
D.App.devMode=false
D.App.winSize=D.Size(1152,720)
director.clearColor=D.Color(0xffeee7da)
local camera=D.Camera3D()
director:pushCamera(camera)
local light=D.DirectionalLight3D()
light.color,light.intensity=D.Color3(0xfffff2),.90
light.angleX,light.angleY=-42,28
scene:addChild(light)
scene:addChild(assert(D.Model3D(D.Path(folder,"ground.glb"))))

local function node(parent,x,y,z)
    local n=D.Node3D()
    n.angleX,n.angleY,n.angleZ=x or 0,y or 0,z or 0
    parent:addChild(n)
    return n
end
local function makeProp(path,track,name)
    local cfg=track.config[name]
    local root=node(scene)
    local yaw=node(root)
    local pitch=node(yaw)
    local roll=node(pitch)
    local a=node(roll,0,cfg.angle[1],0)
    local b=node(a,cfg.angle[2],0,0)
    local c=node(b,0,0,cfg.angle[3])
    local mesh=assert(D.Model3D(D.Path(path,name..".glb")))
    mesh.visible=false
    local size=cfg.scale*scale
    mesh.scale=V(size,size,size)
    c:addChild(mesh)
    assert(mesh.materialCount>0,name)
    return {root=root,yaw=yaw,pitch=pitch,roll=roll,mesh=mesh,
        frames=track.tracks[name].Walk,rate=track.rate,points=cfg.points}
end

local actors={}
for i,role in ipairs(roles) do
    local path=D.Path(folder,role)
    local actor=assert(D.Model3D(D.Path(path,"actor.glb")))
    scene:addChild(actor)
    actor.position=V((i-2)*.79,0,0)
    actor.scale=V(scale,scale,scale)
    actor.angleY=180
    local list={}
    local cfg=assert(load(D.Content:load(D.Path(path,"equipment_track.lua")),"mounts"))()
    for _,name in ipairs(mounts[i]) do list[name]=makeProp(path,cfg,name) end
    if i==1 then
        local previous=assert(load(D.Content:load(D.Path(path,"old_equipment_track.lua")),"old mount"))()
        list.old_scabbard=makeProp(path,previous,"scabbard")
    end
    assert(math.abs(actor:play("Walk",true)-1)<1e-4)
    actors[i]={actor=actor,role=role,mounts=list,lane=actor.position.x}
end

local function travel(step,t)
    local s=math.floor(t)
    local i=(t-s)*proof.rate
    local lo=math.min(math.floor(i)+1,proof.rate)
    local w=i+1-lo
    return s*step.distance+step.walk[lo]+(step.walk[lo+1]-step.walk[lo])*w
end

local function point_pose(equip,t)
    local p=(t%1)*equip.rate
    local i=math.min(math.floor(p)+1,#equip.frames-1)
    local alpha=p+1-i
    local a,b=equip.frames[i],equip.frames[i+1]
    local row={}
    for j=1,#a do row[j]=a[j]+(b[j]-a[j])*alpha end
    local q=math.sqrt(row[4]^2+row[5]^2+row[6]^2+row[7]^2)
    for j=4,7 do row[j]=row[j]/q end
    return row
end

local function drive(sample)
    for _,entry in ipairs(actors) do
        local model=entry.actor
        local t=model.elapsed
        model.position=V(entry.lane,0,travel(proof.roles[entry.role],t))
        for name,equip in pairs(entry.mounts) do
            local row=point_pose(equip,t)
            local x,y,z,w=row[4],row[5],row[6],row[7]
            equip.root.position=model:convertToWorldSpace(V(row[1],row[2],row[3]))
            equip.root.angleY=model.angleY
            equip.pitch.angleX=math.deg(math.asin(math.max(-1,math.min(1,2*(w*x-y*z)))))
            equip.yaw.angleY=math.deg(math.atan(2*(x*z+w*y),1-2*(x*x+y*y)))
            equip.roll.angleZ=math.deg(math.atan(2*(x*y+w*z),1-2*(x*x+z*z)))
            if sample and equip.mesh.visible then
                for j,p in ipairs(equip.points) do
                    local i=8+(j-1)*3
                    local expected=model:convertToWorldSpace(V(row[i],row[i+1],row[i+2]))
                    local actual=equip.mesh:convertToWorldSpace(V(p[1],p[2],p[3]))
                    local err=math.sqrt((actual.x-expected.x)^2+(actual.y-expected.y)^2+(actual.z-expected.z)^2)
                    assert(err<.0004,name)
                    print(string.format("[EQUIPWALK] POS %s %s %s %d %.8f %.8f %.8f %.9f",
                        sample,entry.role,name,j,actual.x,actual.y,actual.z,err))
                end
            end
        end
        if sample and model.visible then
            print(string.format("[EQUIPWALK] POSE %s %s %.8f %.8f %.8f",sample,entry.role,t,model.position.x,model.position.z))
        end
    end
end

local jobs={
    {name="FRONT",at=.24,eye={.56,1.39,4.1},target={0,.54,.2}},
    {name="SIDE",at=.53,eye={-2.45,1.10,3.42},target={0,.54,.35}},
    {name="HIGH",at=.76,eye={1.84,4.2,2.42},target={0,.54,.5}},
    {name="WAIST_OLD",at=.975,waist=true,kind="old"},
    {name="WAIST_ADJUSTED",at=.975,waist=true,kind="new"},
    {name="WAIST_OFF",at=.975,waist=true,kind="off"},
    {name="WAIST_BACK",at=.975,waist=true,kind="new"},
}
local index,settle,waiting,frozen=1,nil,false,false
assert(director:beginGameCapture())
print("[EQUIPWALK] BOOT "..D.App.version)
director.entry:schedule(function()
    if waiting then return false end
    local shot=jobs[index]
    if not shot then
        director:endGameCapture()
        print("[EQUIPWALK] DONE 7")
        D.App:shutdown()
        return true
    end
    if not frozen then
        drive()
        if actors[1].actor.elapsed<shot.at then return false end
        for _,entry in ipairs(actors) do entry.actor:pause() end
        frozen=true
    end
    if settle==nil then
        for i,entry in ipairs(actors) do
            entry.actor.visible=not shot.waist or i==1
            for name,item in pairs(entry.mounts) do
                local equipped=entry.actor.visible and name~="old_scabbard"
                if shot.waist and name=="scabbard" then equipped=shot.kind=="new" end
                if shot.waist and name=="old_scabbard" then equipped=shot.kind=="old" end
                item.mesh.visible=equipped
            end
        end
        if shot.waist then
            local p=actors[1].actor.position
            camera:lookAt(V(p.x-2.15,.89,p.z-.84),V(p.x,.56,p.z))
            D.View.fieldOfView=26
        else
            camera:lookAt(V(table.unpack(shot.eye)),V(table.unpack(shot.target)))
            D.View.fieldOfView=40
        end
        drive(shot.name)
        settle=2
        return false
    elseif settle>0 then
        settle=settle-1
        return false
    end
    waiting=true
    assert(director:captureGameAsync(D.Path(folder,shot.name..".png"),function(ok,clock,size)
        assert(ok,shot.name)
        print(string.format("[EQUIPWALK] FRAME %s %.6f %dx%d",shot.name,clock,size.width,size.height))
        if not shot.waist then
            for _,entry in ipairs(actors) do entry.actor:resume() end
            frozen=false
        end
        index=index+1
        waiting=false
        settle=nil
    end))
    return false
end)
