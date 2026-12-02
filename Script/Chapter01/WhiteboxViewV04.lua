-- Keep the validated terrain/bridge/debug renderer. Substitute only its depth objects.
local Base=require("Script.Chapter01.WhiteboxViewV02")
local Objects=require("Script.Chapter01.WhiteboxObjectsV04")
local View={player=Base.player}

function View.build(layers,data,projection,model,supplement)
    local surfaceData=setmetatable({buildings={}}, {__index=data})
    local terrain=Base.build(layers,surfaceData,projection,model,{})
    terrain.occluders={}
    for _,block in ipairs(data.buildings) do
        local item=Objects.building(layers,projection,block)
        if item then terrain.occluders[#terrain.occluders+1]=item end
    end
    for i,prop in ipairs(supplement) do
        local node,item=Objects.decor(layers,projection,prop,i)
        if item then terrain.occluders[#terrain.occluders+1]=item end
        if prop.kind=="person" then terrain.npcs[#terrain.npcs+1]=node end
    end
    layers:sortDepth()
    return terrain
end

return View
