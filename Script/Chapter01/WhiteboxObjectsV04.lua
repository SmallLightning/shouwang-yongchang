-- Keep the R1 projection. Lift the eave cap out of the solid wall drawing.
local Dora = require("Dora")
local Original = require("Script.Chapter01.WhiteboxObjectsV02")
local R1 = require("Script.Chapter01.WhiteboxObjectsV03")
local Occlusion = require("Script.Chapter01.LocalOcclusion")
local Vec, Color = Dora.Vec2, Dora.Color
local Objects = {}

local function painter(projection, x, y)
    local node = Dora.DrawNode()
    local shape = Occlusion.shape()
    local anchor = Vec(projection:gridToWorld(x,y))
    local function point(u,v,z)
        local sx,sy = projection:gridToWorld(x+u,y+v,z)
        return Vec(sx-anchor.x,sy-anchor.y)
    end
    local function poly(vertices,fill,border,tint)
        local screen={}
        for i,p in ipairs(vertices) do screen[i]=point(p[1],p[2],p[3]) end
        node:drawPolygon(screen,Color(fill),border or 0,Color(tint or fill))
        if (fill >> 24)>=192 then shape:add(screen) end
    end
    local function line(a,b,width,tint)
        node:drawSegment(point(a[1],a[2],a[3]),point(b[1],b[2],b[3]),width,Color(tint))
    end
    local function oval(x0,y0,z,rx,ry,tint)
        node:drawEllipse(point(x0,y0,z),rx,ry,Color(tint))
    end
    return {node=node,anchor=anchor,poly=poly,line=line,oval=oval,shape=shape}
end

local function box(p,x,y,w,d,z,h,front,side,top,cap)
    p.poly({{x,y+d,z},{x+w,y+d,z},{x+w,y+d,z+h},{x,y+d,z+h}},front)
    p.poly({{x+w,y,z},{x+w,y+d,z},{x+w,y+d,z+h},{x+w,y,z+h}},side)
    local cover=cap or p
    cover.poly({{x,y,z+h},{x+w,y,z+h},{x+w,y+d,z+h},{x,y+d,z+h}},top)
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

local function roof(p,x0,x1,y0,y1,h,rise,front,back,edge,tiles)
    local ym=(y0+y1)/2
    p.poly({{x1,y0,h},{x1,y1,h},{x1,ym,h+rise}},0xffa69d8b,.26,edge)
    p.poly({{x0,y0,h},{x1,y0,h},{x1,ym,h+rise},{x0,ym,h+rise}},back)
    p.poly({{x0,y1,h},{x1,y1,h},{x1,ym,h+rise},{x0,ym,h+rise}},front)
    for _,side in ipairs({y0,y1}) do
        if tiles then
            for i=1,3 do
                local f=i*.235
                p.line({x0,side+(ym-side)*f,h+rise*f},{x1,side+(ym-side)*f,h+rise*f},
                    .37, side==y1 and 0xff5f635a or 0xff777b70)
            end
            for x=x0+.21,x1-.12,.34 do
                p.line({x,side,h},{x+.035,ym,h+rise},.26,0xff77796e)
            end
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

local function place(layers,block,base,upper,cap,trim,cutaway)
    local root=Dora.Node()
    root:addChild(base.node,0,"opaque-base")
    root:addChild(cap.node,1,"eave-cap")
    root:addChild(trim.node,2,"opaque-trim")
    root:addChild(upper.node,3,"roof-surface")
    cutaway.node.visible=false
    root:addChild(cutaway.node,4,"cutaway-roof")
    layers:place(block.id,root,base.anchor,"base")
    for _,polygon in ipairs(trim.shape.polygons) do base.shape:add(polygon) end
    return {id=block.id,point=block.max,kind="roof",root=root,base=base.node,trim=trim.node,
        upper=upper.node,cap=cap.node,cutaway=cutaway.node,baseShape=base.shape,upperShape=upper.shape,capShape=cap.shape}
end

function Objects.building(layers,projection,block)
    if block.kind=="cargo" then
        Original.building(layers,projection,block)
        return
    end
    if block.kind=="stall" then return R1.building(layers,projection,block) end
    local right,bottom=block.max[1],block.max[2]
    local base,upper=painter(projection,right,bottom),painter(projection,right,bottom)
    local cap,trim=painter(projection,right,bottom),painter(projection,right,bottom)
    local x,y=block.min[1]-right,block.min[2]-bottom
    local w,d,h=-x,-y,block.height
    local kind=block.kind
    local index=tonumber(block.id:match("_(%d+)$"))
    local mid=x+w*.52
    base.oval(x+w*.39,-d*.24,.0,w*5.8,d*2.8,0x2f57523c)
    local p=trim
    local colors=wall[kind]
    local raised=kind=="granary" and .45 or .20
    local eave=h*.86
    if kind=="hall" then eave=h*.90 end
    box(base,x,y,w,d,0,raised,0xffa69b83,0xff8b816c,0xffb9ac92)
    box(base,x+.075,y+.07,w-.15,d-.14,raised,eave-raised,colors[1],colors[2],colors[2],cap)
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
    if kind=="hall" then panel(p,mid-.44,wallY,h*.68,.88,.18,0xff9b805c) end
    local function paintRoof(target,tiles)
        if kind=="hall" then
            roof(target,x,0,y,0,eave-.27,.37,roofFront,roofBack,0xff474b43,tiles)
            roof(target,x+.18,-.18,y+.21,-.21,eave+.02,1.45,roofFront,roofBack,0xff454c44,tiles)
        else
            roof(target,x,0,y,0,eave,h*.38,roofFront,roofBack,0xff4b4d44,tiles)
        end
        if kind=="smith" then
            box(target,x+.25,y+.25,.38,.40,eave,.90,0xffa17963,0xff886651,0xff60524a)
            box(target,x+.20,y+.20,.47,.50,eave+.88,.14,0xff8e6b56,0xff725642,0xff51483f)
        end
    end
    local cutaway=painter(projection,right,bottom)
    paintRoof(upper,true)
    paintRoof(cutaway,false)
    return place(layers,block,base,upper,cap,trim,cutaway)
end

Objects.decor=R1.decor

return Objects
