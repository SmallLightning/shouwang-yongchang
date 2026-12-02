-- Native DrawNode architecture and props for the YC-004B visual layer.
local Dora = require("Dora")
local Vec, Color = Dora.Vec2, Dora.Color
local Objects = {}

local function painter(projection, x, y)
    local node = Dora.DrawNode()
    local anchor = Vec(projection:gridToWorld(x,y))
    local function point(u,v,z)
        local sx,sy = projection:gridToWorld(x+u,y+v,z)
        return Vec(sx-anchor.x,sy-anchor.y)
    end
    local function poly(vertices,fill,border,tint)
        local screen={}
        for i,p in ipairs(vertices) do screen[i]=point(p[1],p[2],p[3]) end
        node:drawPolygon(screen,Color(fill),border or 0,Color(tint or fill))
    end
    local function line(a,b,width,tint)
        node:drawSegment(point(a[1],a[2],a[3]),point(b[1],b[2],b[3]),width,Color(tint))
    end
    local function oval(x0,y0,z,rx,ry,tint)
        node:drawEllipse(point(x0,y0,z),rx,ry,Color(tint))
    end
    return {node=node,anchor=anchor,poly=poly,line=line,oval=oval}
end

local function box(p,x,y,w,d,z,h,front,side,top)
    p.poly({{x,y+d,z},{x+w,y+d,z},{x+w,y+d,z+h},{x,y+d,z+h}},front)
    p.poly({{x+w,y,z},{x+w,y+d,z},{x+w,y+d,z+h},{x+w,y,z+h}},side)
    p.poly({{x,y,z+h},{x+w,y,z+h},{x+w,y+d,z+h},{x,y+d,z+h}},top)
end

local function panel(p,x,y,z,w,h,tint)
    p.poly({{x,y,z},{x+w,y,z},{x+w,y,z+h},{x,y,z+h}},tint)
end

local function lattice(p,x,y,z,w,h)
    panel(p,x-.05,y,z-.06,w+.10,h+.12,0xff907861)
    panel(p,x,y,z,w,h,0xff584f43)
    for _,f in ipairs({.3,.60}) do p.line({x+w*f,y,z},{x+w*f,y,z+h},.37,0xffad9475) end
    p.line({x,y,z+h*.52},{x+w,y,z+h*.52},.38,0xffad9475)
end

local function roof(p,x0,x1,y0,y1,h,rise,front,back,edge)
    local ym=(y0+y1)/2
    p.poly({{x1,y0,h},{x1,y1,h},{x1,ym,h+rise}},0xffa69d8b,.26,edge)
    p.poly({{x0,y0,h},{x1,y0,h},{x1,ym,h+rise},{x0,ym,h+rise}},back)
    p.poly({{x0,y1,h},{x1,y1,h},{x1,ym,h+rise},{x0,ym,h+rise}},front)
    for _,side in ipairs({y0,y1}) do
        for i=1,3 do
            local f=i*.235
            p.line({x0,side+(ym-side)*f,h+rise*f},{x1,side+(ym-side)*f,h+rise*f},
                .37, side==y1 and 0xff5f635a or 0xff777b70)
        end
        for x=x0+.21,x1-.12,.34 do
            p.line({x,side,h},{x+.035,ym,h+rise},.26,0xff77796e)
        end
        p.line({x0,side,h-.05},{x1,side,h-.05},.95,edge)
    end
    p.line({x0,ym,h+rise},{x1,ym,h+rise},1.08,0xff72766b)
    for _,x in ipairs({x0,x1}) do
        p.line({x,ym,h+rise},{x,ym-.07,h+rise+.16},.60,edge)
    end
end

local wall={
    house={0xffece5d3,0xffc4bca8}, hall={0xffeee0c9,0xffbdab91},
    wing={0xffe5dac4,0xffbbaa91}, smith={0xffd8cab3,0xffaa9179},
    granary={0xffb69773,0xff8a7056}, store={0xffc0b59c,0xff9c8d75},
}

local function shop(p,x,y,w,d,h,index)
    local cloth=({0xffa47759,0xff8f9273,0xffb29a71,0xff9b725f,0xffb4a17b,0xff78866d})[index]
    box(p,x,y,w,d,.15,h*.77,0xffad8c65,0xff82674e,0xff977655)
    panel(p,x+.09,0,h*.28,w-.18,h*.47,0xff665743)
    panel(p,x+.05,0,h*.20,w-.10,h*.14,0xffb19571)
    for i=1,3 do
        p.oval(x+w*(.12+i*.18),-.02,h*.41,1.4,.95,
            i%2==0 and 0xffcbae83 or 0xff8e9170)
    end
    for _,u in ipairs({x+.10,x+w-.10}) do
        p.line({u,0,.05},{u,0,h*.97},.87,0xff634f3f)
    end
    p.poly({{x,y,h*1.15},{x+w,y,h*1.15},{x+w,0,h*.95},{x,0,h*.95}},cloth)
    for i=0,4 do
        local u=x+i*w/5
        local v=u+w*.085
        p.poly({{u,y,h*1.15},{v,y,h*1.15},{v,0,h*.95},{u,0,h*.95}},0x47eadabc)
    end
    panel(p,x,0,h*.82,w,h*.13,cloth)
    p.line({x,0,h*.81},{x+w,0,h*.81},.37,0xff7d6950)
    if index==1 or index==5 then
        p.line({x+w*.80,0,.47},{x+w*.80,0,1.46},.45,0xff6f543c)
        panel(p,x+w*.80,0,1.05,w*.12,.33,0xffae8360)
    end
end

function Objects.building(layers,projection,block)
    local right,bottom=block.max[1],block.max[2]
    local p=painter(projection,right,bottom)
    local x,y=block.min[1]-right,block.min[2]-bottom
    local w,d,h=-x,-y,block.height
    local kind=block.kind
    local index=tonumber(block.id:match("_(%d+)$"))
    local mid=x+w*.52
    p.oval(x+w*.39,-d*.24,.0,w*5.8,d*2.8,0x2f57523c)
    if kind=="stall" then
        shop(p,x,y,w,d,h,index)
    elseif kind=="cargo" then
        box(p,x,y,w,d,0,h,0xffa17d57,0xff806048,0xffb99770)
        for i=1,3 do panel(p,x,0,h*i/4,w,.042,0xff765c46) end
        for _,u in ipairs({x+.11,-.22}) do panel(p,u,0,.03,.10,h-.04,0xffc0a181) end
    else
        local colors=wall[kind]
        local raised=kind=="granary" and .45 or .20
        local eave=h*.86
        if kind=="hall" then eave=h*.90 end
        box(p,x,y,w,d,0,raised,0xffa69b83,0xff8b816c,0xffb9ac92)
        box(p,x+.075,y+.07,w-.15,d-.14,raised,eave-raised,colors[1],colors[2],colors[2])
        local wallY=-.065
        if kind=="granary" then
            for i=1,3 do
                local u=x+w*i/4
                panel(p,u-.08,0,.03,.16,raised,0xff796147)
                lattice(p,u-.18,wallY,h*.51,.36,h*.22)
            end
        elseif kind=="hall" then
            for i=1,4 do lattice(p,x+w*i/5-.21,wallY,h*.30,.42,h*.27) end
            for i=0,5 do
                local u=x+.12+(w-.24)*i/5
                panel(p,u,wallY,raised,.10,eave-.26,0xff80634b)
            end
        else
            lattice(p,x+w*.17,wallY,h*.41,w*.20,h*.24)
            if w>2.25 then lattice(p,x+w*.73,wallY,h*.42,w*.15,h*.23) end
        end
        local door=math.min(w*.33,kind=="hall" and 1.24 or .81)
        panel(p,mid-door/2-.05,wallY,raised,door+.10,h*.57,0xff83674d)
        panel(p,mid-door/2,wallY,raised,door,h*.53,kind=="smith" and 0xff4e463b or 0xff56493b)
        p.line({mid,wallY,raised},{mid,wallY,raised+h*.50},.45,0xff9a8064)
        p.line({x,wallY,eave-.11},{0,wallY,eave-.11},.78,0xff887461)
        if kind=="hall" or kind=="granary" then
            box(p,mid-door*.68,-.10,door*1.36,.20,0,.13,0xff998d78,0xff817563,0xffb6ab92)
            box(p,mid-door*.56,-.22,door*1.12,.22,.12,.12,0xffa69881,0xff887c68,0xffc2b398)
        end
        local cool=(kind=="house" and index%2==0) or kind=="hall"
        local roofFront= cool and 0xff545b53 or 0xff5f6054
        local roofBack= cool and 0xff6c7368 or 0xff77776a
        if kind=="smith" then roofFront,roofBack=0xff655d54,0xff7a7163 end
        if kind=="hall" then
            roof(p,x,0,y,0,eave-.27,.37,roofFront,roofBack,0xff474b43)
            roof(p,x+.18,-.18,y+.21,-.21,eave+.02,1.45,roofFront,roofBack,0xff454c44)
            panel(p,mid-.44,wallY,h*.68,.88,.18,0xff9b805c)
        else
            roof(p,x,0,y,0,eave,h*.38,roofFront,roofBack,0xff4b4d44)
        end
        if kind=="smith" then
            box(p,x+.25,y+.25,.38,.40,eave,.90,0xffa17963,0xff886651,0xff60524a)
            box(p,x+.20,y+.20,.47,.50,eave+.88,.14,0xff8e6b56,0xff725642,0xff51483f)
        end
    end
    layers:place(block.id,p.node,p.anchor,"base")
end

local leaf={
    elm={0xff78876a,0xff8e9b76,0xffa3a983,0xff68785f},
    willow={0xff82916c,0xff94a07b,0xffa9ae82,0xff738362},
    shrub={0xff839271,0xff9ca485,0xff9faa8b,0xff76856c},
}
local function canopy(p,x,y,z,r,s,tint)
    p.poly({{x-r*.88,y-.43*s,z},{x-.18*r,y-.74*s,z+.10},
        {x+r*.60,y-.43*s,z+.17},{x+r,y-.06*s,z+.03},{x+r*.57,y+.68*s,z-.09},
        {x-r*.52,y+.61*s,z-.07},{x-r,y+.14*s,z}},tint)
end

local function tree(p,kind,index)
    local f=.83+(index%4)*.10
    if kind=="shrub" then f=.42 end
    local colors=leaf[kind]
    p.oval(.35,.10,0,14*f,5*f,0x3151523d)
    p.line({0,0,0},{-.16,-.04,1.80*f},1.75*f,0xff75654c)
    p.line({-.08,0,.80*f},{.48,-.14,1.52*f},.85*f,0xff76674d)
    canopy(p,.19,.25,1.58*f,.92*f,.90*f,colors[4])
    canopy(p,-.54,-.12,1.90*f,.86*f,1.03*f,colors[1])
    canopy(p,.57,-.11,1.97*f,.80*f,.95*f,colors[1])
    canopy(p,-.02,.07,2.33*f,.98*f,1.11*f,colors[2])
    canopy(p,-.21,-.16,2.65*f,.65*f,.68*f,colors[3])
    if kind=="willow" then
        for i=-2,2 do
            local x=i*.44*f
            p.line({x,.24,1.84*f},{x+.04,.45,1.16*f+math.abs(i)*.11},.49,colors[4])
        end
    end
end

function Objects.decor(layers,projection,prop,i)
    local kind,x,y=prop.kind,prop.p[1],prop.p[2]
    local p=painter(projection,x,y)
    local wood,shade,top=0xffa0845f,0xff7e644d,0xffb1956f
    if leaf[kind] then
        tree(p,kind,i)
    elseif kind=="person" then
        p.oval(0,0,0,2.7,1.4,0x3f514434)
        local coat=({0xff7c6750,0xff6a7b6a,0xff868473,0xff90715c})[i%4+1]
        p.poly({{-.14,0,.04},{.17,0,.04},{.12,0,.68},{-.09,0,.69}},coat)
        p.line({0,0,.63},{.02,0,.95},1.32,0xffd1b58e)
        p.line({-.16,0,.96},{.20,0,.96},.7,0xff655748)
    elseif kind=="well" then
        p.oval(0,0,.05,5.1,2.9,0xff847e70)
        p.oval(0,0,.24,4.8,2.6,0xffb7ac94)
        p.oval(0,0,.25,3.0,1.42,0xff6f7465)
        p.line({-.29,0,.12},{-.29,0,.80},.55,shade)
        p.line({-.29,0,.75},{.29,0,.75},.48,shade)
    elseif kind=="rack" or kind=="fence" then
        local height=kind=="rack" and .92 or .43
        for _,u in ipairs({-.40,.40}) do p.line({u,0,0},{u,0,height},.62,shade) end
        p.line({-.46,0,height*.91},{.46,0,height*.91},.78,wood)
        if kind=="rack" then
            panel(p,-.24,0,height*.51,.28,height*.37,0xffb49b78)
            panel(p,.11,0,height*.37,.16,height*.49,0xff8d8e71)
        else
            p.line({-.45,0,.18},{.45,0,.18},.58,wood)
        end
    elseif kind=="post" then
        box(p,-.12,-.12,.24,.24,0,.63,wood,shade,top)
        p.oval(0,0,.40,1.6,.66,0xff675841)
    elseif kind=="flag" then
        p.line({0,0,0},{0,0,1.80},.65,shade)
        p.poly({{0,0,1.73},{.52,0,1.62},{.46,0,1.09},{0,0,1.23}},0xffa78254)
    elseif kind=="target" then
        p.line({-.17,0,0},{0,0,.63},.65,wood)
        p.line({.17,0,0},{0,0,.63},.65,wood)
        p.oval(0,0,.69,3.4,3.0,0xffad966d)
        p.oval(0,0,.70,1.35,1.18,0xff86694e)
    elseif kind=="anvil" then
        box(p,-.23,-.21,.46,.42,0,.34,wood,shade,top)
        box(p,-.31,-.13,.62,.26,.34,.25,0xff6b675e,0xff524e46,0xff858177)
    elseif kind=="survey" then
        for _,a in ipairs({{-.34,.15},{.34,.15},{0,-.30}}) do
            p.line({a[1],a[2],0},{0,0,1.02},.72,shade)
        end
        box(p,-.12,-.09,.24,.18,.98,.16,wood,shade,top)
    else
        local base=kind=="jars" and 0xff96775b or 0xffa88b67
        p.oval(-.13,.11,.1,3.5,2.2,0x35584a38)
        p.oval(-.13,.11,.26,2.8,2.6,base)
        p.oval(.19,-.13,.25,2.1,2.1,top)
        p.oval(-.13,.11,.45,1.2,.66,shade)
    end
    layers:place("visual-prop-"..i,p.node,p.anchor,kind=="person" and "actor" or "base")
    return p.node
end

return Objects
