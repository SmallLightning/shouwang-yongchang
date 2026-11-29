-- Native Dora whitebox surfaces and volumetric silhouettes.
local Dora = require("Dora")
local Vec,Color,Rect = Dora.Vec2,Dora.Color,Dora.Rect
local View = {}
local palette = {
    green=0xffd7dccc,warm=0xffe6d7be,clay=0xffdec9b7,water=0xffab8969,
    gold=0xffdfd0ab,neutral=0xffddd6c0,
}
local roads = {
    main={0xffdfc9a4,0xffab9581}, military={0xffcda58f,0xffa5826e},
    production={0xffc6bd93,0xffa29875},loop={0xffcebbb3,0xffa69591},
    bank={0xffd6d3bd,0xffa4a88f},second={0xffa78360,0xff80664d},
}
local materials = {
    house={0xffeae4d2,0xffc7beaa,0xff6c726b,0xff555c56},
    hall={0xfff3e7ca,0xffc7b398,0xff62675e,0xff474e47},
    wing={0xffe9dcc3,0xffc6b49b,0xff747568,0xff606457},
    smith={0xffdcceba,0xffb29881,0xff71685e,0xff59534d},
    granary={0xffe5d5b6,0xffbaa27f,0xff736855,0xff5e5546},
    stall={0xffd7be96,0xffab8d68,0xffab7b60,0xff8f6852},
    store={0xffcabca4,0xffa49a85,0xff9a9079,0xff827766},
    cargo={0xffb69572,0xff927353,0xffc5a681,0xffab8b65},
}

local function draw(parent,order)
    local node = Dora.DrawNode()
    parent:addChild(node,order or 0)
    return node
end

local function group(parent,order,tag)
    local node = Dora.Node()
    parent:addChild(node,order or 0,tag or "")
    return node
end

local function lerp(a,b,t)
    return {a[1]+(b[1]-a[1])*t,a[2]+(b[2]-a[2])*t}
end

local function normal(a,b)
    local x,y = b[1]-a[1],b[2]-a[2]
    local length=math.sqrt(x*x+y*y)
    return -y/length,x/length
end

local function crossSection(points,i,half)
    local a,b = points[math.max(1,i-1)],points[math.min(#points,i+1)]
    local nx,ny = normal(a,b)
    if i>1 and i<#points then
        local px,py = normal(a,points[i])
        local dot = nx*px+ny*py
        half = half/math.max(.65,dot)
    end
    local p = points[i]
    return {p[1]+nx*half,p[2]+ny*half},{p[1]-nx*half,p[2]-ny*half}
end

local function ribbon(points,width)
    local near,far = {},{}
    for i=1,#points do near[i],far[i]=crossSection(points,i,width/2) end
    for i=#far,1,-1 do near[#near+1]=far[i] end
    return near
end

local function poly(node,projection,list,fill,border,lineColor)
    local vertices = {}
    for _, p in ipairs(list) do
        local x,y = projection:gridToWorld(p[1],p[2],p[3])
        vertices[#vertices+1]=Vec(x,y)
    end
    node:drawPolygon(vertices,Color(fill),border or 0,Color(lineColor or fill))
end

local function segment(node,projection,a,b,width,color)
    local ax,ay = projection:gridToWorld(a[1],a[2],a[3])
    local bx,by = projection:gridToWorld(b[1],b[2],b[3])
    node:drawSegment(Vec(ax,ay),Vec(bx,by),width,Color(color))
end

local function point(projection,p,h)
    return Vec(projection:gridToWorld(p[1],p[2],h))
end

function View.sign(parent,text,p,size,tint)
    local label = assert(Dora.Label("sarasa-mono-sc-regular",size))
    label.text,label.color = text,Color(tint or 0xff393b30)
    label.anchor = Vec(.5,.5)
    local sign=group(parent,0)
    sign.position=p
    local width=14+(utf8.len(text) or #text)*size
    local back=draw(sign)
    back:drawRoundedRect(Rect(-width/2,-size*.78,width,size*1.56),4,
        Color(0xf7f2ecdc),.45,Color(0xffa29783))
    sign:addChild(label,1)
    return sign
end

local function volume(layers,projection,block)
    local model=Dora.DrawNode()
    local x0,y0,x1,y1 = block.min[1],block.min[2],block.max[1],block.max[2]
    local ym,h=(y0+y1)/2,block.height
    local anchor=point(projection,{x1,y1})
    local material=materials[block.kind]
    local function p(x,y,z)
        local u,v=projection:gridToWorld(x,y,z)
        return Vec(u-anchor.x,v-anchor.y)
    end
    local function face(points,tint)
        model:drawPolygon(points,Color(tint),.38,Color(0x664c4338))
    end
    local isRoof=block.kind~="cargo" and block.kind~="store"
    face({p(x0,y1,0),p(x1,y1,0),p(x1,y1,h),p(x0,y1,h)},material[1])
    face({p(x1,y1,0),p(x1,y0,0),p(x1,y0,h),p(x1,y1,h)},material[2])
    if isRoof then
        local ridge=h+(block.kind=="hall" and 1.18 or .62)
        face({p(x1,y0,h),p(x1,y1,h),p(x1,ym,ridge)},material[2])
        face({p(x0,y0,h),p(x1,y0,h),p(x1,ym,ridge),p(x0,ym,ridge)},material[3])
        face({p(x0,y1,h),p(x1,y1,h),p(x1,ym,ridge),p(x0,ym,ridge)},material[4])
        model:drawSegment(p(x0,ym,ridge),p(x1,ym,ridge),.75,Color(material[3]))
        if h>1.45 then
            local mid=(x0+x1)/2
            local door=math.min(.50,(x1-x0)*.20)
            face({p(mid-door,y1,.05),p(mid+door,y1,.05),
                p(mid+door,y1,h*.60),p(mid-door,y1,h*.60)},0xff8a7356)
        end
    else
        face({p(x0,y0,h),p(x1,y0,h),p(x1,y1,h),p(x0,y1,h)},material[3])
    end
    layers:place(block.id,model,anchor,"base")
end

local function deck(node,projection,model,road)
    local source=road.points
    local samples={}
    for i=1,#source-1 do
        local a,b=source[i],source[i+1]
        local count=math.ceil(math.sqrt((b[1]-a[1])^2+(b[2]-a[2])^2)/.34)
        for k=0,count-1 do samples[#samples+1]=lerp(a,b,k/count) end
    end
    samples[#samples+1]=source[#source]
    local oldL,oldR
    local main=road.id=="main_bridge"
    local top,side=main and 0xffd4c8ae or 0xffb38e67,main and 0xff9f9583 or 0xff82694e
    for i,p in ipairs(samples) do
        local left,right=crossSection(samples,i,road.width/2)
        local _,height=model:bridgeAt(p[1],p[2])
        left[3],right[3]=height,right[3] or height
        if i>1 then
            poly(node,projection,{oldL,left,{left[1],left[2],height-.26},
                {oldL[1],oldL[2],oldL[3]-.26}},side)
            poly(node,projection,{oldL,left,right,oldR},top)
            if i%2==0 then segment(node,projection,left,right,.40,side) end
            segment(node,projection,{oldL[1],oldL[2],oldL[3]+.12},{left[1],left[2],height+.12},.90,side)
            segment(node,projection,{oldR[1],oldR[2],oldR[3]+.12},{right[1],right[2],height+.12},.90,side)
        end
        oldL,oldR=left,right
    end
end

local function dashes(node,projection,path,color)
    local offset=0
    for i=1,#path-1 do
        local a,b=path[i],path[i+1]
        local length=math.sqrt((b[1]-a[1])^2+(b[2]-a[2])^2)
        if length>0 then
            local t=0
            while t<length do
                local phase=(offset+t)%1.6
                local width=math.min(length-t,phase<.96 and .96-phase or 1.6-phase)
                if width<1e-6 then width=math.min(length-t,1e-5) end
                if phase<.96 then segment(node,projection,lerp(a,b,t/length),lerp(a,b,(t+width)/length),1.3,color) end
                t=t+width
            end
            offset=offset+length
        end
    end
end

function View.build(layers,data,projection,model)
    local ground=draw(layers.ground)
    ground:drawRect(Rect(-4200,-4200,8400,8400),Color(0xfff1ecde),0)
    poly(ground,projection,data.terrain,0xffd9d9c5,1.0,0xffa6a58e)
    local surfaces=draw(layers.ground,1)
    local outlines=group(layers.debug,0,"zone-outlines")
    local debug=draw(outlines)
    outlines.visible=false

    local labels=group(layers.debug,1,"landmarks")
    for _, zone in ipairs(data.zones) do
        poly(surfaces,projection,zone.polygon,palette[zone.palette],.5,0xffa9a188)
        poly(debug,projection,zone.polygon,0x20000000,1.25,0xff9b734d)
        local position=point(projection,zone.label,1.35)
        View.sign(labels,zone.name,position,14)
        if zone.id=="farm" then
            local a,b=zone.polygon[1],zone.polygon[3]
            for y=a[2]+.7,b[2]-.6,1.07 do
                segment(surfaces,projection,{a[1]+.6,y},{b[1]-.5,y},1.65,0xff8b9b6d)
            end
        elseif zone.id=="yard" then
            local a,b=zone.polygon[1],zone.polygon[3]
            local x,y,r,bot=a[1]+1,a[2]+1.9,b[1]-1,b[2]-.7
            poly(surfaces,projection,{{x,y},{r,y},{r,bot},{x,bot}},0xffd8ceb0,.75,0xffb1a582)
        end
    end

    local river=draw(layers.waterBank)
    poly(river,projection,data.bank,0xffa2a78b,0)
    poly(river,projection,data.water,0xff789e94,1.2,0xff668b81)
    for i=11,#data.riverCenter-12,18 do
        local a,b=data.riverCenter[i],data.riverCenter[i+9]
        segment(river,projection,{a[1],a[2]+.43},{b[1],b[2]+.43},.6,0xff9cbbb0)
    end
    poly(river,projection,data.berth,0x3fbdc8ad,.9,0xff6b897b)
    local berth=data.berth
    local stern,bow=lerp(berth[1],berth[4],.5),lerp(berth[2],berth[3],.5)
    poly(river,projection,{stern,lerp(berth[1],berth[2],.25),lerp(berth[1],berth[2],.78),bow,
        lerp(berth[4],berth[3],.79),lerp(berth[4],berth[3],.22)},0xff9a7758,1,0xff6b513d)
    segment(river,projection,lerp(stern,bow,.27),lerp(stern,bow,.78),.65,0xffcdb197)

    local streets=draw(layers.bases,0)
    local bridges=draw(layers.bases,1)
    for _, road in ipairs(data.roads) do
        if road.id=="main_bridge" or road.id=="second_bridge" then
            deck(bridges,projection,model,road)
        else
            local colors=roads[road.kind]
            poly(streets,projection,ribbon(road.points,road.width),colors[1],.62,colors[2])
            for _, p in ipairs(road.points) do
                streets:drawEllipse(point(projection,p),road.width*3.0,road.width*1.50,Color(colors[1]))
            end
        end
    end
    local load,water=data.loading[1],data.loading[2]
    for j=0,3 do
        local a,b=lerp(load,water,j*.11),lerp(load,water,j*.11+.10)
        poly(streets,projection,ribbon({a,b},1.66),j%2==0 and 0xffc9ad89 or 0xffaf9677,.58,0xff8e795e)
    end
    for _, block in ipairs(data.buildings) do volume(layers,projection,block) end
    layers:sortDepth()

    local planning=group(layers.debug,5,"future-planning")
    planning.visible=false
    local ink=draw(planning)
    dashes(ink,projection,data.future.wall,0xff9f783f)
    for _, land in ipairs(data.future.land) do
        local tint=land.id=="main" and 0xffa35e4e or 0xff96664a
        dashes(ink,projection,land.path,tint)
        local p=point(projection,land.gate)
        ink:drawPolygon({p+Vec(0,7),p+Vec(7,0),p+Vec(0,-7),p+Vec(-7,0)},Color(tint),.6,Color(0xfff3ecdd))
        View.sign(planning,land.name,p+Vec(0,14),13,tint)
        local start=point(projection,land.path[1])
        View.sign(planning,land.id=="main" and "主陆路防区" or "侧翼陆路防区",start+Vec(0,16),12,tint)
    end
    for _, path in ipairs(data.future.water) do dashes(ink,projection,path,0xff426f65) end
    for _, gate in ipairs(data.future.waterGates) do
        local p=point(projection,gate)
        ink:drawRing(p,3.4,6.5,Color(0xff426f65))
        View.sign(planning,"水门 / 闸口候选",p+Vec(0,12),12,0xff426f65)
    end
    View.sign(planning,"水路防区",point(projection,data.riverCenter[195])+Vec(0,14),12,0xff426f65)
    local cargo=point(projection,data.future.cargoGate)
    ink:drawRect(Rect(cargo.x-6,cargo.y-6,12,12),Color(0xff748653),1,Color(0xfff3ecdd))
    View.sign(planning,"粮草运输口 A",cargo+Vec(0,15),13,0xff52693f)

    local occupants=group(layers.debug,2,"npc-placeholders")
    occupants.visible=false
    for _, npc in ipairs(data.npcs) do
        local p=point(projection,npc.point)
        local marker=draw(occupants)
        marker:drawDot(p,3.0,Color(0xff6f8b79))
        View.sign(occupants,npc.name,p+Vec(0,11),12,0xff426357)
    end
    return {planning=planning,outlines=outlines,npcs=occupants,labels=labels}
end

function View.player()
    local n=Dora.DrawNode()
    n:drawEllipse(Vec(0,0),6.3,3.3,Color(0x523e3e35))
    n:drawPolygon({Vec(-4,2),Vec(4,2),Vec(5,12),Vec(-4,12)},Color(0xff8b553b),.70,Color(0xff504235))
    n:drawDot(Vec(.2,15),3.7,Color(0xffe4ca9e))
    n:drawRect(Rect(-4.4,16.2,8.8,2.1),Color(0xff5f6d58),0)
    n:drawRing(Vec(0,0),5.9,7.0,Color(0xff9f6b39))
    return n
end

return View
