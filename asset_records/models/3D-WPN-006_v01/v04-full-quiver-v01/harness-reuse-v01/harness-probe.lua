local D=require("Dora")
local V,director=D.Vec3,D.Director
local scene=director.entry.scene
local folder=D.Path(D.Content.assetPath,"SmokeAssets","quiver-harness-reuse-v01")
local track=assert(load(D.Content:load(D.Path(folder,"exterior-track.lua")),"exterior-track"))()

local extra=assert(load(D.Content:load(D.Path(folder,"harness-track.lua")),"harness-track"))()

local function model(file)
    local node=assert(D.Model3D(D.Path(folder,file)),file)
    assert(node.materialCount>0,file)
    return node
end
local function node(root,x,y,z)
    local part=D.Node3D()
    part.angleX,part.angleY,part.angleZ=x or 0,y or 0,z or 0
    root:addChild(part)
    return part
end
director.clearColor=D.Color(0xffeee9df)
local camera=D.Camera3D()
director:pushCamera(camera)
D.View.fieldOfView=36
local light=D.DirectionalLight3D()
light.color,light.intensity=D.Color3(0xfffff5),.95
light.angleX,light.angleY=-44,28
scene:addChild(light)
local ground=model("ground.glb")
scene:addChild(ground)
local actor=model("actor.glb")
actor.angleY=180
scene:addChild(actor)
local parts={}
for _,id in ipairs({"bow","quiver","raw-harness","refined-harness"}) do
    local config=track.props[id] or extra
    local pivot=node(scene)
    local yaw=node(pivot)
    local pitch=node(yaw)
    local roll=node(pitch)
    local localY=node(roll,0,config.angle[1],0)
    local localX=node(localY,config.angle[2],0,0)
    local localZ=node(localX,0,0,config.angle[3])
    local mesh=model(id..".glb")
    mesh.scale=V(config.scale,config.scale,config.scale)
    mesh.visible=false
    localZ:addChild(mesh)
    parts[id]={pivot=pivot,yaw=yaw,pitch=pitch,roll=roll,mesh=mesh,cfg=config}
end

local function valueAt(series,t)
    local k=math.max(0,math.min(#series-1,t*track.rate))
    local index=math.min(math.floor(k)+1,#series-1)
    local f=k+1-index
    local a,b=series[index],series[index+1]
    local placed={}
    for j=1,#a do placed[j]=a[j]+(b[j]-a[j])*f end
    local norm=math.sqrt(placed[4]^2+placed[5]^2+placed[6]^2+placed[7]^2)
    for j=4,7 do placed[j]=placed[j]/norm end
    return placed
end

local function place(clip,t,kit,shot)
    for _,id in ipairs({"bow","quiver","raw-harness","refined-harness"}) do
        local p=parts[id]
        p.mesh.visible=kit[id] or false
        if p.mesh.visible then
            local data=valueAt(p.cfg.tracks[clip],t)
            local x,y,z,w=data[4],data[5],data[6],data[7]
            p.pivot.angleY=actor.angleY
            p.pivot.position=actor:convertToWorldSpace(V(data[1],data[2],data[3]))
            p.yaw.angleY=math.deg(math.atan(2*(x*z+w*y),1-2*(x*x+y*y)))
            p.pitch.angleX=math.deg(math.asin(math.max(-1,math.min(1,2*(w*x-y*z)))))
            p.roll.angleZ=math.deg(math.atan(2*(x*y+w*z),1-2*(x*x+z*z)))
            if shot then
                for j,point in ipairs(p.cfg.points) do
                    local idx=8+3*(j-1)
                    local expected=actor:convertToWorldSpace(V(data[idx],data[idx+1],data[idx+2]))
                    local actual=p.mesh:convertToWorldSpace(V(table.unpack(point)))
                    local dx,dy,dz=actual.x-expected.x,actual.y-expected.y,actual.z-expected.z
                    local err=math.sqrt(dx*dx+dy*dy+dz*dz)
                    assert(err<.0004,shot)
                    print(string.format("[QHARNESS] POINT %s %s %d %.9f",shot,id,j,err))
                end
            end
        end
    end
end

local rear={1.20,1.86,-3.68}
local side={-3.53,1.78,-1.64}
local high={.85,3.45,-2.72}
local front={-.20,1.62,3.91}
local base={bow=true,quiver=true}
local raw={bow=true,quiver=true,["raw-harness"]=true}
local trial={bow=true,quiver=true,["refined-harness"]=true}
local worn={quiver=true,["refined-harness"]=true}
local stages={
    {clip="Idle",t=.25,shots={
        {"FRONT_BASE",front,base,180},{"FRONT_RAW",front,raw,180},{"FRONT_TRIAL",front,trial,180},
        {"SIDE_TRIAL",side,trial,180},{"REAR_BASE",rear,base,180},{"REAR_TRIAL",rear,trial,180},
        {"HIGH_TRIAL",high,trial,180}}},
    {clip="Walk",t=.49,shots={{"WALK_FRONT",front,trial,180}}},
    {clip="RaiseHand",t=.5,shots={{"RAISE_FRONT",front,worn,180}}},
    {clip="CrossArms",t=.5,shots={{"CROSS_FRONT",front,worn,180},{"CROSS_SIDE",side,worn,180}}},
    {clip="TurnHead",t=.5,shots={{"TURN_REAR",rear,worn,180}}},
}
local step,index,wait,active,busy=1,1,nil,false,false
assert(director:beginGameCapture())
print("[QHARNESS] VERSION "..D.App.version)
director.entry:schedule(function()
    if busy then return false end
    local test=stages[step]
    if not test then
        director:endGameCapture()
        print("[QHARNESS] DONE 12")
        D.App:shutdown()
        return true
    end
    local s=test.shots[index]
    if not active then
        actor.angleY=180
        assert(math.abs(actor:play(test.clip,true)-1)<1e-4)
        active="playing"
        return false
    end
    if active=="playing" then
        place(test.clip,actor.elapsed,s[3])
        if actor.elapsed<test.t then return false end
        actor:pause()
        active="frozen"
    end
    if wait==nil then
        actor.angleY=s[4]
        camera:lookAt(V(table.unpack(s[2])),V(0,1.10,0))
        print(string.format("[QHARNESS] POSE %s %s %.8f %d",s[1],test.clip,actor.elapsed,s[4]))
        place(test.clip,actor.elapsed,s[3],s[1])
        wait=2
        return false
    elseif wait>0 then
        wait=wait-1
        return false
    end
    busy=true
    assert(director:captureGameAsync(D.Path(folder,s[1]..".png"),function(ok,tick,size)
        assert(ok,s[1])
        print(string.format("[QHARNESS] FRAME %s %.7f %dx%d",s[1],tick,size.width,size.height))
        index=index+1
        if index>#test.shots then step=step+1;index=1;active=false end
        wait=nil
        busy=false
    end))
    return false
end)
