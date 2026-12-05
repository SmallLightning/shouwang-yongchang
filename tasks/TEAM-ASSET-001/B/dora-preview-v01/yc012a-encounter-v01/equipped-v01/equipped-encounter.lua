local D=require("Dora")
local V=D.Vec3
local director=D.Director
local folder="D:/CodexData/tmp/yongchang-b-dora-v01/host/SmokeAssets/yc012a-encounter-equipped-v01"
local search=D.Content.searchPaths
table.insert(search,1,folder)
D.Content.searchPaths=search

local terrain=D.Node3D()
director.entry:addChild(terrain)
local names={"land","river","bank","streets","main_bridge","second_bridge","yard-drill-square","yard-sparse"}
for _,name in ipairs(names) do
    local item=assert(D.Model3D("models/"..name..".glb"),name)
    terrain:addChild(item)
end

local actors={}
local env=setmetatable({PROBE_MODEL=function(n,i,j)
    if i<=3 then
        actors[i]=actors[i] or {}
        actors[i][j]=n
    end
end},{__index=_G})
local scene=D.Node3D()
director.entry:addChild(scene)
local s=assert(D.Content:load("matched_view.lua"))
local tactical=assert(load(s,"@matched_view.lua","t",env))().new(scene)
local cfg=assert(load(D.Content:load("GEAR_CONFIG.lua"),"@GEAR_CONFIG.lua"))()
local function node(parent)
    local item=D.Node3D()
    parent:addChild(item)
    return item
end

local function fit(part,parent,actor)
    local root=node(parent)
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
    local mesh=assert(D.Model3D("models/"..part.name..".glb"))
    assert(mesh.materialCount>0)
    mesh.scale=V(part.scale,part.scale,part.scale)
    roll:addChild(mesh)
    return mesh
end

local gear={}
for i,unit in ipairs(actors) do
    gear[i]={}
    for j,actor in ipairs(unit) do
        gear[i][j]={fitted=fit(cfg[i].fitted,tactical.squads[i],actor)}
        if i==1 then gear[i][j].initial=fit(cfg[i].initial,tactical.squads[i],actor) end
    end
end
local battle=require("battle").new(2)
local march=require("march")
local cam=require("camera").new()
local shots={}
for _,zoom in ipairs({18,8}) do
    for i,name in ipairs({"BOW","SPEAR","SHIELD"}) do
        local pad=march[i][i].points[1]
        shots[#shots+1]={tag=name.."_"..zoom.."_BODY",mode="body",center=pad,zoom=zoom}
        if i==1 then shots[#shots+1]={tag=name.."_"..zoom.."_INITIAL",mode="initial",center=pad,zoom=zoom} end
        shots[#shots+1]={tag=name.."_"..zoom.."_FITTED",mode="fitted",center=pad,zoom=zoom}
    end
end
shots[#shots+1]={tag="OVERVIEW_BODY",mode="body",center={93,64},zoom=105}
shots[#shots+1]={tag="OVERVIEW_FITTED",mode="fitted",center={93,64},zoom=105}

local function setView(shot)
    tactical:update(battle,0,0)
    local cx,cz=table.unpack(shot.center)
    cam:switch("Command",{x=cx,z=cz})
    cam.cx,cam.cz,cam.commandZoom=cx,cz,shot.zoom
    cam:update(1,{x=cx,y=0,z=cz})
    for i,unit in ipairs(actors) do
        local p=tactical.squads[i].position
        print(string.format("[YCGEAR] SLOT %s %d %.7f %.7f %.7f %d",
            shot.tag,i,p.x,p.y,p.z,battle.units[i].count))
        for j,actor in ipairs(unit) do
            local parts=gear[i][j]
            parts.fitted.visible=shot.mode=="fitted" or (shot.mode=="initial" and i~=1)
            if parts.initial then parts.initial.visible=shot.mode=="initial" end
            local mode=parts.initial and parts.initial.visible and "initial" or "fitted"
            local prop=parts[mode]
            local proof=cfg[i][mode]
            if prop.visible then
                for k,q in ipairs(proof.points) do
                    local actual=prop:convertToWorldSpace(V(table.unpack(q)))
                    local expected=actor:convertToWorldSpace(V(table.unpack(proof.expected[k])))
                    local ex,ey,ez=actual.x-expected.x,actual.y-expected.y,actual.z-expected.z
                    local error=math.sqrt(ex*ex+ey*ey+ez*ez)
                    assert(error<.0004,shot.tag)
                    print(string.format("[YCGEAR] MOUNT %s %d %d %d %.9f",shot.tag,i,j,k,error))
                end
            end
        end
    end
end

local index,wait,busy=1,nil,false
assert(director:beginGameCapture())
print("[YCGEAR] BOOT "..D.App.version)
director.entry:schedule(function()
    if busy then return false end
    local job=shots[index]
    if not job then
        director:endGameCapture()
        print("[YCGEAR] DONE "..#shots)
        D.App:shutdown()
        return true
    end
    if wait==nil then
        setView(job)
        wait=2
        return false
    elseif wait>0 then
        wait=wait-1
        return false
    end
    busy=true
    assert(director:captureGameAsync(D.Path(folder,job.tag..".png"),function(ok,clock,size)
        assert(ok,job.tag)
        print(string.format("[YCGEAR] FRAME %s %.7f %dx%d",job.tag,clock,size.width,size.height))
        index=index+1
        wait=nil
        busy=false
    end))
    return false
end)
