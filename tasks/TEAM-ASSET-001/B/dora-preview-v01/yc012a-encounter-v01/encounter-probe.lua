local D=require("Dora")
local V=D.Vec3
local dir=D.Director
local folder="D:/CodexData/tmp/yongchang-b-dora-v01/host/SmokeAssets/yc012a-encounter-v02"
local search=D.Content.searchPaths
table.insert(search,1,folder)
D.Content.searchPaths=search

local terrain=D.Node3D()
dir.entry:addChild(terrain)
local colors={"land","river","bank","streets","main_bridge","second_bridge","yard-drill-square","yard-sparse"}
for _,name in ipairs(colors) do
    local node=assert(D.Model3D("models/"..name..".glb"),name)
    terrain:addChild(node)
end

local stage=D.Node3D()
dir.entry:addChild(stage)
local localActors={}
local sides={}
for _,name in ipairs({"baseline","raw","matched"}) do
    local actors={}
    localActors[name]=actors
    local env=setmetatable({PROBE_MODEL=function(node,i,j)
        actors[i]=actors[i] or {}
        actors[i][j]=node
        local lo,hi=node:getLocalBoundsMin(),node:getLocalBoundsMax()
        print(string.format("[YCTEST] MODEL %s %d %d %.7f %.7f %.7f %.7f %.7f %.7f %.7f %.7f %.7f %.7f %.7f",
             name,i,j,lo.x,lo.y,lo.z,hi.x,hi.y,hi.z,node.scale.x,node.angleY,node.position.x,node.position.y,node.position.z))
    end},{__index=_G})
    local source=assert(D.Content:load(name.."_view.lua"))
    local mod=assert(load(source,"@"..name.."_view.lua","t",env))()
    sides[name]=mod.new(stage)
end
local b=require("battle").new(2)
local march=require("march")
local cam=require("camera").new()
local function center(x,z,span)
    cam:switch("Command",{x=x,z=z})
    cam.cx,cam.cz,cam.commandZoom=x,z,span
    cam:update(1,{x=x,y=0,z=z})
end
local data={}
for i=1,4 do
    local a=march[i][i].points[1]
    data[i]={x=a[1],z=a[2],span=18}
end
local shots={{tag="BOW",center=data[1]},{tag="SPEAR",center=data[2]},
    {tag="SHIELD",center=data[3]},{tag="OVERVIEW",center={x=93,z=64,span=105}},
    {tag="MARCH",march=true}}
local jobs={}
for _,shot in ipairs(shots) do
    for _,name in ipairs({"baseline","raw","matched"}) do
        jobs[#jobs+1]={shot=shot,name=name}
    end
end
local marching=false
local function update(job)
    local shot=job.shot
    if shot.march and not marching then
        assert(b:order(1,2),"order rejected")
        assert(b:start(),"start rejected")
        b:tick(1.6)
        marching=true
    end
    for _,name in ipairs({"baseline","raw","matched"}) do
        local view=sides[name]
        view:update(b,0,0)
        view.root.visible=name==job.name
        local info={}
        for i,p in ipairs(view.squads) do
            info[#info+1]=string.format("%d:%.7f,%.7f,%.7f,%d",i,p.position.x,p.position.y,p.position.z,b.units[i].count)
        end
        print("[YCTEST] SLOTS "..shot.tag.." "..name.." "..table.concat(info," "))
    end
    print(string.format("[YCTEST] STATE %s %s %s %d %.6f %.6f",shot.tag,job.name,b.phase,b.orders,b.clock,b.units[1].eta))
    local focus=shot.center
    if shot.march then
        local p=sides[job.name].squads[1].position
        focus={x=p.x,z=p.z,span=18}
    end
    center(focus.x,focus.z,focus.span)
end

local index,settle,busy=1,nil,false
assert(dir:beginGameCapture())
print("[YCTEST] BOOT "..D.App.version)
dir.entry:schedule(function()
    if busy then return false end
    local job=jobs[index]
    if not job then
        dir:endGameCapture()
        print("[YCTEST] DONE "..#jobs)
        D.App:shutdown()
        return true
    end
    if settle==nil then
        update(job)
        settle=2
        return false
    elseif settle>0 then
        settle=settle-1
        return false
    end
    busy=true
    local tag=job.shot.tag.."_"..job.name:upper()
    assert(dir:captureGameAsync(D.Path(folder,tag..".png"),function(ok,clock,size)
        assert(ok,tag)
        print(string.format("[YCTEST] FRAME %s %.7f %dx%d",tag,clock,size.width,size.height))
        index=index+1
        settle=nil
        busy=false
    end))
    return false
end)
