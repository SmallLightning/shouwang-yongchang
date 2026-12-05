local D=require("Dora")
local V=D.Vec3
local director=D.Director
local folder="__STAGE__"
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

local function build(file)
    local actors={}
    local env=setmetatable({PROBE_MODEL=function(n,i,j)
        if i<=3 then
            actors[i]=actors[i] or {}
            actors[i][j]=n
        end
    end},{__index=_G})
    local scene=D.Node3D()
    director.entry:addChild(scene)
    local src=assert(D.Content:load(file))
    local tactical=assert(load(src,"@"..file,"t",env))().new(scene)
    return {scene=scene, actors=actors, tactical=tactical}
end
local trials={BASE=build("matched_view.lua"), V10=build("current_view.lua")}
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

for _,trial in pairs(trials) do
    trial.gear={}
    for i,unit in ipairs(trial.actors) do
        trial.gear[i]={}
        for j,actor in ipairs(unit) do
            trial.gear[i][j]=fit(cfg[i].fitted,trial.tactical.squads[i],actor)
        end
    end
end
local battle=require("battle").new(2)
local march=require("march")
local cam=require("camera").new()
local shots={}
for _,zoom in ipairs({8,18,55,105}) do
    local center=zoom==105 and {93,64} or march[2][2].points[1]
    for _,tag in ipairs({"BASE","V10"}) do
        for _,mode in ipairs({"BODY","GEAR"}) do
            shots[#shots+1]={tag=tag.."_"..zoom.."_"..mode,variant=tag,mode=mode,center=center,zoom=zoom}
        end
    end
end

local function setView(shot)
    for key,trial in pairs(trials) do
        trial.tactical:update(battle,0,0)
        trial.scene.visible=key==shot.variant
    end
    local trial=trials[shot.variant]
    local cx,cz=table.unpack(shot.center)
    cam:switch("Command",{x=cx,z=cz})
    cam.cx,cam.cz,cam.commandZoom=cx,cz,shot.zoom
    cam:update(1,{x=cx,y=0,z=cz})
    print(string.format("[YCS10] CAMERA %s %.7f %.7f %.7f",shot.tag,cx,cz,cam.commandZoom))
    for i,unit in ipairs(trial.actors) do
        local p=trial.tactical.squads[i].position
        print(string.format("[YCS10] SLOT %s %d %.7f %.7f %.7f %d",
            shot.tag,i,p.x,p.y,p.z,battle.units[i].count))
        for j,actor in ipairs(unit) do
            local prop=trial.gear[i][j]
            prop.visible=shot.mode=="GEAR" and i==2
            local localLo,localHi=actor:getLocalBoundsMin(),actor:getLocalBoundsMax()
            local height=(localHi.y-localLo.y)*actor.scale.y
            assert(math.abs(height-.7)<.0001,shot.tag)
            print(string.format("[YCS10] HEIGHT %s %d %d %.9f",shot.tag,i,j,height))
            if prop.visible then
                local proof=cfg[i].fitted
                for k,q in ipairs(proof.points) do
                    local actual=prop:convertToWorldSpace(V(table.unpack(q)))
                    local expected=actor:convertToWorldSpace(V(table.unpack(proof.expected[k])))
                    local x,y,z=actual.x-expected.x,actual.y-expected.y,actual.z-expected.z
                    local err=math.sqrt(x*x+y*y+z*z)
                    assert(err<.0004,shot.tag)
                    print(string.format("[YCS10] MOUNT %s %d %d %d %.9f",shot.tag,i,j,k,err))
                end
            end
        end
    end
end

local index,wait,busy=1,nil,false
assert(director:beginGameCapture())
print("[YCS10] BOOT "..D.App.version)
director.entry:schedule(function()
    if busy then return false end
    local job=shots[index]
    if not job then
        director:endGameCapture()
        print("[YCS10] DONE "..#shots)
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
        print(string.format("[YCS10] FRAME %s %.7f %dx%d",job.tag,clock,size.width,size.height))
        index=index+1
        wait=nil
        busy=false
    end))
    return false
end)
