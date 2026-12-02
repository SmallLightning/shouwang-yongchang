-- The model works in logical grid coordinates and has no Dora dependencies.
local MapModel = {}
MapModel.__index = MapModel

local function positiveInteger(value)
    return math.type(value) == "integer" and value > 0
end

local function includes(ids, target)
    for _, id in ipairs(ids) do
        if id == target then return true end
    end
    return false
end

local function contains(region, x, y)
    return x >= region.left and x < region.right and y >= region.top and y < region.bottom
end

function MapModel.new(data)
    assert(data.schemaVersion == 1 and type(data.mapId) == "string" and type(data.layoutVersion) == "string",
        "Unsupported map definition")
    assert(data.status == "draft" and data.year == 1556, "The chapter preview accepts the 1556 draft only")
    assert(positiveInteger(data.width) and positiveInteger(data.height), "Invalid logical grid")

    local regions, actors = {}, {}
    for _, region in ipairs(data.regions) do
        assert(not regions[region.id] and type(region.id) == "string", "Duplicate or missing region id")
        assert(region.left >= 0 and region.top >= 0 and region.right <= data.width and region.bottom <= data.height
            and region.left < region.right and region.top < region.bottom, "Invalid region bounds: " .. region.id)
        regions[region.id] = region
    end
    for _, actor in ipairs(data.actors) do
        assert(not actors[actor.id] and type(actor.id) == "string", "Duplicate or missing actor id")
        local region = assert(regions[actor.region], "Unknown actor region: " .. actor.id)
        assert(contains(region, actor.x, actor.y), "Actor outside its region: " .. actor.id)
        actors[actor.id] = actor
    end
    local spawn = actors[data.spawnActor]
    assert(spawn and spawn.kind == "player", "Missing player spawn")
    return setmetatable({data=data, regions=regions, actors=actors, spawn=spawn}, MapModel)
end

function MapModel:regionsAt(point)
    local result = {}
    if point then
        for _, region in ipairs(self.data.regions) do
            if contains(region, point.x, point.y) then result[#result+1] = region.id end
        end
    end
    return result
end

-- Point samples are supplied by the future movement system. Exit events precede enter events.
function MapModel:regionEvents(previous, current)
    local before, after = self:regionsAt(previous), self:regionsAt(current)
    local events = {}
    for _, id in ipairs(before) do
        if not includes(after,id) then events[#events+1] = {regionId=id, phase="exit"} end
    end
    for _, id in ipairs(after) do
        if not includes(before,id) then events[#events+1] = {regionId=id, phase="enter"} end
    end
    return events
end

return MapModel
