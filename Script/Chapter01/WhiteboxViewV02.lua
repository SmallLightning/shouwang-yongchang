-- YC-004B native visual surfaces. The approved v01 map supplies every route and water outline.
local Dora = require("Dora")
local Objects = require("Script.Chapter01.WhiteboxObjectsV02")
local Vec,Color,Rect = Dora.Vec2,Dora.Color,Dora.Rect
local View = {}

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


local function roundedPatch(node,projection,x,y,r,s,seed,tint)
    local vertices={}
    for i=0,9 do
        local angle=i*math.pi/5
        local vary=.87+.12*math.sin(seed+i*2.7)
        vertices[#vertices+1]={x+math.cos(angle)*r*vary,y+math.sin(angle)*s*vary}
    end
    poly(node,projection,vertices,tint)
end

local function groundLayer(node,projection,data)
    node:drawRect(Rect(-4200,-4200,8400,8400),Color(0xffe2e0ca),0)
    -- Soft ground beyond the tested map edge. There is no separate visual platform.
    for i=1,17 do
        local x=i*7.2-13
        roundedPatch(node,projection,x,7+2*math.sin(i),11,9,i,0xffdbdbc0)
        roundedPatch(node,projection,x,62+2*math.sin(i*.8),10,8,i+7,0xffd5d6b8)
    end
    local fields = {
        {11,17,17,12},{29,13,18,9},{51,18,16,13},{81,13,18,11},
        {91,34,16,8},{15,43,11,8},{7,56,12,8},{31,53,17,11},
        {52,57,12,8},{79,59,18,12},{96,47,12,8},{62,11,15,8},
    }
    local colors={0xffced1b3,0xffd6d4b9,0xffd8d4be,0xffcdd2b8,0xffd4d4ba,0xffcdd0b1}
    for i,f in ipairs(fields) do
        roundedPatch(node,projection,f[1],f[2],f[3]*1.28,f[4]*1.25,i,0x38a8a984)
        roundedPatch(node,projection,f[1],f[2],f[3],f[4],i,colors[i%#colors+1])
        roundedPatch(node,projection,f[1]-.4,f[2]+.9,f[3]*.70,f[4]*.62,i+2,0x38ece3c7)
    end
    for i=1,430 do
        local x=(i*37%991)/10
        local y=(i*67%641)/10
        local radius=.42+(i%7)*.15
        local tint=({0x40aaaf89,0x48b0b18a,0x40ebddc1,0x4c9fa782,0x547e8b65})[i%5+1]
        local p=point(projection,{x,y})
        if i%4==0 then
            for j=0,2 do
                segment(node,projection,{x+j*.14,y},{x+j*.15+.06,y-.19-(j%2)*.13},.42,tint)
            end
        else
            node:drawEllipse(p,radius*3,radius*.92,Color(tint))
        end
    end
    -- The two untitled beds are decorative surface marks outside the residential lanes.
    for _,p in ipairs({{48.2,16.1},{18.3,55.7}}) do
        for j=0,3 do
            local x,y=p[1]+j*.12,p[2]+j*.24
            local r=2.70+j*.12
            segment(node,projection,{x,y},{x+r,y},1.05,0xffa8a582)
            for u=x+.12,x+r-.10,.28 do
                segment(node,projection,{u,y+.025},{u+.075,y-.07},.55,0xff87946d)
            end
        end
    end
    for _,zone in ipairs(data.zones) do
        local a,b=zone.polygon[1],zone.polygon[3]
        if zone.id=="farm" then
            local x0,y0,x1,y1=a[1],a[2],b[1],b[2]
            poly(node,projection,{{x0,y0+.15},{x1-.2,y0},{x1,y1-.12},{x0+.15,y1}},0xffb1b08c)
            for y=y0+.46,y1-.38,.81 do
                local taper=(math.floor(y)%3)*.13
                local left,right=x0+.28+taper,x1-.28
                poly(node,projection,{{left,y-.20},{right,y-.23},{right,y+.28},{left,y+.35}},0xffb9b093)
                segment(node,projection,{left,y+.29},{right,y+.25},.80,0xff908c67)
                for x=left+.18,right-.16,.51 do
                    segment(node,projection,{x,y+.05},{x+.065,y-.12},.55,0xff768a5d)
                    segment(node,projection,{x,y+.05},{x+.12,y+.018},.36,0xff89996c)
                end
            end
        elseif zone.id=="yard" then
            local x,y,r,bot=a[1]+.5,a[2]+.45,b[1]-.65,b[2]-.48
            poly(node,projection,{{x,y},{r,y+.18},{r,bot},{x+.12,bot+.04}},0xffc5b99a,.60,0xffa99e80)
            for h=1,9 do
                local u=x+(r-x)*h/10
                local v=bot-.30-.12*math.sin(h)
                segment(node,projection,{u,v},{u+.35,v+.04},.50,0xffb0a380)
            end
        elseif zone.id~="dock" then
            local x=(a[1]+b[1])/2
            local y=(a[2]+b[2])/2
            local tint=zone.id=="ancestral" and 0xffcbc4aa or 0xffd3c9ad
            roundedPatch(node,projection,x,y,(b[1]-a[1])*.54,(b[2]-a[2])*.51,9,tint)
            if zone.id=="ancestral" or zone.id:match("housing") then
                for h=0,3 do
                    local v=b[2]-.50-h*.42
                    segment(node,projection,{a[1]+1,v},{b[1]-.80,v},.45,0x9ea7977b)
                    for u=a[1]+1+(h%2)*.47,b[1]-.80,.95 do
                        segment(node,projection,{u,v},{u,v+.42},.38,0x83a6977e)
                    end
                end
            end
        end
    end
end

local function riverWithSceneryEnds(points)
    local half=#points//2
    local function extension(a,b)
        return lerp(a,b,-39/math.abs(a[1]-b[1]))
    end
    local list={extension(points[1],points[2])}
    for i=1,half do list[#list+1]=points[i] end
    list[#list+1]=extension(points[half],points[half-1])
    list[#list+1]=extension(points[half+1],points[half+2])
    for i=half+1,#points do list[#list+1]=points[i] end
    list[#list+1]=extension(points[#points],points[#points-1])
    return list
end

local function waterLayer(node,projection,data)
    poly(node,projection,riverWithSceneryEnds(data.bank),0xffaaae89)
    poly(node,projection,riverWithSceneryEnds(data.water),0xff74998c,.65,0xff7f947c)
    local half=(#data.water//2)
    for i=3,half-4,2 do
        local a,b=data.water[i],data.water[i+2]
        local c,d=data.water[#data.water+1-i],data.water[#data.water-1-i]
        for k,pair in ipairs({{a,b},{c,d}}) do
            local u,v=pair[1],pair[2]
            local tint=i%7==0 and 0xffa3ae8c or 0xff8ca58f
            segment(node,projection,u,v,k==1 and 1.30 or 1.55,tint)
            if i%7==0 then
                for n=1,3 do
                    local p=lerp(u,v,n/4)
                    local y=k==1 and -.28 or .28
                    segment(node,projection,{p[1],p[2]+y},{p[1]+.055*n,p[2]+y*1.30,.23+n*.069},
                        .55,0xff7c8d6c)
                end
            end
        end
    end
    for i=9,#data.riverCenter-12,7 do
        local a,b=data.riverCenter[i],data.riverCenter[i+5+i%3]
        local y=(i%11-5)*.37
        local tint=i%4==0 and 0xff9bb3a2 or 0xff86a698
        segment(node,projection,{a[1],a[2]+y},{b[1],b[2]+y},.53,tint)
        if i%3==0 then
            segment(node,projection,{a[1]+.75,a[2]+y+.25},{b[1]-.11,b[2]+y+.22},.36,0xff90aa96)
        end
    end
    local berth=data.berth
    local stern,bow=lerp(berth[1],berth[4],.54),lerp(berth[2],berth[3],.48)
    local hull={stern,lerp(berth[1],berth[2],.22),lerp(berth[1],berth[2],.78),bow,
        lerp(berth[4],berth[3],.80),lerp(berth[4],berth[3],.25)}
    local function highShape(height,inset)
        local result={}
        for _,p in ipairs(hull) do
            local midpoint=lerp(stern,bow,.50)
            local xy=lerp(p,midpoint,inset)
            result[#result+1]={xy[1],xy[2],height}
        end
        return result
    end
    poly(node,projection,hull,0xff6c5949,1.2,0xff728878)
    poly(node,projection,highShape(.23,0),0xffae8d66,.55,0xff634f3d)
    poly(node,projection,highShape(.19,.17),0xff735e49,.60,0xffc3a27b)
    for _,t in ipairs({.26,.49,.68}) do
        local p=lerp(berth[1],berth[2],t)
        local q=lerp(berth[4],berth[3],t)
        local u,v=lerp(p,q,.23),lerp(p,q,.76)
        segment(node,projection,{u[1],u[2],.32},{v[1],v[2],.32},1.20,0xffb09169)
    end
    local post={27.65,35.55,.40}
    segment(node,projection,{stern[1],stern[2],.28},post,.59,0xff9b8968)
end

local roadInks={
    main=0xffa67d47, military=0xffa66550, production=0xff8e8549,
    loop=0xffa28697, bank=0xff5f836f, second=0xff86634e,
}
local function stoneRoad(road) return road.kind=="main" or road.kind=="bank" end

local function roadSurface(node,projection,road)
    local fill=stoneRoad(road) and 0xffc9c4ae or 0xffbcb092
    local edge=stoneRoad(road) and 0xffb0aa93 or 0xffaea183
    poly(node,projection,ribbon(road.points,road.width),fill,.50,edge)
    for i,p in ipairs(road.points) do
        local radius=road.width/2
        roundedPatch(node,projection,p[1],p[2],radius,radius,i,fill)
    end
end

local function paving(node,projection,road)
    local wideStone=stoneRoad(road)
    local dark=wideStone and 0xffb2ab94 or 0xffaea183
    local light=wideStone and 0xffd0c9b2 or 0xffc6b99b
    for i=1,#road.points-1 do
        local a,b=road.points[i],road.points[i+1]
        local length=math.sqrt((b[1]-a[1])^2+(b[2]-a[2])^2)
        local nx,ny=normal(a,b)
        local safe=road.width*(wideStone and .44 or .33)
        local function off(p,n) return {p[1]+nx*n,p[2]+ny*n} end
        for s=.34,length-.21,wideStone and .56 or .86 do
            local p=lerp(a,b,s/length)
            local q=lerp(a,b,math.min(1,(s+.38)/length))
            local split=.08*math.sin(i+s*13)
            if wideStone then
                poly(node,projection,{off(p,-safe),off(q,-safe),off(q,split),off(p,split)},light)
                segment(node,projection,off(p,-safe),off(p,split),.32,dark)
                segment(node,projection,off(q,split),off(q,safe),.37,dark)
            else
                local u=(math.sin(s*21+i))*safe
                segment(node,projection,off(p,u),off(lerp(p,q,.32),u+.04),.46,light)
            end
        end
    end
end

local function dockSurface(node,projection,data,dock)
    poly(node,projection,dock,0xffa68b67,.80,0xff80664e)
    for y=34.3,40.5,.30 do
        local left,right=math.huge,-math.huge
        for i,p in ipairs(dock) do
            local q=dock[i%#dock+1]
            if (p[2]<=y and y<q[2]) or (q[2]<=y and y<p[2]) then
                local x=p[1]+(q[1]-p[1])*(y-p[2])/(q[2]-p[2])
                left,right=math.min(left,x),math.max(right,x)
            end
        end
        if left+.10<right then
            segment(node,projection,{left+.07,y},{right-.07,y},.48,0xff856b50)
            segment(node,projection,lerp({left,y+.06},{right,y+.06},.17),
                lerp({left,y+.06},{right,y+.06},.79),.37,0xffb89e77)
        end
    end
    local land,water=data.loading[1],data.loading[2]
    for j=0,6 do
        local a,b=lerp(land,water,j*.091),lerp(land,water,j*.091+.086)
        poly(node,projection,ribbon({a,b},1.66),j%2==0 and 0xffbbb09b or 0xffa69b87,.5,0xff8d8574)
    end
end

function View.build(layers,data,projection,model,supplement)
    groundLayer(draw(layers.ground),projection,data)
    waterLayer(draw(layers.waterBank),projection,data)

    local outlines=group(layers.debug,0,"zone-and-road-debug")
    local debug=draw(outlines)
    outlines.visible=false
    local labels=group(outlines,1,"landmarks")
    local dock
    for _,zone in ipairs(data.zones) do
        if zone.id=="dock" then dock=zone.polygon end
        poly(debug,projection,zone.polygon,0x20000000,1.25,0xff9b734d)
        View.sign(labels,zone.name,point(projection,zone.label,1.35),14)
    end

    local streets=draw(layers.bases,0)
    local bridges=draw(layers.bases,1)
    dockSurface(streets,projection,data,assert(dock))
    for _,road in ipairs(data.roads) do
        if road.id=="main_bridge" or road.id=="second_bridge" then
            deck(bridges,projection,model,road)
        else
            roadSurface(streets,projection,road)
            paving(streets,projection,road)
        end
        local tint=roadInks[road.kind]
        for i=1,#road.points-1 do
            segment(debug,projection,road.points[i],road.points[i+1],1.31,tint)
        end
    end

    for _,block in ipairs(data.buildings) do Objects.building(layers,projection,block) end
    local occupants={}
    for i,prop in ipairs(supplement) do
        local n=Objects.decor(layers,projection,prop,i)
        if prop.kind=="person" then occupants[#occupants+1]=n end
    end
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
        local section=lerp(land.gate,land.path[#land.path-1],.78)
        local pSection=point(projection,section)
        local shift=land.id=="main" and Vec(-34,23) or Vec(22,-22)
        View.sign(planning,land.id=="main" and "主陆路防区" or "侧翼陆路防区",pSection+shift,12,tint)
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

    return {planning=planning,outlines=outlines,npcs=occupants}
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
