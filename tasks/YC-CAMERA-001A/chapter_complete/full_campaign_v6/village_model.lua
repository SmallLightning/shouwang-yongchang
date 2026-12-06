local Scale=require("Script.Chapter01.BuildingScaleModel")
local Family=require("Script.Chapter01.BuildingFamilyModelV02")
local arch=require("StoneArch")
local westBridge=require("WestBridge")
local layout=require("LayoutR02Data")
local Model={}
Model.__index=Model
setmetatable(Model,{__index=Family})

local function length(x,y)
    return math.sqrt(x*x+y*y)
end

local function segment(x,y,a,b)
    local dx,dy=b[1]-a[1],b[2]-a[2]
    local l=dx*dx+dy*dy
    local t=l==0 and 0 or math.max(0,math.min(1,((x-a[1])*dx+(y-a[2])*dy)/l))
    local u,v=x-(a[1]+t*dx),y-(a[2]+t*dy)
    return u*u+v*v,t
end

local function hitsRing(ring,x,y,r)
    local inside=false
    local a=ring[#ring]
    for _,b in ipairs(ring) do
        if r>0 and segment(x,y,a,b)<r*r then return true,true end
        if (a[2]>y)~=(b[2]>y) and x<(b[1]-a[1])*(y-a[2])/(b[2]-a[2])+a[1] then
            inside=not inside
        end
        a=b
    end
    return inside,false
end

local function hits(poly,x,y,r)
    local inside,border=hitsRing(poly[1],x,y,r)
    if border or not inside then return inside end
    for i=2,#poly do
        local hole,touch=hitsRing(poly[i],x,y,r)
        if touch then return true end
        if hole then return false end
    end
    return true
end

local cellSize=8
local empty={}

local function addToCells(cells,item,x0,y0,x1,y1)
    for ix=math.floor(x0/cellSize),math.floor(x1/cellSize) do
        local column=cells[ix]
        if not column then column={};cells[ix]=column end
        for iy=math.floor(y0/cellSize),math.floor(y1/cellSize) do
            local cell=column[iy]
            if not cell then cell={};column[iy]=cell end
            cell[#cell+1]=item
        end
    end
end

local function indexed(polygons)
    local cells={}
    for _,points in ipairs(polygons) do
        local x0,y0,x1,y1=math.huge,math.huge,-math.huge,-math.huge
        for _,p in ipairs(points[1]) do
            x0,y0,x1,y1=math.min(x0,p[1]),math.min(y0,p[2]),math.max(x1,p[1]),math.max(y1,p[2])
        end
        addToCells(cells,{poly=points,x0=x0,y0=y0,x1=x1,y1=y1},x0,y0,x1,y1)
    end
    return cells
end

local function overlaps(cells,x,y,r)
    local x0,y0,x1,y1=x-r,y-r,x+r,y+r
    for ix=math.floor(x0/cellSize),math.floor(x1/cellSize) do
        local column=cells[ix]
        if column then
            for iy=math.floor(y0/cellSize),math.floor(y1/cellSize) do
                for _,box in ipairs(column[iy] or empty) do
                    if x1>=box.x0 and x0<=box.x1 and y1>=box.y0 and y0<=box.y1 and hits(box.poly,x,y,r) then
                        return true
                    end
                end
            end
        end
    end
    return false
end

function Model.new(data,actor)
    local self=setmetatable({
        source=data,x=data.start[1],y=data.start[2],z=0,
        buildings={},buildingCells={},byId={},boundaries={},fixed=indexed(data.solid),stages={},
        state=1556,bridges={},cargoPartner=nil,data={
            actor={radius=actor.radius,height=actor.height,speed=actor.speed,stepHeight=actor.stepHeight},
            bounds={0,0,data.size[1],data.size[2]},trees={},court={bounds={0,0,.2,.2},gateX=.1,gateWidth=.1,alleyWidth=.1},
            road={x0=0,x1=.2,y=0,width=.1},bank={y=0,water=0,width=.1},hallCourt={0,0,.2,.2}
        }
    },Model)
    local cuts={}
    for _,ring in ipairs(layout.cuts) do cuts[#cuts+1]={ring} end
    self.layoutCuts=indexed(cuts)
    for stage,list in pairs(data.phaseShapes) do self.stages[tonumber(stage)]=indexed(list) end
    for _,site in ipairs(data.buildings) do
        local b={}
        for k,v in pairs(site.profile) do b[k]=v end
        b.x,b.y=table.unpack(site.center)
        b.id,b.group,b.family,b.type,b.facing,b.ridgeAxis,b.access=
            site.id,site.group,site.family,site.kind,site.facing,site.ridgeAxis,site.access
        if b.type=="terrace" then
            b.joinLeft=b.id~="market-row-01"
            b.joinRight=b.id~="market-row-03"
        end
        if b.family=="house" then b.windowWidth,b.windowHeight=.54,.52 end
        -- Use a conservative envelope for elevation, headroom, and facade fading.
        local range=math.max(7,b.width+b.depth,math.max(b.width,b.depth)/2+5)
        addToCells(self.buildingCells,b,b.x-range,b.y-range,b.x+range,b.y+range)
        self.buildings[#self.buildings+1],self.byId[b.id]=b,b
    end
    for _,bridge in ipairs(data.bridges) do
        local lengths,total={},0
        for i=2,#bridge.line do
            local a,b=bridge.line[i-1],bridge.line[i]
            local distance=length(b[1]-a[1],b[2]-a[2])
            lengths[i]=distance
            total=total+distance
        end
        self.bridges[#self.bridges+1]={id=bridge.id,total=total,segments=lengths,line=bridge.line,
            polygons=indexed(bridge.rings),width=bridge.width}
    end
    self.z=self:elevation(self.x,self.y)
    assert(self:clear(self.x,self.y),"Spawn collides")
    return self
end

function Model:trimmedAt(x,z,r)
    return overlaps(self.layoutCuts,x,z,r or self.data.actor.radius)
end

function Model:reason(x,y,r,ignoreNewBoundary)
    local b=self.data.bounds
    if x-r<b[1] or y-r<b[2] or x+r>b[3] or y+r>b[4] then return "edge" end
    if not ignoreNewBoundary and self:trimmedAt(x,y,r) then return "layout-edge" end
    if self.partner and length(x-self.partner[1],y-self.partner[2])<r+.27 then return "adult" end
    if overlaps(self.fixed,x,y,r) then return "building" end
    if not self.waterStride and overlaps(self.stages[1556],x,y,r) then return "water" end
    if self.state~=1556 and overlaps(self.stages[self.state],x,y,r) then return "planning" end
    return nil
end

function Model:waterAt(x,y) return overlaps(self.stages[1556],x,y,0) end
function Model:clear(x,y)
    return not self:reason(x,y,self.data.actor.radius)
end

function Model:bridgeHeight(x,y)
    for _,bridge in ipairs(self.bridges) do
        if overlaps(bridge.polygons,x,y,0) then
            if bridge.id=="main_bridge" then return arch.deck(arch.localPoint(x,y)),bridge.id end
            local best,total,at=math.huge,0,0
            for i=2,#bridge.line do
                local d,t=segment(x,y,bridge.line[i-1],bridge.line[i])
                if d<best then best,at=d,total+t*bridge.segments[i] end
                total=total+bridge.segments[i]
            end
            if bridge.id=="second_bridge" then
                local measured=westBridge.localPoint(x,y)
                return westBridge.tread(measured),bridge.id,westBridge.deck(at,bridge.total)
            end
            return .16*math.min(1,at/2,(bridge.total-at)/2),bridge.id
        end
    end
    return 0
end

function Model:buildingCandidates(x,y)
    local column=self.buildingCells[math.floor(x/cellSize)]
    return column and column[math.floor(y/cellSize)] or empty
end

function Model:elevation(x,y,currentZ)
    for _,b in ipairs(self:buildingCandidates(x,y)) do
        if math.abs(x-b.x)<7 and math.abs(y-b.y)<7 then
            local u,v=self:localPoint(b,x,y)
            local z=self:surface(b,u,v)
            if z>0 then return z end
        end
    end
    local bh=self:bridgeHeight(x,y)
    if bh>.72 then
        local refZ=currentZ
        if refZ==nil and self.x and self.y and (x-self.x)^2+(y-self.y)^2<1.2^2 then refZ=self.z end
        if refZ~=nil and refZ<.45 then return 0 end
    end
    return bh
end

function Model:zone()
    for _,z in ipairs(self.source.zones) do
        for _,p in ipairs(z.rings) do
            if hits(p,self.x,self.y,0) then return z end
        end
    end
end

Model.move=Scale.move
Model.reset=Scale.reset
return Model
