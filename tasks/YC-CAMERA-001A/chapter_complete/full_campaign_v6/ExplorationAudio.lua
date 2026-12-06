local A={}
local base="sfx/exploration/"
A.stepMusic="music/exploration/MUS_WATER_TOWN_STEP.wav"
A.swingDuration=.38
-- Markers from the three source slash clips, mapped onto the exploration playback window.
A.swingMark={.38*11/23,.38*10/26,.38*11/29}

function A.enabled(c)
 local g=c.g
 return g.story.page=="探索" and not g.story.film
  and not c.tactics.b and not c.h.dir.active and not g.uiState.roadText
end

function A.surface(c,zone)
 local g=c.g
 local m=g.map
 local _,bridge=m:bridgeHeight(m.x,m.y)
 if bridge=="main_bridge" or g.inside=="smith-main" then return "STONE" end
 if bridge or g.inside then return "WOOD" end
 if m:waterAt(m.x,m.y) then return "WATER" end
 if zone=="DOCK" then return "WOOD" end
 if zone=="FARMLAND" or zone=="FUTURE_FORT" or zone=="TRAINING_GROUND" then return "SOIL" end
 return "STONE"
end

local function effect(gain,fallback,names,cooldown)
 local paths={}
 for i,name in ipairs(names) do paths[i]=base..name..".wav" end
 return {gain=gain,fallback=fallback,paths=paths,cooldown=cooldown or .075}
end

A.effects={}
for _,row in ipairs({
 {"STONE","SFX_FOOTSTEP_STONE",.66},
 {"WOOD","SFX_FOOTSTEP_WOOD",.64},
 {"SOIL","SFX_TRAINING_FOOTSTEP",.70},
 {"WATER","SFX_WATER_STEP",.63}
}) do
 local key,fallback,gain=table.unpack(row)
 local tag=key:lower()
 local steps={}
 for i=1,4 do steps[i]="walk/"..tag.."_"..i end
 A.effects["SFX_EXPLORE_STEP_"..key]=effect(gain,fallback,steps,.055)
 A.effects["SFX_EXPLORE_LAND_"..key]=effect(.89,fallback,{"land_"..tag})
end
for i=1,3 do
 A.effects["SFX_EXPLORE_SWING_"..i]=effect(.87,"SFX_SPEAR_SWING",{"swing_"..i})
end
A.effects.SFX_EXPLORE_TAKEOFF=effect(.62,"SFX_CLOTH_MOVE",{"takeoff"})
A.effects.SFX_EXPLORE_DODGE=effect(.76,"SFX_CLOTH_MOVE",{"dodge"})

return A
