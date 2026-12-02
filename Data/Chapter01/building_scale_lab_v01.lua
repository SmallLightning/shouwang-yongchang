-- YC-005A isolated dimension study. Units are adult body height (H).
local previous = require("Data.Chapter01.map003_1556_whitebox_v01")
return {
    unitsPerHeight = 18.3 / previous.projection.elevation,
    oldProjection = previous.projection,
    bounds = {-9, -6.8, 9.5, 6.3},
    spawn = {.92, 2.15},
    actor = {radius=.27, height=1, speed=2.45, stepHeight=.10},
    presets = {
        {id="low",  ridge=1.80, eave=1.43, doorHeight=1.20},
        {id="mid",  ridge=2.20, eave=1.63, doorHeight=1.30},
        {id="high", ridge=2.50, eave=1.83, doorHeight=1.40},
    },
    houses = {
        {id="sample", x=0, y=0, width=2.65, depth=1.95, facing="south", ridgeAxis="across",
            doorWidth=.84, plinth=.12},
        {id="rotating", x=4.0, y=-.4, width=2.65, depth=1.95, facing="east", ridgeAxis="across",
            doorWidth=.84, plinth=.12},
        {id="hall", x=-4.55, y=-2.85, width=3.90, depth=2.75, facing="south", ridgeAxis="across",
            doorWidth=1.24, doorHeight=1.58, plinth=.20, eave=2.32, ridge=3.65, courtyard=true},
    },
    facings={"north","east","south","west"},
}
