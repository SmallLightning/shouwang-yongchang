-- Proposed 1H comparison profiles. Depth, height and entrance are authored independently.
local scale=require("Data.Chapter01.building_scale_lab_v01")
local function profile(w,d,p,e,r,doorW,doorH,windowW,windowH,sill,out,thickness,wall,post,beam,step,count)
    return {
        width=w,depth=d,plinth=p,eave=e,ridge=r,doorWidth=doorW,doorHeight=doorH,
        windowWidth=windowW,windowHeight=windowH,windowSill=sill,overhang=out,
        roofThickness=thickness,wallThickness=wall,postWidth=post,beamSize=beam,
        tread=step,stepCount=count,frameWidth=.065,entryStand=.80,turnDiameter=1.00,
    }
end
local types={
    terrace={
        profile(1.68,1.78,.10,1.70,2.31,.82,1.28,.29,.31,.75,.15,.11,.10,.08,.10,.18,3),
        profile(1.84,2.05,.13,1.90,2.64,.94,1.40,.32,.34,.80,.18,.13,.11,.09,.12,.19,3),
        profile(2.03,2.29,.16,2.11,2.94,1.04,1.53,.35,.38,.85,.19,.14,.12,.10,.13,.20,3),
    },
    house={
        profile(2.85,2.18,.14,1.80,2.45,.90,1.32,.40,.39,.86,.18,.12,.12,.10,.11,.19,3),
        profile(3.20,2.57,.16,2.06,2.86,1.02,1.48,.46,.45,.92,.20,.14,.13,.11,.13,.20,3),
        profile(3.55,2.93,.20,2.28,3.23,1.10,1.60,.50,.48,.97,.23,.16,.14,.12,.14,.21,3),
    },
    courtMain={
        profile(2.55,1.85,.13,1.71,2.37,.88,1.27,.37,.36,.81,.16,.12,.11,.09,.11,.18,3),
        profile(2.85,2.10,.16,1.96,2.72,.96,1.38,.40,.41,.86,.19,.14,.12,.10,.12,.20,3),
        profile(3.13,2.38,.19,2.16,3.03,1.04,1.48,.44,.45,.92,.21,.15,.13,.11,.13,.21,3),
    },
    courtSide={
        profile(1.75,1.55,.10,1.46,2.01,.79,1.20,.29,.26,.75,.14,.11,.10,.08,.10,.17,3),
        profile(1.91,1.73,.12,1.61,2.27,.84,1.25,.32,.28,.80,.16,.12,.11,.09,.10,.18,3),
        profile(2.08,1.95,.15,1.79,2.50,.90,1.34,.34,.30,.82,.17,.13,.12,.10,.11,.19,3),
    },
    hall={
        profile(4.70,3.80,.25,2.40,3.90,1.38,1.79,.50,.60,1.02,.31,.19,.17,.16,.19,.23,4),
        profile(5.50,4.45,.31,2.82,4.60,1.60,2.06,.57,.67,1.13,.36,.23,.19,.19,.24,.24,4),
    },
    smith={profile(2.70,2.20,.10,1.94,2.59,1.27,1.40,.38,.30,1.21,.19,.14,.14,.12,.14,.19,3)},
    grain={profile(3.40,2.48,.31,2.29,3.05,1.33,1.58,.34,.24,1.54,.24,.16,.16,.14,.16,.23,4)},
    stall={profile(1.91,1.29,.06,1.53,1.99,1.33,1.32,.24,.22,.76,.20,.11,.12,.12,.12,.17,2)},
    landing={profile(1.86,1.38,.10,1.50,1.91,1.17,1.24,.24,.19,.90,.20,.11,.11,.10,.11,.16,2)},
}
for _,id in ipairs({"stall","landing"}) do types[id][1].open=true end
types.smith[1].frameWidth=.095
types.grain[1].frameWidth=.10
for _,b in ipairs(types.hall) do b.frameWidth,b.entryStand,b.turnDiameter=.13,1.12,1.32 end

return {
    profiles=types, unitsPerHeight=scale.unitsPerHeight, projection=scale.oldProjection,
    actor=scale.actor, bounds={-14.8,-9.3,16.5,8.4}, spawn={-.85,.25},
    road={y=.1,width=1.64,x0=-14.35,x1=16.12},
    bank={y=-7.66,width=.98,water=-8.80},
    court={bounds={-5.82,2.15,3.82,7.83},gateX=-.65,gateWidth=1.52,wall=.14,alleyWidth=1.44},
    hallCourt={7.48,-2.32,13.73,-.74},
    -- Front anchors stay fixed across size candidates. Only the separate turn sample rotates in place.
    sites={
        {id="terrace",type="terrace", door={-6,-1.66},facing="south",ridgeAxis="across"},
        {id="house",type="house", door={3.43,-1.67},facing="south",ridgeAxis="across"},
        {id="court-main",type="courtMain",door={-2.31,5.02},facing="east",ridgeAxis="across"},
        {id="court-side",type="courtSide",door={1.35,6.42},facing="west",ridgeAxis="depth"},
        {id="hall",type="hall",door={10.48,-2.38},facing="south",ridgeAxis="across"},
        {id="smith",type="smith",door={-9.70,1.79},facing="north",ridgeAxis="depth"},
        {id="grain",type="grain",door={7.72,2.08},facing="north",ridgeAxis="across"},
        {id="stall",type="stall",door={-10.85,-1.70},facing="south",ridgeAxis="across"},
        {id="landing",type="landing",door={-12.59,-6.62},facing="north",ridgeAxis="depth"},
        {id="turn",type="house",center={12.94,5.16},facing="east",ridgeAxis="across",fixedTier=2},
    },
    trees={
        {id="court-tree",x=3.00,y=3.03,r=.16},
        {id="street-tree",x=-1.02,y=-2.56,r=.18},
        {id="quay-tree",x=-11.1,y=-6.89,r=.17},
        {id="hall-tree",x=14.34,y=-2.58,r=.19},
    },
}
