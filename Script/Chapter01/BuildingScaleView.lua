local Dora=require("Dora")
local Vec,Color=Dora.Vec2,Dora.Color
local View={}

local function painter(projection,transform,ax,ay)
    local node=Dora.DrawNode()
    local function point(p)
        local x,y=transform(p[1],p[2])
        local wx,wy=projection:gridToWorld(x,y,p[3])
        return Vec(wx-ax,wy-ay)
    end
    return {
        node=node,
        poly=function(points,tint)
            local projected={}
            for i,vertex in ipairs(points) do projected[i]=point(vertex) end
            node:drawPolygon(projected,Color(tint),0,Color(tint))
        end,
        line=function(a,b,weight,tint) node:drawSegment(point(a),point(b),weight,Color(tint)) end,
    }
end

local function flat(p,x0,y0,x1,y1,z,tint)
    p.poly({{x0,y0,z},{x1,y0,z},{x1,y1,z},{x0,y1,z}},tint)
end

local function fascia(p,point,a,b,z0,z1,tint)
    p.poly({point(a,z0),point(b,z0),point(b,z1),point(a,z1)},tint)
end

local function footShade(p,x,y,z,width,depth)
    p.poly({{-x,-y,0},{x,-y,0},{x+.24,y+.09,0},{-x+.17,y+.09,0}},0xffb7b39c)
    flat(p,-x,-y,x,y,z,0xff9f917a)
    for k=-x+width*.12,x-width*.08,width*.22 do
        p.line({k,-y,z},{k,y,z},.27,0xff887b67)
    end
    p.line({-x,y,z},{x,y,z},.65,0xff988970)
    p.line({x,-y,z},{x,y,z},.54,0xffa89980)
end

local function faceInfo(model,b,p,u,v)
    local wx,wy=model:world(b,u,v)
    local x,y=p:gridToWorld(wx,wy)
    local vx,vy=wx-b.x,wy-b.y
    return x,y,-p.xy*vx+p.xx*vy>0
end

local function facade(p,b,face)
    local a,z=face.span,b.plinth
    local tint=face.light and 0xffeee6d4 or 0xffd3c8b1
    local point=face.point
    local function strip(lo,hi,base,top,c) fascia(p,point,lo,hi,base,top,c) end
    local beam=0xff79604a
    strip(-a,a,0,z,0xffa89b82)
    if face.entrance then
        local d=b.doorWidth/2
        local h=z+b.doorHeight
        -- This empty rectangle is a real hole. Only jambs and lintel surround it.
        strip(-a,-d,z,b.eave,tint)
        strip(d,a,z,b.eave,tint)
        strip(-d,d,h,b.eave,tint)
        strip(-d-.065,-d,z,h+.05,beam)
        strip(d,d+.065,z,h+.05,beam)
        strip(-d-.065,d+.065,h,h+.055,beam)
    else
        strip(-a,a,z,b.eave,tint)
    end
    strip(-a,a,b.eave-.08,b.eave,beam)
    for _,x in ipairs({-a+.075,a-.120}) do strip(x,x+.045,z,b.eave,0xffac936f) end
    local centers=face.entrance and {-a*.68,a*.68} or {-a*.48,a*.48}
    for _,x in ipairs(centers) do
        local cy=z+(b.eave-z)*.62
        strip(x-.175,x+.175,cy-.15,cy+.15,0xff997a5b)
        strip(x-.143,x+.143,cy-.12,cy+.12,0xff5a5143)
        p.line(point(x,cy-.12),point(x,cy+.12),.58,0xffc1a380)
        p.line(point(x-.143,cy),point(x+.143,cy),.56,0xffc1a380)
    end
end

local function paintRoof(p,b,model,projection)
    local across=b.ridgeAxis=="across"
    local halfU,halfV=b.width/2,b.depth/2
    local a,c=across and halfU or halfV,across and halfV or halfU
    local eave,ridge=b.eave,b.ridge
    local gap=.135
    local function point(u,v,z) return across and {u,v,z} or {v,u,z} end
    local function near(u,v)
        local q=point(u,v,0)
        local _,_,light=faceInfo(model,b,projection,q[1],q[2])
        return light
    end
    for _,s in ipairs({-1,1}) do
        if near(s*a,0) then
            p.poly({point(s*a,-c,eave),point(s*a,c,eave),point(s*a,0,ridge)},0xffc8bfaa)
        end
    end
    local function plane(s)
        local rim=s*(c+gap)
        local dark=near(0,rim)
        p.poly({point(-a-gap,rim,eave),point(a+gap,rim,eave),point(a+gap,0,ridge),
            point(-a-gap,0,ridge)},dark and 0xff52605a or 0xff6a766e)
        for i=1,5 do
            local fraction=i/6
            local v,z=rim*(1-fraction),eave+(ridge-eave)*fraction
            p.line(point(-a-gap,v,z),point(a+gap,v,z),.32,dark and 0xff657069 or 0xff79847a)
        end
        for u=-a-.01,a,.21 do
            p.line(point(u,rim,eave),point(u,0,ridge),.22,dark and 0xff626d65 or 0xff758077)
        end
        p.line(point(-a-gap,rim,eave),point(a+gap,rim,eave),1.02,0xff424b45)
    end
    local first=near(0,-c) and 1 or -1
    plane(first)
    plane(-first)
    p.line(point(-a-gap,0,ridge),point(a+gap,0,ridge),.80,0xff454f47)
end

function View.layout(projection,data)
    local ground=painter(projection,function(x,y) return x,y end,0,0)
    local x0,y0,x1,y1=table.unpack(data.bounds)
    flat(ground,x0-36,y0-36,x1+36,y1+36,0,0xffd7d6c4)
    flat(ground,x0,y0,x1,y1,0,0xffddd9c7)
    flat(ground,-8.1,-5.8,-2.22,1.95,0,0xffd1caba)
    flat(ground,-1.98,-2.16,6.16,2.43,0,0xffd3cbb8)
    flat(ground,-7.65,1.65,7.7,3.23,0,0xffc1bba9)
    flat(ground,-7.65,1.78,7.7,3.10,0,0xffcfc9b9)
    flat(ground,-5.38,-1.85,-3.75,1.78,0,0xffcfc9b9)
    flat(ground,6.18,-2.55,7.12,2.28,0,0xffcec5b1)
    for j=0,3 do
        local y=1.78+j*.33
        ground.line({-7.65,y,0},{7.7,y,0},.32,0xffb7b09e)
        for k=-7.64+(j%2)*.31,7.5,.66 do
            ground.line({k,y,0},{k+.025,y+.33,0},.34,0xffb7b09e)
        end
    end
    local patches={{-7.6,-4.9,.48,.35},{-6.85,4.32,.99,.46},{-1.35,-4.52,.62,.30},
        {3.35,-4.25,1.13,.54},{7.77,-1.0,.91,.45},{7.45,4.26,1.1,.47},{.55,4.58,.60,.29},
        {-8.1,-.72,.35,.45},{-7.76,4.62,.48,.28},{2.82,4.22,.72,.35}}
    for _,s in ipairs(patches) do
        local x,y,w,h=table.unpack(s)
        ground.poly({{x-w,y,0},{x-w*.5,y-h,0},{x+w*.68,y-h*.75,0},
            {x+w,y+h*.31,0},{x-w*.33,y+h,0}},0xffc4c8ae)
        for i=1,4 do
            local a=x+(i-2.5)*w*.32
            ground.line({a,y,0},{a+.06,y+.04,.07},.39,0xffa5ab8f)
        end
    end
    return ground.node
end

function View.build(projection,model,b,layers)
    local transform=function(u,v) return model:world(b,u,v) end
    local x,y=b.width/2,b.depth/2
    local _,front,plinth=model:opening(b)
    local d=b.doorWidth/2
    local base=painter(projection,transform,0,0)
    local yard=model:apron(b)
    flat(base,-d-.36,front-.09,d+.36,yard,0,0xffbfb7a4)
    if b.courtyard then
        flat(base,-x-.29,front-.04,x+.29,yard,0,0xffc8bfa8)
        for k=-x,x,.48 do base.line({k,front,0},{k,yard,0},.27,0xffb1a68d) end
        for v=front+.2,yard,.34 do base.line({-x,v,0},{x,v,0},.30,0xffb1a68d) end
        base.line({-x,yard,0},{-.72,yard,0},1.07,0xff9a9178)
        base.line({.72,yard,0},{x,yard,0},1.07,0xff9a9178)
    end
    footShade(base,x,y,plinth,b.width,b.depth)
    local tread=b.courtyard and .24 or .19
    for i=3,1,-1 do
        local v=front+(i-1)*tread
        local z=plinth*(4-i)/4
        flat(base,-d-.14,v,d+.14,v+tread,z,0xffc1b69e)
        base.line({-d-.14,v+tread,z},{d+.14,v+tread,z},.80,0xff998d76)
    end
    local group=Dora.Node()
    group:addChild(base.node)
    layers.bases:addChild(group)

    local faces={
        {id="entry",u=0,v=y,span=x,entrance=true,point=function(a,z) return {a,y,z} end},
        {id="rear",u=0,v=-y,span=x,point=function(a,z) return {a,-y,z} end},
        {id="left",u=-x,v=0,span=y,point=function(a,z) return {-x,a,z} end},
        {id="right",u=x,v=0,span=y,point=function(a,z) return {x,a,z} end},
    }
    for _,f in ipairs(faces) do
        local ax,ay,isNear=faceInfo(model,b,projection,f.u,f.v)
        local p=painter(projection,transform,ax,ay)
        f.light=isNear and f.id~="left" and f.id~="right"
        facade(p,b,f)
        f.visibleFromCamera=isNear
        f.node=p.node
        f.node.visible=isNear
        layers:place(b.id.."-"..f.id,f.node,Vec(ax,ay),"base")
    end
    local wx,wy=projection:gridToWorld(b.x,b.y)
    local _,frontDepth=projection:gridToWorld(b.x,b.y)
    local wxSpan,wySpan=model:dimensions(b)
    frontDepth=frontDepth-(math.abs(projection.yx)*wxSpan+math.abs(projection.yy)*wySpan)/2
    local roof=painter(projection,transform,wx,frontDepth)
    if b.courtyard then
        local upper=setmetatable({ridge=b.ridge,width=b.width*.79,depth=b.depth*.76,
            eave=b.eave+.27},{__index=b})
        local lower=setmetatable({ridge=b.eave+.49},{__index=b})
        paintRoof(roof,lower,model,projection)
        paintRoof(roof,upper,model,projection)
    else
        paintRoof(roof,b,model,projection)
    end
    layers:place(b.id.."-roof",roof.node,Vec(wx,frontDepth),"foreground")

    local debug=painter(projection,transform,0,0)
    local ink=0xffa16f35
    local function bar(u,z,tint)
        debug.line({u,front+.065,plinth},{u,front+.065,z},.92,tint)
        debug.line({u-.075,front+.065,z},{u+.075,front+.065,z},.66,tint)
    end
    bar(-d,plinth+b.doorHeight,ink)
    bar(d,plinth+b.doorHeight,ink)
    bar(-x-.22,b.eave,0xff81754c)
    bar(x+.22,b.ridge,0xff645b42)
    debug.line({0,front+.09,.035},{0,front+.52,.035},1.1,ink)
    debug.line({0,front+.52,.035},{-.12,front+.34,.035},.9,ink)
    debug.line({0,front+.52,.035},{.12,front+.34,.035},.9,ink)
    debug.line({-d,front+.065,plinth+b.doorHeight},{d,front+.065,plinth+b.doorHeight},.70,ink)
    layers.debug:addChild(debug.node)

    -- A separate hidden instrument samples rasterized geometry against native captures.
    local meter=painter(projection,transform,0,0)
    local head=plinth+b.doorHeight
    meter.poly({{-d,front,plinth},{d,front,plinth},{d,front,head},{-d,front,head}},0xffec1927)
    meter.line({-x,front,b.eave},{x,front,b.eave},.50,0xff184ced)
    if b.ridgeAxis=="across" then
        meter.line({-x-.135,0,b.ridge},{x+.135,0,b.ridge},.50,0xff13d034)
    else
        meter.line({0,-y-.135,b.ridge},{0,y+.135,b.ridge},.50,0xff13d034)
    end
    meter.node.visible=false
    layers.debug:addChild(meter.node)

    return {spec=b,base=base.node,faces=faces,roof=roof.node,debug=debug.node,meter=meter.node}
end

function View.setVisible(item,enabled)
    item.base.visible, item.roof.visible=enabled,enabled
    for _,face in ipairs(item.faces) do face.node.visible=enabled and face.visibleFromCamera end
end

return View
