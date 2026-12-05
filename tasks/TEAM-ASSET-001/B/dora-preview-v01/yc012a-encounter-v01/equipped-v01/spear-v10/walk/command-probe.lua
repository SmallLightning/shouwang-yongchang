local D=require("Dora")
local V=D.Vec3
local director=D.Director
local folder="__STAGE__"
local search=D.Content.searchPaths
table.insert(search,1,folder)
D.Content.searchPaths=search

local terrain=D.Node3D()
director.entry:addChild(terrain)
for _,name in ipairs({"land","river","bank","streets","main_bridge","second_bridge","yard-drill-square","yard-sparse"}) do
    local item=assert(D.Model3D("models/"..name..".glb"),name)
    terrain:addChild(item)
end
local actors={}
local env=setmetatable({PROBE_MODEL=function(n,i,j) if i==2 then actors[j]=n end end},{__index=_G})
local scene=D.Node3D()
director.entry:addChild(scene)
local view=assert(load(assert(D.Content:load("current_view.lua")),"@current_view.lua","t",env))().new(scene)
local battle=require("battle").new(2)
local target=require("march")[2][2].points[1]
local cam=require("camera").new()
local cx,cz=table.unpack(target)
cam:switch("Command",{x=cx,z=cz})
cam.cx,cam.cz,cam.commandZoom=cx,cz,8
cam:update(1,{x=cx,y=0,z=cz})
view:update(battle,0,0)
local variants={"C0"}
assert(battle:order(2,3) and battle:start())
local progress=0
local function node(parent,x,y,z)
    local item=D.Node3D()
    item.angleX,item.angleY,item.angleZ=x or 0,y or 0,z or 0
    parent:addChild(item)
    return item
end

local equipment={}
for _,id in ipairs(variants) do
    local track=assert(load(D.Content:load(id.."_TRACK.lua"),"@"..id.."_TRACK.lua"))()
    local list={}
    local cfg=track.config.spear
    for j,actor in ipairs(actors) do
        local root=node(scene,0,actor.angleY,0)
        local yaw=node(root)
        local pitch=node(yaw)
        local roll=node(pitch)
        local a=node(roll,0,cfg.angle[1],0)
        local b=node(a,cfg.angle[2],0,0)
        local c=node(b,0,0,cfg.angle[3])
        local mesh=assert(D.Model3D("models/spear.glb"))
        assert(mesh.materialCount>0)
        local scale=cfg.scale*actor.scale.x
        mesh.scale=V(scale,scale,scale)
        mesh.visible=false
        c:addChild(mesh)
        list[j]={root=root,yaw=yaw,pitch=pitch,roll=roll,mesh=mesh,frames=track.tracks.spear.Walk,
            rate=track.rate,points=cfg.points}
    end
    equipment[id]=list
end

local function sample(part,time)
    local p=(time%1)*part.rate
    local i=math.min(math.floor(p)+1,#part.frames-1)
    local a,b=part.frames[i],part.frames[i+1]
    local alpha=p+1-i
    local row={}
    for k=1,#a do row[k]=a[k]+(b[k]-a[k])*alpha end
    local size=math.sqrt(row[4]^2+row[5]^2+row[6]^2+row[7]^2)
    for k=4,7 do row[k]=row[k]/size end
    return row
end
local function drive(id,tag)
    for _,key in ipairs(variants) do
        local list=equipment[key]
        for j,actor in ipairs(actors) do
            local part=list[j]
            part.mesh.visible=key==id
            if part.mesh.visible then
                local t=actor.elapsed
                local row=sample(part,t)
                local x,y,z,w=row[4],row[5],row[6],row[7]
                part.root.position=actor:convertToWorldSpace(V(row[1],row[2],row[3]))
                part.yaw.angleY=math.deg(math.atan(2*(x*z+w*y),1-2*(x*x+y*y)))
                part.pitch.angleX=math.deg(math.asin(math.max(-1,math.min(1,2*(w*x-y*z)))))
                part.roll.angleZ=math.deg(math.atan(2*(x*y+w*z),1-2*(x*x+z*z)))
                if tag then
                    local pos=actor.position
                    print(string.format("[YCSW] POSE %s %d %.8f %.7f %.7f",tag,j,t,pos.x,pos.z))
                    for k,q in ipairs(part.points) do
                        local i=8+(k-1)*3
                        local actual=part.mesh:convertToWorldSpace(V(table.unpack(q)))
                        local expected=actor:convertToWorldSpace(V(row[i],row[i+1],row[i+2]))
                        local x,y,z=actual.x-expected.x,actual.y-expected.y,actual.z-expected.z
                        local err=math.sqrt(x*x+y*y+z*z)
                        assert(err<.0004,tag)
                        print(string.format("[YCSW] POINT %s %d %d %.9f",tag,j,k,err))
                    end
                end
            end
        end
    end
end

local jobs={}
for i,phase in ipairs({.15,.33,.56,.82}) do
    jobs[#jobs+1]={phase=phase,id="BODY",tag="P"..i.."_BODY"}
    jobs[#jobs+1]={phase=phase,id="C0",tag="P"..i.."_GEAR"}
end
local function advance()
    local current=actors[1].elapsed
    if current>progress then
        battle:tick(current-progress)
        progress=current
    end
    view:update(battle,0,0)
    local world=view.squads[2].position
    cam.cx,cam.cz=world.x,world.z
    cam:update(1,{x=world.x,y=0,z=world.z})
end
local index,wait,busy,frozen=1,nil,false,false
assert(director:beginGameCapture())
print("[YCSW] BOOT "..D.App.version)
for _,actor in ipairs(actors) do assert(math.abs(actor:play("Walk",true)-1)<1e-4) end
director.entry:schedule(function()
    if busy then return false end
    local job=jobs[index]
    if not job then
        director:endGameCapture()
        print("[YCSW] DONE "..#jobs)
        D.App:shutdown()
        return true
    end
    if not frozen then
        advance()
        drive(job.id)
        if actors[1].elapsed<job.phase then return false end
        for _,actor in ipairs(actors) do actor:pause() end
        frozen=true
    end
    if wait==nil then
        drive(job.id,job.tag)
        local p=view.squads[2].position
        print(string.format("[YCSW] ROOT %s %.8f %.8f %.8f %.8f",job.tag,actors[1].elapsed,p.x,p.z,battle.units[2].eta))
        wait=2
        return false
    elseif wait>0 then
        wait=wait-1
        return false
    end
    busy=true
    assert(director:captureGameAsync(D.Path(folder,job.tag..".png"),function(ok,clock,size)
        assert(ok,job.tag)
        print(string.format("[YCSW] FRAME %s %.7f %dx%d",job.tag,clock,size.width,size.height))
        if job.id=="C0" then
            for _,actor in ipairs(actors) do actor:resume() end
            frozen=false
        end
        index=index+1
        wait=nil
        busy=false
    end))
    return false
end)
