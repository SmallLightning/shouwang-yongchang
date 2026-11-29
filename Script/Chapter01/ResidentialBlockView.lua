local Dora=require("Dora")
local HouseView=require("Script.Chapter01.BuildingScaleView")
local Vec,Color=Dora.Vec2,Dora.Color
local View={}

local function paint(projection,ax,ay)
    local node=Dora.DrawNode()
    local function point(x,y,z)
        local px,py=projection:gridToWorld(x,y,z)
        return Vec(px-ax,py-ay)
    end
    local p={node=node}
    function p.poly(vertices,tone)
        local points={}
        for i,v in ipairs(vertices) do points[i]=point(table.unpack(v)) end
        node:drawPolygon(points,Color(tone),0,Color(tone))
    end
    function p.box(x0,y0,x1,y1,z0,z1,top,front,side)
        p.poly({{x0,y1,z0},{x1,y1,z0},{x1,y1,z1},{x0,y1,z1}},front)
        p.poly({{x1,y0,z0},{x1,y1,z0},{x1,y1,z1},{x1,y0,z1}},side)
        p.poly({{x0,y0,z1},{x1,y0,z1},{x1,y1,z1},{x0,y1,z1}},top)
    end
    function p.flat(x0,y0,x1,y1,tone)
        p.poly({{x0,y0},{x1,y0},{x1,y1},{x0,y1}},tone)
    end
    function p.line(a,b,width,tone)
        node:drawSegment(point(table.unpack(a)),point(table.unpack(b)),width,Color(tone))
    end
    function p.ellipse(x,y,z,rx,ry,tone)
        node:drawEllipse(point(x,y,z),rx,ry,Color(tone))
    end
    return p
end

local function strip(p,a,b,half,tone)
    local dx,dy=b[1]-a[1],b[2]-a[2]
    local factor=half/math.sqrt(dx*dx+dy*dy)
    local x,y=-dy*factor,dx*factor
    p.poly({{a[1]+x,a[2]+y},{a[1]-x,a[2]-y},{b[1]-x,b[2]-y},{b[1]+x,b[2]+y}},tone)
end

local function terrain(model,projection,layers)
    local data=model.data
    local x0,y0,x1,y1=table.unpack(data.bounds)
    local p=paint(projection,0,0)
    p.flat(x0-25,y0-25,x1+25,y1+25,0xffd8d1bc)
    p.flat(x0-.42,y0-.38,x1+.40,y1+.17,0xffdad1b6)
    p.poly({{x0-.26,1.86},{-6.14,1.52},{-4.40,1.60},{-2.90,1.43},
        {-2.90,6.42},{-4.34,6.73},{-7.40,6.43},{x0-.29,4.95}},0xffc9caac)
    p.poly({{3.37,1.65},{5.42,1.53},{x1+.12,1.74},{x1+.39,3.55},
        {7.66,6.46},{5.92,6.73},{3.40,6.51}},0xffc3c7a6)
    p.poly({{4.28,4.74},{5.18,4.37},{6.29,4.68},{6.93,5.46},
        {5.95,6.18},{4.30,5.97}},0xffbcc2a1)
    p.poly({{-7.45,4.25},{-6.66,3.70},{-5.46,4.13},{-5.13,5.20},
        {-6.23,5.70},{-7.06,5.31}},0xffc1c5a6)
    p.flat(-6.5,-3.17,-.72,.16,0xffc7b89d)
    p.flat(2.67,-3.45,6.95,-.20,0xffc7b89e)
    p.flat(-2.90,2.43,3.37,6.42,0xffcdbfa4)
    p.flat(-1.20,3.02,1.49,5.62,0xffddd2b9)
    p.flat(-.21,2.44,1.28,3.04,0xffd9cfb6)
    for i=0,5 do
        local y=3.03+i*.42
        p.line({-1.19,y},{1.46,y},.32,0xffb6aa90)
        for x=-1.16+(i%2)*.19,1.43,.48 do
            p.line({x,y},{x,y+.40},.29,0xffb9ae94)
        end
    end

    local shore=data.shore
    local first,last=shore[1],shore[#shore]
    local water={{first[1]-25,y0-25},{last[1]+25,y0-25},{last[1]+25,last[2]}}
    for i=#shore,1,-1 do water[#water+1]=shore[i] end
    water[#water+1]={first[1]-25,first[2]}
    p.poly(water,0xff789991)
    for i=1,#shore-1 do
        local a,b=shore[i],shore[i+1]
        p.poly({a,b,{b[1],b[2]+.16},{a[1],a[2]+.16}},0xffadb2a1)
        p.poly({a,b,{b[1],b[2]-.15},{a[1],a[2]-.15}},0xff668881)
        p.line({a[1],a[2]-.32},{b[1],b[2]-.32},.39,0xff9aafa0)
        local x,y=(a[1]+b[1])/2,(a[2]+b[2])/2
        for j=1,3 do
            local off=(j-1)*.36
            p.line({x-.46+off,y-.61-j*.13},{x-.03+off,y-.61-j*.13},.31,0xffa2b3a2)
        end
    end

    for _,road in ipairs(data.roads) do
        local color=road.id=="main" and 0xffd4ccba or 0xffc1b499
        for i=1,#road.points-1 do
            local a,b=road.points[i],road.points[i+1]
            strip(p,a,b,road.width/2,0xffb0a58e)
            strip(p,a,b,road.width/2-.045,color)
        end
    end
    local main=data.roads[1]
    local center=main.points[1][2]
    for i=0,3 do
        local y=center-.66+i*.33
        p.line({x0,y},{x1,y},.40,0xffb6ad99)
        for j=0,24 do
            local x=x0+.11+j*.62+(i%2)*.29
            if x<x1 then
                local stagger=((j*19+i*7)%5-2)*.035
                p.line({x+stagger,y},{x+stagger+.033,y+.33},.34,0xffb7ac98)
            end
        end
    end

    -- Soft bank/court-edge planting, kept outside the authored walk corridors.
    local patches={{-7.0,-2.98},{-6.90,2.04},{-5.19,4.18},{-3.70,5.40},{5.41,4.15},{6.5,2.38},
        {6.90,-1.0},{1.61,-3.05},{-.31,-3.48},{3.17,6.24},{-2.69,6.30},{.18,6.14},{5.9,5.98}}
    for _,u in ipairs(patches) do
        local x,y=u[1],u[2]
        p.ellipse(x,y,0,10,3.0,0xffb3baa0)
        for i=1,4 do
            local xx=x+(i-2.5)*.068
            p.line({xx,y,0},{xx+.034,y+.02,.075+(i%2)*.055},.45,0xff7a8a69)
        end
    end
    layers.ground:addChild(p.node)
end

local function prop(projection,layers,thing)
    local x,y=thing.x,thing.y
    local ax,ay=projection:gridToWorld(x,y)
    local p=paint(projection,ax,ay)
    local kind=thing.kind
    p.ellipse(x,y,0,9,3,0x46635d47)
    if kind=="tree" then
        p.box(x-.08,y-.075,x+.08,y+.09,0,1.0,0xff826c50,0xff7d6a50,0xff655641)
        p.line({x,y,.54},{x-.20,y-.07,1.28},1.34,0xff807256)
        local willow=thing.id=="willow"
        for i,v in ipairs({{-.19,-.10,.99},{.17,-.06,1.08},{-.24,.06,1.29},{.14,.08,1.37},{-.04,.02,1.55}}) do
            local xx,yy,z=x+v[1],y+v[2],v[3]
            p.box(xx-.30,yy-.21,xx+.31,yy+.22,z-.10,z+.30,
                i%2==0 and 0xff9da887 or 0xff879779,0xff81916f,0xff6d805f)
        end
        if willow then
            for i=-3,3 do
                p.line({x+i*.105,y+.18,1.24},{x+i*.115,y+.20,.97-math.abs(i)*.03},.57,0xff8e9e7a)
            end
        end
    elseif kind=="well" then
        p.box(x-.24,y-.235,x+.24,y+.235,0,.28,0xffa39c88,0xff8e8574,0xff7d7566)
        p.ellipse(x,y,.30,5.3,3.0,0xff665f52)
        p.ellipse(x+.014,y+.017,.295,3.6,1.88,0xff637d73)
    elseif kind=="rack" then
        for _,i in ipairs({-.17,.17}) do
            p.line({x+i,y,0},{x+i,y,.54},.94,0xff7b6347)
        end
        p.line({x-.24,y,.53},{x+.23,y,.53},.80,0xff847256)
        p.poly({{x-.12,y,.52},{x+.10,y,.52},{x+.11,y,.26},{x-.13,y,.27}},0xffb18a6b)
    else
        p.box(x-.146,y-.135,x+.15,y+.13,0,.21,0xffb29b74,0xffa2845d,0xff896d50)
        local xo=kind=="baskets" and -.15 or .13
        p.box(x+xo-.084,y+.035,x+xo+.08,y+.16,0,.14,0xffc1a979,0xffa78c62,0xff8c7555)
    end
    layers:place(thing.id,p.node,Vec(ax,ay),"foreground")
end

local function wallSection(projection,layers,box,id)
    local x0,y0,x1,y1=table.unpack(box)
    local ax,ay=projection:gridToWorld(x1,y1)
    local p=paint(projection,ax,ay)
    p.box(x0,y0,x1,y1,0,.48,0xffa9a387,0xffe2dac5,0xffb9b099)
    local alongX=x1-x0>y1-y0
    local ox,oy=alongX and 0 or .025,alongX and .028 or 0
    p.box(x0-ox,y0-oy,x1+ox,y1+oy,.46,.51,0xff6e7768,0xff666d60,0xff555e54)
    layers:place(id,p.node,Vec(ax,ay),"base")
end

local function wall(projection,layers,rect,id)
    local x0,y0,x1,y1=table.unpack(rect)
    local dx,dy=x1-x0,y1-y0
    local alongX=dx>dy
    local count=math.ceil(math.max(dx,dy)/.39)
    for i=1,count do
        local a,b=(i-1)/count,i/count
        local piece=alongX and {x0+dx*a,y0,x0+dx*b,y1} or {x0,y0+dy*a,x1,y0+dy*b}
        wallSection(projection,layers,piece,id.."-"..i)
    end
end

local function gate(model,projection,layers)
    local c=model.data.court
    for i,rect in ipairs(model.fixedWalls) do wall(projection,layers,rect,"court-boundary-"..i) end
    local x,y=table.unpack(c.gate)
    local hw=c.gateWidth/2
    local ax,ay=projection:gridToWorld(x+hw,y+c.wall)
    local p=paint(projection,ax,ay)
    local h=1.52
    for _,s in ipairs({-1,1}) do
        local a,b=x+s*hw,x+s*(hw+.12)
        p.box(math.min(a,b),y-.04,math.max(a,b),y+c.wall+.035,0,h+.11,0xffa08a6b,0xff765c44,0xff65523c)
    end
    p.box(x-hw-.18,y-.17,x+hw+.18,y+c.wall+.16,h,h+.15,0xff788072,0xff585f54,0xff4b554c)
    p.line({x-hw-.14,y+.16,h+.20},{x+hw+.14,y+.16,h+.20},.67,0xff536157)
    layers:place("court-gate",p.node,Vec(ax,ay),"foreground")
end

local function shopDetail(projection,layers,b,i)
    local v=b.footprint[4]
    local ax,ay=projection:gridToWorld(b.x,v)
    local p=paint(projection,ax,ay)
    local tints={0xffa17c61,0xff828e70,0xffaa956c}
    p.poly({{b.x-.43,v+.013,1.47},{b.x+.43,v+.013,1.47},
        {b.x+.47,v+.16,1.39},{b.x-.47,v+.16,1.39}},tints[i])
    p.line({b.x-.46,v+.16,1.39},{b.x+.46,v+.16,1.39},.60,0xff87745c)
    for _,o in ipairs({-.22,0,.22}) do
        p.line({b.x+o,v+.015,1.47},{b.x+o,v+.16,1.39},.29,0xffc1ad8c)
    end
    layers:place(b.id.."-awning",p.node,Vec(ax,ay),"base")
end

function View.build(projection,model,layers)
    terrain(model,projection,layers)
    gate(model,projection,layers)
    local items={}
    for i,b in ipairs(model.buildings) do
        local item=HouseView.build(projection,model,b,layers)
        item.debug.visible=false
        items[b.id]=item
        if b.group=="row" then
            -- The contiguous bays share one roof. Individual wall shells stay addressable.
            item.roof.visible=false
            shopDetail(projection,layers,b,i)
        end
    end
    local a,c=model.byId["row-1"],model.byId["row-3"]
    local beam=setmetatable({id="row-eaves",x=(a.x+c.x)/2,width=c.footprint[3]-a.footprint[1]},{__index=a})
    local shared=HouseView.build(projection,model,beam,layers)
    shared.base.visible,shared.debug.visible=false,false
    for _,face in ipairs(shared.faces) do face.node.visible=false end
    for _,object in ipairs(model.data.props) do prop(projection,layers,object) end
    return items,shared.roof
end

function View.showHouse(item,enabled)
    HouseView.setVisible(item,enabled)
end

return View
