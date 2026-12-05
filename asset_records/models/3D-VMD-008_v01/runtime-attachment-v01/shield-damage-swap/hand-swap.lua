local D=require("Dora")
local V,director=D.Vec3,D.Director
local scene=director.entry.scene
local folder=D.Path(D.Content.assetPath,"SmokeAssets","vmd008-eng006-hand-swap-v01-r4")
local source=assert(load(D.Content:load(D.Path(folder,"equipment_track.lua")),"track"))()
local cfg=source.config.intact
local function model(name)
    local asset=assert(D.Model3D(D.Path(folder,name..".glb")))
    assert(asset.materialCount>0,name)
    return asset
end

D.App.devMode=false
D.App.winSize=D.Size(1068,720)
director.clearColor=D.Color(0xffeee9de)
local camera=D.Camera3D()
director:pushCamera(camera)
D.View.fieldOfView=35
local function light(x,y,intensity)
    local l=D.DirectionalLight3D()
    l.angleX,l.angleY=x,y
    l.color,l.intensity=D.Color3(0xfffff9),intensity
    scene:addChild(l)
end
light(-44,24,.86)
light(-37,204,.52)

local actor=model("actor")
scene:addChild(actor)
actor.angleY=180
local function child(parent,angles)
    local n=D.Node3D()
    if angles then n.angleX,n.angleY,n.angleZ=angles[1],angles[2],angles[3] end
    parent:addChild(n)
    return n
end
local root=child(scene)
local yaw=child(root)
local pitch=child(yaw)
local roll=child(pitch)
local offsetY=child(roll,{0,cfg.angle[1],0})
local offsetX=child(offsetY,{cfg.angle[2],0,0})
local socket=child(offsetX,{0,0,cfg.angle[3]})
local shields={intact=model("intact"),damaged=model("damaged")}
for _,asset in pairs(shields) do
    asset.scale=V(cfg.scale,cfg.scale,cfg.scale)
    asset.visible=false
end

local function sample(clip,t)
    local frames=source.tracks.intact[clip]
    local n=math.min(#frames-1,math.max(0,t*source.rate))
    local i=math.min(math.floor(n)+1,#frames-1)
    local k=n+1-i
    local row={}
    for j=1,#frames[i] do row[j]=frames[i][j]+(frames[i+1][j]-frames[i][j])*k end
    local length=math.sqrt(row[4]^2+row[5]^2+row[6]^2+row[7]^2)
    for j=4,7 do row[j]=row[j]/length end
    return row
end
local function place(clip,t)
    local p=sample(clip,t)
    local x,y,z,w=p[4],p[5],p[6],p[7]
    root.position=actor:convertToWorldSpace(V(p[1],p[2],p[3]))
    root.angleY=actor.angleY
    pitch.angleX=math.deg(math.asin(math.max(-1,math.min(1,2*(w*x-y*z)))))
    yaw.angleY=math.deg(math.atan(2*(x*z+w*y),1-2*(x*x+y*y)))
    roll.angleZ=math.deg(math.atan(2*(x*y+w*z),1-2*(x*x+z*z)))
    return p
end
local function record(name,mesh,p)
    local min,max=mesh:getWorldBoundsMin(),mesh:getWorldBoundsMax()
    print(string.format("[HANDSWAP] BOX %s %.8f %.8f %.8f %.8f %.8f %.8f",
        name,min.x,min.y,min.z,max.x,max.y,max.z))
    for i,c in ipairs(cfg.points) do
        local j=8+(i-1)*3
        local expected=actor:convertToWorldSpace(V(p[j],p[j+1],p[j+2]))
        local actual=mesh:convertToWorldSpace(V(c[1],c[2],c[3]))
        local err=math.sqrt((actual.x-expected.x)^2+(actual.y-expected.y)^2+(actual.z-expected.z)^2)
        assert(err<.0004,"World attachment control moved")
        print(string.format("[HANDSWAP] CONTROL %s %d %.8f %.8f %.8f %.9f",
            name,i,actual.x,actual.y,actual.z,err))
    end
end
local poses={
    {name="FRONT",clip="Idle",at=.20,eye={-2.6,1.73,4.4}},
    {name="SIDE",clip="Walk",at=.35,eye={-5,1.53,.65}},
    {name="REAR",clip="Walk",at=.48,eye={-2.6,1.72,-4.1}},
    {name="OUTER",clip="Walk",at=.55,eye={4.85,1.58,1.40}},
    {name="HIGH",clip="Walk",at=.62,eye={-2.5,5.2,1.7},turn=true},
}
local states={"intact","damaged","none","restore"}
local index,state,active,waiting,clip=1,1,nil,false,"Idle"
local pending
assert(math.abs(actor:play(clip,true)-1)<.0001)
assert(director:beginGameCapture())
print("[HANDSWAP] BOOT "..D.App.version)
director.entry:schedule(function()
    if index>#poses then
        director:endGameCapture()
        print("[HANDSWAP] DONE 20")
        D.App:shutdown()
        return true
    end
    if waiting then return false end
    if pending then
        if pending.settle>0 then
            pending.settle=pending.settle-1
            return false
        end
        local name=pending.name
        pending=nil
        waiting=true
        assert(director:captureGameAsync(D.Path(folder,name..".png"),function(ok,clock,size)
            assert(ok,name)
            print(string.format("[HANDSWAP] FRAME %s %.7f %dx%d",name,clock,size.width,size.height))
            state=state+1
            if state>#states then
                state=1
                index=index+1
                actor:resume()
            end
            waiting=false
        end))
        return false
    end
    local pose=poses[index]
    if pose.clip~=clip then
        clip=pose.clip
        assert(math.abs(actor:play(clip,true)-1)<.0001)
        return false
    end
    local t=actor.elapsed
    if state==1 and t<pose.at then return false end
    actor:pause()
    if pose.turn and state==1 then
        actor.angleY=153
        actor.position=V(.12,0,-.08)
    end
    local focus=actor.position
    camera:lookAt(V(pose.eye[1]+focus.x,pose.eye[2],pose.eye[3]+focus.z),V(focus.x,1.06,focus.z))
    if active then
        active.visible=false
        active:removeFromParent(false)
    end
    local label=states[state]
    local name=pose.name.."_"..label:upper()
    active=shields[label=="restore" and "intact" or label]
    local p=place(clip,t)
    if active then
        socket:addChild(active)
        active.visible=true
        record(name,active,p)
    end
    print(string.format("[HANDSWAP] POSE %s %s %.8f %.1f %.4f %.4f",name,clip,t,actor.angleY,focus.x,focus.z))
    pending={name=name,settle=2}
    return false
end)
