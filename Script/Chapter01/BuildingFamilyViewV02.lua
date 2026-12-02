local Dora=require("Dora")
local Vec,Color=Dora.Vec2,Dora.Color
local View={}

local function drawing(projection,transform)
    local node=Dora.DrawNode()
    local triangles={}
    local bounds={math.huge,math.huge,-math.huge,-math.huge}
    local function project(p)
        local x,y=transform(p[1],p[2])
        local wx,wy=projection:gridToWorld(x,y,p[3])
        return {wx,wy,p[3] or 0}
    end
    local d={node=node,triangles=triangles,bounds=bounds}
    function d.nears(u,v)
        local x0,y0=transform(0,0)
        local x1,y1=transform(u,v)
        return -projection.xy*(x1-x0)+projection.xx*(y1-y0)>0
    end
    function d.face(points,tint,mesh)
        local coords,vertices={},{}
        for i,p in ipairs(points) do
            local v=project(p)
            vertices[i],coords[i]=v,Vec(v[1],v[2])
            bounds[1],bounds[2]=math.min(bounds[1],v[1]),math.min(bounds[2],v[2])
            bounds[3],bounds[4]=math.max(bounds[3],v[1]),math.max(bounds[4],v[2])
        end
        node:drawPolygon(coords,Color(tint),0,Color(tint))
        if mesh~=false then
            for i=2,#vertices-1 do
                local a,b,c=vertices[1],vertices[i],vertices[i+1]
                local det=(b[2]-c[2])*(a[1]-c[1])+(c[1]-b[1])*(a[2]-c[2])
                if math.abs(det)>1e-7 then triangles[#triangles+1]={a,b,c,1/det} end
            end
        end
    end
    function d.line(a,b,w,color)
        local x,y=project(a),project(b)
        node:drawSegment(Vec(x[1],x[2]),Vec(y[1],y[2]),w,Color(color))
    end
    function d.oval(x,y,z,rx,ry,color)
        local v=project({x,y,z})
        node:drawEllipse(Vec(v[1],v[2]),rx,ry,Color(color))
    end
    return d
end

local function flat(p,x0,y0,x1,y1,z,tint)
    if tint==nil then z,tint=0,z end
    p.face({{x0,y0,z},{x1,y0,z},{x1,y1,z},{x0,y1,z}},tint)
end

local function box(p,x0,y0,x1,y1,z0,z1,top,front,side)
    local y=p.nears(0,1) and y1 or y0
    local x=p.nears(1,0) and x1 or x0
    p.face({{x0,y,z0},{x1,y,z0},{x1,y,z1},{x0,y,z1}},front)
    p.face({{x,y0,z0},{x,y1,z0},{x,y1,z1},{x,y0,z1}},side)
    flat(p,x0,y0,x1,y1,z1,top)
end

local function stripe(p,point,a,b,z0,z1,tint)
    p.face({point(a,z0),point(b,z0),point(b,z1),point(a,z1)},tint)
end

local function part(world,model,b,category,u,v)
    local project=world.projection
    local x,y=model:world(b,u,v)
    local _,depth=project:gridToWorld(x,y)
    local mesh=drawing(project,function(a,c) return model:world(b,a,c) end)
    mesh.category,mesh.owner,mesh.depth=category,b.id,depth
    world:register(mesh)
    world.byId[b.id][#world.byId[b.id]+1]=mesh
    return mesh
end

local function isNear(model,b,projection,u,v)
    local x,y=model:world(b,u,v)
    return -projection.xy*(x-b.x)+projection.xx*(y-b.y)>0
end

local palette={
    terrace={0xffeee3cd,0xffcbbda3,0xff927558},
    house={0xffeee6d4,0xffcfc6af,0xff886c50},
    courtMain={0xffeee8d8,0xffd4c8af,0xff8a7051},
    courtSide={0xffe9deca,0xffc3b79e,0xff9b7a56},
    hall={0xffeee0c6,0xffcbb695,0xff926952},
    grain={0xffc7ae88,0xff9d805f,0xff876344},
    smith={0xffcec3ab,0xffae9d84,0xff695848},
    stall={0xffe1cab0,0xffb7a185,0xff906c53},
    landing={0xffd9c3a0,0xffb69e78,0xff836d4f},
}

local function floorAndSteps(world,model,b)
    local w,d=b.width/2,b.depth/2
    local floor=part(world,model,b,"interior_floor",0,0)
    floor.fixedOrder=-480
    flat(floor,-w,-d,w,d,b.plinth,0xffb4a489)
    for i=-w+.22,w-.12,.38 do floor.line({i,-d,b.plinth},{i,d,b.plinth},.23,0xff9a8b73) end
    local base=part(world,model,b,"plinth_steps",0,d)
    base.fixedOrder=-500
    local apronW=b.doorWidth/2+.37
    flat(base,-apronW,d,apronW,d+b.entryStand+.20,0,0xffc8bea6)
    box(base,-w,-d,w,d,0,b.plinth-.002,0xffb3a88e,0xffa49881,0xff908672)
    local half=b.doorWidth/2+.14
    for i=b.stepCount,1,-1 do
        local start=d+(i-1)*b.tread
        local level=b.plinth*(b.stepCount+1-i)/(b.stepCount+1)
        box(base,-half,start,half,start+b.tread,0,level,0xffc8bda3,0xffa5987d,0xff958871)
    end
end

local function facade(world,model,b,face)
    local p=face.point
    local x=face.span
    local front=face.id=="entry"
    local near=isNear(model,b,world.projection,face.u,face.v)
    local category=near and (front and "front_wall" or "side_wall_near") or "rear_wall"
    local surface=part(world,model,b,category,face.u,face.v)
    surface.facingFace=face.id
    local trim=part(world,model,b,"beams_columns",face.u,face.v)
    trim.bias=.0003
    local colors=palette[b.type]
    local tint=near and (face.id=="left" or face.id=="right") and colors[2] or colors[1]
    if not near then tint=colors[2] end
    local wood=colors[3]
    local low,high=b.plinth,b.eave
    local halfDoor=b.doorWidth/2
    if not b.open then
        if front then
            stripe(surface,p,-x,-halfDoor,low,high,tint)
            stripe(surface,p,halfDoor,x,low,high,tint)
            stripe(surface,p,-halfDoor,halfDoor,low+b.doorHeight,high,tint)
        else stripe(surface,p,-x,x,low,high,tint) end
    elseif not front and face.id~="rear" then
        stripe(surface,p,-x,-x+.075,low,high,wood)
        stripe(surface,p,x-.075,x,low,high,wood)
    end

    if front then
        local frame=part(world,model,b,"door_frame",face.u,face.v)
        frame.bias=.0006
        local z=low+b.doorHeight
        local t=b.frameWidth
        stripe(frame,p,-halfDoor-t,-halfDoor,low,z+t,wood)
        stripe(frame,p,halfDoor,halfDoor+t,low,z+t,wood)
        stripe(frame,p,-halfDoor-t,halfDoor+t,z,z+t,wood)
    end
    if b.open and face.id=="rear" then return end
    stripe(trim,p,-x,x,high-b.beamSize,high,wood)
    local posts=b.type=="hall" and {-x+.15,-x*.54,x*.54,x-.15} or {-x+.02,x-b.postWidth-.02}
    for _,o in ipairs(posts) do stripe(trim,p,o,o+b.postWidth,low,high,wood) end

    if b.open or (face.id=="rear" and b.type~="grain") then return end
    local mid=front and halfDoor+(x-halfDoor)*.54 or x*.51
    local z=b.windowSill
    local ww,wh=b.windowWidth,b.windowHeight
    for _,o in ipairs({-mid,mid}) do
        stripe(surface,p,o-ww/2-.025,o+ww/2+.025,z-.035,z+wh+.04,wood)
        stripe(surface,p,o-ww/2,o+ww/2,z,z+wh,0xff58554a)
        for i=1,3 do
            local a=o-ww/2+i*ww/4
            surface.line(p(a,z),p(a,z+wh),.40,0xffaf9778)
        end
        if b.type~="grain" then surface.line(p(o-ww/2,z+wh*.54),p(o+ww/2,z+wh*.54),.48,0xffb59e7b) end
    end
end

local function roofSections(world,model,b,w,d,eave,ridge,upper)
    local axis=b.ridgeAxis=="across"
    local x,y=axis and w or d,axis and d or w
    local o=b.overhang*(upper and .66 or 1)
    local worldW,worldD=model:dimensions(b)
    local _,cy=world.projection:gridToWorld(b.x,b.y)
    local minDepth=cy-math.abs(world.projection.yx)*(worldW/2+b.overhang)
        -math.abs(world.projection.yy)*(worldD/2+b.overhang)
    local tierDepth=minDepth+(upper and -.10 or .015)
    local a= -x-(b.joinLeft and 0 or o)
    local c= x+(b.joinRight and 0 or o)
    local function point(u,v,z) return axis and {u,v,z} or {v,u,z} end
    local function make(kind,u,v)
        local q=point(u,v)
        return part(world,model,b,kind,q[1],q[2])
    end
    for _,sign in ipairs({-1,1}) do
        local rim=sign*(y+o)
        local q=point(0,rim)
        local near=isNear(model,b,world.projection,q[1],q[2])
        local roof=make(near and "roof_near" or "roof_far",0,rim)
        roof.depth=tierDepth+(near and -.010 or .022)
        local color=near and 0xff565f58 or 0xff727c70
        if b.type=="smith" then color=near and 0xff615c54 or 0xff787569 end
        if b.type=="grain" then color=near and 0xff646b59 or 0xff858977 end
        local points={point(a,rim,eave),point(c,rim,eave),point(c,0,ridge),point(a,0,ridge)}
        roof.face(points,color)
        local detail=drawing(world.projection,function(u,v) return model:world(b,u,v) end)
        roof.node:addChild(detail.node,1)
        roof.details=detail.node
        for i=1,5 do
            local t=i/6
            detail.line(point(a,rim*(1-t),eave+(ridge-eave)*t),
                point(c,rim*(1-t),eave+(ridge-eave)*t),.37,near and 0xff69716a or 0xff828a7e)
        end
        for u=a+.15,c-.06,.24 do
            detail.line(point(u,rim,eave),point(u,0,ridge),.26,near and 0xff676e63 or 0xff81897d)
        end
        roof.line(point(a,0,ridge),point(c,0,ridge),.83,0xff4d574f)
        local edge=make("eaves_fascia",0,rim)
        edge.depth=roof.depth-.005
        edge.face({points[1],points[2],point(c,rim,eave-b.roofThickness),
            point(a,rim,eave-b.roofThickness)},0xff444b41)
        edge.line(point(a,rim,eave),point(c,rim,eave),.69,0xff4a5147)
    end
    for _,sign in ipairs({-1,1}) do
        if not ((sign<0 and b.joinLeft) or (sign>0 and b.joinRight)) then
            local g=make("gable",sign*x,0)
            g.depth=tierDepth+.045
            local c0=point(sign*x,0,ridge)
            g.face({point(sign*x,-y,eave),point(sign*x,y,eave),c0},palette[b.type][2])
            g.line(point(sign*x,-y,eave),c0,.60,0xff68685a)
            g.line(c0,point(sign*x,y,eave),.60,0xff68685a)
        end
    end
end

local function features(world,model,b)
    local w,d=b.width/2,b.depth/2
    if b.type=="hall" then
        roofSections(world,model,b,w,d,b.eave,b.eave+.59,false)
        roofSections(world,model,b,w*.76,d*.76,b.eave+.37,b.ridge,true)
        local porch=part(world,model,b,"beams_columns",0,d+.33)
        for _,slot in ipairs(model:porchColumns(b)) do
            box(porch,slot[1],slot[2],slot[3],slot[4],b.plinth,b.eave-.15,
                0xff9a7958,0xff7f593f,0xff674f3d)
        end
        local r=part(world,model,b,"eaves_fascia",0,d+.23)
        box(r,-w-.15,d+.04,w+.15,d+.26,b.eave-.31,b.eave-.16,
            0xff7a7a65,0xff494e43,0xff414b43)
    else
        roofSections(world,model,b,w,d,b.eave,b.ridge,false)
    end
    if b.type=="smith" then
        local stack=part(world,model,b,"roof_near",w*.50,-d*.18)
        box(stack,w*.45,-d*.38,w*.70,-d*.05,b.eave+.28,b.ridge+.23,
            0xffa1937f,0xff7e6b5c,0xff66564c)
        local bay=part(world,model,b,"beams_columns",-w*.71,d+.08)
        box(bay,-w+.10,d+.015,-w+.42,d+.12,0,.29,0xffa18c73,0xff7d6b59,0xff62564a)
    elseif b.type=="terrace" or b.type=="stall" then
        local cloth=part(world,model,b,"eaves_fascia",0,d+.20)
        local h=b.plinth+b.doorHeight+.09
        local length=b.doorWidth/2+.105
        local tint=b.id=="terrace-2" and 0xff8a9478 or 0xffac9272
        cloth.face({{-length,d,h+.10},{length,d,h+.10},
            {length+.05,d+.24,h},{-length-.05,d+.24,h}},tint)
    end
end

local function instrument(world,model,b)
    local p=drawing(world.projection,function(u,v) return model:world(b,u,v) end)
    local x,y,z=b.width/2,b.depth/2,b.plinth
    local d=b.doorWidth/2
    local function a(u,h) return {u,y,h} end
    stripe(p,a,-x,x,z,b.eave,0xff184ced)
    stripe(p,a,-d,d,z,z+b.doorHeight,0xffec1927)
    p.line(a(-x,b.eave),a(x,b.eave),.55,0xffed9118)
    if b.ridgeAxis=="across" then
        p.line({-x,0,b.ridge},{x,0,b.ridge},.57,0xff13d034)
    else
        p.line({0,-y,b.ridge},{0,y,b.ridge},.57,0xff13d034)
    end
    p.node.visible=false
    world.instrumentRoot:addChild(p.node)
    return p.node
end

local function levelMarks(world,model,b)
    local p=drawing(world.projection,function(u,v) return model:world(b,u,v) end)
    local x,y=b.width/2,b.depth/2+.04
    local function mark(u,z,color)
        p.line({u,y,0},{u,y,z},.74,color)
        p.line({u-.072,y,z},{u+.072,y,z},.68,color)
    end
    mark(-x-.18,b.eave,0xff81754c)
    mark(x+.18,b.ridge,0xff745b40)
    local d,z=b.doorWidth/2,b.plinth
    p.line({-d,y,z},{-d,y,z+b.doorHeight},.67,0xff97683b)
    p.line({d,y,z},{d,y,z+b.doorHeight},.67,0xff97683b)
    p.line({-d,y,z+b.doorHeight},{d,y,z+b.doorHeight},.67,0xff97683b)
    p.node.visible=false
    world.instrumentRoot:addChild(p.node)
    return p.node
end

local function building(world,model,b)
    world.byId[b.id]={}
    floorAndSteps(world,model,b)
    local x,y=b.width/2,b.depth/2
    for _,face in ipairs({
        {id="rear",u=0,v=-y,span=x,point=function(u,z) return {u,-y,z} end},
        {id="left",u=-x,v=0,span=y,point=function(v,z) return {-x,v,z} end},
        {id="right",u=x,v=0,span=y,point=function(v,z) return {x,v,z} end},
        {id="entry",u=0,v=y,span=x,point=function(u,z) return {u,y,z} end},
    }) do facade(world,model,b,face) end
    features(world,model,b)
    world.meters[b.id]=instrument(world,model,b)
    world.debugMeters[b.id]=levelMarks(world,model,b)
end

local function environment(world,model)
    local id=function(x,y) return x,y end
    local p=drawing(world.projection,id)
    local data=model.data
    local x0,y0,x1,y1=table.unpack(data.bounds)
    flat(p,x0-22,y0-17,x1+22,y1+20,0xffdad3bd)
    flat(p,x0-.53,data.bank.water,x1+.43,y1+.18,0xffd6cbb0)
    flat(p,x0-22,y0-17,x1+22,data.bank.water,0xff7d9d96)
    flat(p,x0-22,data.bank.water,x1+22,data.bank.water+.15,0xffadae9b)
    for i=0,12 do
        local x=x0+i*2.35
        p.line({x,data.bank.water-.32,0},{x+.67,data.bank.water-.35,0},.29,0xffaec0af)
    end
    local street=data.road
    local y=street.y
    local half=street.width/2
    flat(p,street.x0,y-half,street.x1,y+half,0xffccc4b2)
    for i=0,4 do
        local yy=y-half+i*street.width/4
        p.line({street.x0,yy,0},{street.x1,yy,0},.46,0xffa99e89)
        if i<4 then
            for j=0,49 do
                local x=street.x0+.15+j*.61+(i%2)*.27
                if x<street.x1 then p.line({x,yy,0},{x+.027,yy+street.width/4,0},.34,0xffb6ab96) end
            end
        end
    end
    flat(p,street.x0,data.bank.y-data.bank.width/2,street.x1,data.bank.y+data.bank.width/2,0xffbfb79c)
    flat(p,1.30,-5.36,5.76,-4.61,0xffc7bc9e)
    for i=0,8 do
        local x=1.43+i*.51
        p.line({x,-5.31,0},{x+.03,-4.65,0},.31,0xffaaa082)
    end
    flat(p,-13.65,data.bank.y,-12.63,y-half,0xffc5b9a0)
    flat(p,-1.75,data.bank.y,-.70,-.74,0xffc5b99c)
    local c=data.court
    local a,b,r,t=table.unpack(c.bounds)
    flat(p,c.gateX-c.alleyWidth/2,y+half,c.gateX+c.alleyWidth/2,b,0xffc3b79d)
    flat(p,a,b,r,t,0xffcabb9e)
    flat(p,-2.30,b,1.70,t-.28,0xffd6cbb3)
    for i=0,10 do
        local j=b+.15+i*.47
        p.line({-2.28,j},{1.69,j},.31,0xffb2a58a)
        for k=0,6 do
            local x=-2.18+k*.59+(i%2)*.23
            p.line({x,j},{x,j+.43},.28,0xffb9ac94)
        end
    end
    local hx,hy,hr,hb=table.unpack(data.hallCourt)
    flat(p,hx,hy,hr,hb,0,0xffc6b99b)
    flat(p,11.95,y+half,13.58,8.26,0xffc2b698)
    for _,s in ipairs({{-12.94,3.46},{-6.71,5.45},{4.50,6.54},{-7.9,-6.01},
        {-9.64,-5.9},{13.56,-7.01},{5.42,-6.7},{2.94,8.12},{-12.86,-4.73},{15.02,3.1}}) do
        local x,z=s[1],s[2]
        p.face({{x-.54,z},{x-.18,z-.34},{x+.45,z-.39},{x+.67,z-.02},{x+.36,z+.36},{x-.29,z+.33}},0xffbfc4a4)
        for k=-2,2 do p.line({x+k*.12,z},{x+k*.12+.033,z+.04,.115},.45,0xff87936d) end
    end
    world.ground:addChild(p.node)

    local function object(id,x,y,kind)
        local b={id=id,x=x,y=y,facing="south"}
        world.byId[id]={}
        return function(category) return part(world,model,b,category,0,0) end
    end
    for i,r in ipairs(model.boundaries) do
        local x0,y0,x1,y1=table.unpack(r)
        local dx,dy=x1-x0,y1-y0
        local n=math.ceil(math.max(dx,dy)/.43)
        for j=1,n do
            local l,k=(j-1)/n,j/n
            local xa,xb,ya,yb=x0,x1,y0,y1
            if dx>dy then xa,xb=x0+dx*l,x0+dx*k else ya,yb=y0+dy*l,y0+dy*k end
            local create=object("wall-"..i.."-"..j,(xa+xb)/2,(ya+yb)/2)
            local wall=create("front_wall")
            local hw,hd=(xb-xa)/2,(yb-ya)/2
            box(wall,-hw,-hd,hw,hd,0,.56,0xffa59d86,0xffe1d7bc,0xffbcb091)
            box(wall,-hw,-hd,hw,hd,.54,.60,0xff73796b,0xff61685b,0xff51594e)
        end
    end
    local build=object("court-gate",c.gateX,b+.09)
    local hw=c.gateWidth/2
    for _,sign in ipairs({-1,1}) do
        local beam=build("beams_columns")
        local x=sign*(hw+.055)
        box(beam,x-.055,-.10,x+.055,.13,0,1.78,0xffab8d6a,0xff816047,0xff725441)
    end
    local eave=build("eaves_fascia")
    box(eave,-hw-.16,-.19,hw+.16,.23,1.59,1.79,0xff6d7669,0xff545e4f,0xff495448)

    for _,t in ipairs(data.trees) do
        local create=object(t.id,t.x,t.y)
        local trunk=create("tree_trunk")
        box(trunk,-.079,-.077,.08,.08,0,1.23,0xff836f52,0xff715d46,0xff655340)
        local crown=create("canopy")
        for i,v in ipairs({{-.27,-.06,1.22},{.19,-.12,1.25},{-.20,.08,1.46},{.18,.14,1.50},{-.02,.03,1.73}}) do
            local x,y,z=table.unpack(v)
            box(crown,x-.32,y-.21,x+.32,y+.21,z,z+.30,
                i%2==0 and 0xffa1a98b or 0xff958f70,0xff7d8c6b,0xff697a5e)
        end
    end
end

function View.build(projection,model,terrain,depth,instruments)
    local world={projection=projection,ground=terrain,depth=depth,
        instrumentRoot=instruments,parts={},byId={},meters={},debugMeters={}}
    function world:register(mesh)
        local i=#self.parts+1
        self.parts[i],mesh.id=mesh,i
        self.depth:addChild(mesh.node,0)
    end
    environment(world,model)
    for _,b in ipairs(model.buildings) do building(world,model,b) end
    function world:setBuildingVisible(id,enabled)
        for _,p in ipairs(self.byId[id]) do p.node.visible=enabled end
    end
    return world
end

return View
