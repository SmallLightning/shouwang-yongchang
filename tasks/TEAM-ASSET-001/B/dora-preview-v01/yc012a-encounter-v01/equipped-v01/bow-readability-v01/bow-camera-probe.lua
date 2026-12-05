local D=require("Dora")
local V=D.Vec3
local director=D.Director
local folder="D:/CodexData/tmp/yongchang-b-dora-v01/host/SmokeAssets/yc012a-bow-readability-v01"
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
local env=setmetatable({PROBE_MODEL=function(n,i,j) if i==1 then actors[j]=n end end},{__index=_G})
local scene=D.Node3D()
director.entry:addChild(scene)
local view=assert(load(assert(D.Content:load("matched_view.lua")),"@matched_view.lua","t",env))().new(scene)
local variants=assert(load(D.Content:load("BOW_CONFIG.lua"),"@BOW_CONFIG.lua"))()
local function node(parent)
    local item=D.Node3D()
    parent:addChild(item)
    return item
end
local function fit(part,actor)
    local root=node(view.squads[1])
    root.position,root.angleY,root.scale=actor.position,actor.angleY,actor.scale
    local pivot=node(root)
    pivot.position=V(table.unpack(part.location))
    local yaw=node(pivot)
    local pitch=node(yaw)
    local roll=node(pitch)
    local x,y,z,w=table.unpack(part.rotation)
    yaw.angleY=math.deg(math.atan(2*(x*z+w*y),1-2*(x*x+y*y)))
    pitch.angleX=math.deg(math.asin(math.max(-1,math.min(1,2*(w*x-y*z)))))
    roll.angleZ=math.deg(math.atan(2*(x*y+w*z),1-2*(x*x+z*z)))
    local mesh=assert(D.Model3D("models/bow.glb"))
    assert(mesh.materialCount>0)
    mesh.scale=V(part.scale,part.scale,part.scale)
    roll:addChild(mesh)
    return mesh
end

local gear={}
for _,variant in ipairs(variants) do
    local meshes={}
    for j,actor in ipairs(actors) do meshes[j]=fit(variant,actor) end
    gear[variant.id]=meshes
end
local battle=require("battle").new(2)
local target=require("march")[1][1].points[1]
local cam=require("camera").new()
local jobs={}
for _,zoom in ipairs({18,8}) do
    for _,v in ipairs(variants) do jobs[#jobs+1]={v=v,zoom=zoom,center=target} end
end
for _,v in ipairs({variants[1],variants[2],variants[#variants]}) do
    jobs[#jobs+1]={v=v,zoom=105,center={93,64}}
end

local function prepare(job)
    view:update(battle,0,0)
    local cx,cz=table.unpack(job.center)
    cam:switch("Command",{x=cx,z=cz})
    cam.cx,cam.cz,cam.commandZoom=cx,cz,job.zoom
    cam:update(1,{x=cx,y=0,z=cz})
    local tag="ZOOM"..job.zoom.."_"..job.v.id
    local p=view.squads[1].position
    print(string.format("[YCBOW] SLOT %s %.7f %.7f %.7f %d",tag,p.x,p.y,p.z,battle.units[1].count))
    for id,meshes in pairs(gear) do
        for i,mesh in ipairs(meshes) do
            mesh.visible=id==job.v.id
            if mesh.visible then
                for k,point in ipairs(job.v.points) do
                    local actual=mesh:convertToWorldSpace(V(table.unpack(point)))
                    local expected=actors[i]:convertToWorldSpace(V(table.unpack(job.v.expected[k])))
                    local ex,ey,ez=actual.x-expected.x,actual.y-expected.y,actual.z-expected.z
                    local err=math.sqrt(ex*ex+ey*ey+ez*ez)
                    assert(err<.0004,tag)
                    print(string.format("[YCBOW] POINT %s %d %d %.9f",tag,i,k,err))
                end
            end
        end
    end
    return tag
end

local index,wait,busy,tag=1,nil,false,nil
assert(director:beginGameCapture())
print("[YCBOW] BOOT "..D.App.version)
director.entry:schedule(function()
    if busy then return false end
    local job=jobs[index]
    if not job then
        director:endGameCapture()
        print("[YCBOW] DONE "..#jobs)
        D.App:shutdown()
        return true
    end
    if wait==nil then
        tag=prepare(job)
        wait=2
        return false
    elseif wait>0 then
        wait=wait-1
        return false
    end
    busy=true
    assert(director:captureGameAsync(D.Path(folder,tag..".png"),function(ok,clock,size)
        assert(ok,tag)
        print(string.format("[YCBOW] FRAME %s %.7f %dx%d",tag,clock,size.width,size.height))
        index=index+1
        wait=nil
        busy=false
    end))
    return false
end)
