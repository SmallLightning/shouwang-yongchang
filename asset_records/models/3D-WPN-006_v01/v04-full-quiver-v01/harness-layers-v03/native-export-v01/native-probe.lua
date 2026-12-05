local D=require("Dora")
local V,director=D.Vec3,D.Director
local scene=director.entry.scene
local folder=D.Path(D.Content.assetPath,"SmokeAssets","blockbench-v03-runtime")
local prior=assert(load(D.Content:load(D.Path(folder,"exterior-track.lua")),"exterior-track"))()
local extra=assert(load(D.Content:load(D.Path(folder,"updated-track.lua")),"updated-track"))()

local function model(file)
    local part=assert(D.Model3D(D.Path(folder,file)),file)
    assert(part.materialCount>0,file)
    return part
end
local function node(parent,rx,ry,rz)
    local obj=D.Node3D()
    obj.angleX,obj.angleY,obj.angleZ=rx or 0,ry or 0,rz or 0
    parent:addChild(obj)
    return obj
end
local function interp(track,clip,t)
    local rows=assert(track.tracks[clip])
    local p=math.max(0,math.min(#rows-1,t*240))
    local i=math.min(math.floor(p)+1,#rows-1)
    local f=p+1-i
    local a,b=rows[i],rows[i+1]
    local row={}
    for j=1,#a do row[j]=a[j]+(b[j]-a[j])*f end
    local d=math.sqrt(row[4]^2+row[5]^2+row[6]^2+row[7]^2)
    for j=4,7 do row[j]=row[j]/d end
    return row
end
director.clearColor=D.Color(0xffeee9df)
local camera=D.Camera3D()
director:pushCamera(camera)
D.View.fieldOfView=36
local light=D.DirectionalLight3D()
light.color,light.intensity=D.Color3(0xfffff5),.95
light.angleX,light.angleY=-44,28
scene:addChild(light)
scene:addChild(model("ground.glb"))
local types={"old","parts","armature"}
local all={old=model("actor-lapel.glb"),parts=model("native-parts.glb"),armature=model("native-armature.glb")}
local probes={}
local angles={}
for _,id in ipairs(types) do
    local actor=all[id]
    actor.angleY=180
    scene:addChild(actor)
    probes[id]={}
    for _,label in ipairs({"Chest","HandL","Head"}) do
        local n=D.Node3D()
        assert(actor:hasNode(label) and actor:attachToNode(label,n),id..":"..label)
        probes[id][label]=n
    end
    local slots=0
    for i=1,5 do
        if actor:hasNode("arrow_slot_"..i) then slots=slots+1 end
    end
    local names={}
    for i=0,actor.animationCount-1 do
        table.insert(names,actor:getAnimationName(i))
    end
    print(string.format("[NATIVE] MODEL %s %d %d %s",id,actor.materialCount,slots,table.concat(names,",")))
    if id~="old" then
        local m=assert(actor:getMaterial(1))
        angles[id]={material=m,base=m.baseColor}
    end
end
local old=all.old
local parts={}
for _,id in ipairs({"bow","quiver","shoulder-fit"}) do
    local config=({bow=prior.props.bow,quiver=extra.quiver})[id] or extra.strap
    local root=node(scene)
    local yaw=node(root)
    local pitch=node(yaw)
    local roll=node(pitch)
    local afterY=node(roll,0,config.angle[1],0)
    local afterX=node(afterY,config.angle[2],0,0)
    local afterZ=node(afterX,0,0,config.angle[3])
    local mesh=model(id..".glb")
    mesh.scale=V(config.scale,config.scale,config.scale)
    afterZ:addChild(mesh)
    parts[id]={root=root,yaw=yaw,pitch=pitch,roll=roll,mesh=mesh,cfg=config}
end

local function place(clip,t,mode)
    local carry=(clip=="Idle" or clip=="Walk")
    for _,id in ipairs(types) do
        all[id].visible=mode==id
        if id~="old" then
            local found=angles[id]
            found.material.baseColor=carry and found.base or D.Color(0x00ffffff)
        end
    end
    for _,id in ipairs({"bow","quiver","shoulder-fit"}) do
        local part=parts[id]
        part.mesh.visible=mode=="old" and (id~="bow" or carry)
        if part.mesh.visible then
            local data=interp(part.cfg,clip,t)
            local x,y,z,w=data[4],data[5],data[6],data[7]
            part.root.angleY=old.angleY
            part.root.position=old:convertToWorldSpace(V(data[1],data[2],data[3]))
            part.yaw.angleY=math.deg(math.atan(2*(x*z+w*y),1-2*(x*x+y*y)))
            part.pitch.angleX=math.deg(math.asin(math.max(-1,math.min(1,2*(w*x-y*z)))))
            part.roll.angleZ=math.deg(math.atan(2*(x*y+w*z),1-2*(x*x+z*z)))
        end
    end
end

local front={-.20,1.62,3.91}
local rear={1.20,1.86,-3.68}
local side={-2.65,1.42,1.61}
local stages={
    {clip="Idle",time=.25,shots={
        {"FRONT_OLD",front,"old"},{"FRONT_PARTS",front,"parts"},{"FRONT_ARMATURE",front,"armature"},
        {"REAR_OLD",rear,"old"},{"REAR_PARTS",rear,"parts"},{"REAR_ARMATURE",rear,"armature"}}},
    {clip="Walk",time=.49,shots={
        {"WALK_OLD",side,"old"},{"WALK_PARTS",side,"parts"},{"WALK_ARMATURE",side,"armature"}}},
    {clip="CrossArms",time=.231,shots={
        {"CROSS_OLD",side,"old"},{"CROSS_PARTS",side,"parts"},{"CROSS_ARMATURE",side,"armature"}}},
    {clip="RaiseHand",time=.51,shots={{"RAISE_PARTS",side,"parts"}}},
    {clip="TurnHead",time=.5,shots={{"TURN_PARTS",rear,"parts"}}},
}
local step,k,wait,isPlaying,busy=1,1,nil,false,false
assert(director:beginGameCapture())
print("[NATIVE] VERSION "..D.App.version)
director.entry:schedule(function()
    if busy then return false end
    local row=stages[step]
    if not row then
        director:endGameCapture()
        print("[NATIVE] DONE 14")
        D.App:shutdown()
        return true
    end
    local shot=row.shots[k]
    if not isPlaying then
        for _,id in ipairs(types) do
            assert(math.abs(all[id]:play(row.clip,true)-1)<1e-4,id..row.clip)
        end
        isPlaying="play"
        return false
    end
    if isPlaying=="play" then
        place(row.clip,old.elapsed,shot[3])
        if old.elapsed<row.time then return false end
        for _,id in ipairs(types) do
            assert(math.abs(all[id].elapsed-old.elapsed)<.0001,id)
            all[id]:pause()
        end
        isPlaying="frozen"
    end
    if wait==nil then
        camera:lookAt(V(table.unpack(shot[2])),V(0,1.10,0))
        place(row.clip,old.elapsed,shot[3])
        print(string.format("[NATIVE] POSE %s %s %.9f %s",shot[1],row.clip,old.elapsed,shot[3]))
        wait=2
        return false
    elseif wait>0 then
        wait=wait-1
        return false
    end
    busy=true
    local which=shot[3]
    for _,label in ipairs({"Chest","HandL","Head"}) do
        for i,pos in ipairs({V(0,0,0),V(.05,.02,-.03)}) do
            local point=probes[which][label]:convertToWorldSpace(pos)
            print(string.format("[NATIVE] POINT %s %s %d %.9f %.9f %.9f",
                shot[1],label,i,point.x,point.y,point.z))
        end
    end
    assert(director:captureGameAsync(D.Path(folder,shot[1]..".png"),function(ok,time,size)
        assert(ok,shot[1])
        print(string.format("[NATIVE] FRAME %s %.7f %dx%d",shot[1],time,size.width,size.height))
        k=k+1
        if k>#row.shots then step=step+1;k=1;isPlaying=false end
        wait=nil
        busy=false
    end))
    return false
end)
