local timeline = require("Data.Chapter01.map_states")
local MapState = {}
MapState.schemaVersion = 1

function MapState.initial(data)
    return {schemaVersion=MapState.schemaVersion, mapId=data.mapId,
        year=data.year, layoutVersion=data.layoutVersion}
end

function MapState.validate(data, state)
    if type(state) ~= "table" or state.schemaVersion ~= MapState.schemaVersion then
        return false, "unsupported schema"
    end
    if state.mapId ~= data.mapId then return false, "different map" end
    local era = timeline[state.year]
    if not era or not era.layoutVersion then return false, "era layout unavailable" end
    if state.year ~= data.year or state.layoutVersion ~= data.layoutVersion
        or era.layoutVersion ~= state.layoutVersion then return false, "layout version mismatch" end
    return true
end

return MapState
