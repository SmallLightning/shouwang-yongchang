local Base=require("Script.Chapter01.BuildingScaleModel")
local Model={}
Model.__index=Model
setmetatable(Model,{__index=Base})

local forward={south={0,1},east={1,0},north={0,-1},west={-1,0}}
local function copyProfile(profile,site)
    local b={}
    for k,v in pairs(profile) do b[k]=v end
    for k,v in pairs(site) do b[k]=v end
    return b
end

function Model:porchColumns(b)
    local positions={}
    local w,d=b.width/2,b.depth/2
    for _,u in ipairs({-w*.78,-w*.44,w*.44,w*.78}) do
        positions[#positions+1]={u-.047,d+.12,u+.047,d+.18}
    end
    return positions
end

function Model:parts(b)
    local x,y,t,door=b.width/2,b.depth/2,b.wallThickness,b.doorWidth/2
    if b.open then
        local p=b.postWidth
        return {{-x,-y,-x+p,-y+p},{x-p,-y,x,-y+p},
            {-door-p,y-p,-door,y},{door,y-p,door+p,y}}
    end
    local walls={{-x,-y,x,-y+t},{-x,-y+t,-x+t,y},{x-t,-y+t,x,y},
        {-x+t,y-t,-door,y},{door,y-t,x-t,y}}
    if b.type=="hall" then
        for _,post in ipairs(self:porchColumns(b)) do walls[#walls+1]=post end
    elseif b.type=="smith" then
        walls[#walls+1]={-x+.10,y+.015,-x+.42,y+.12}
    end
    return walls
end

function Model:entry(b,offset,u)
    return self:world(b,u or 0,b.depth/2+(offset or 0))
end

function Model:surface(b,u,v)
    local front=b.depth/2
    if math.abs(u)<=b.doorWidth/2+.14 and v>=front and v<=front+b.tread*b.stepCount then
        local i=math.max(1,math.min(b.stepCount,math.ceil((v-front)/b.tread)))
        return b.plinth*(b.stepCount+1-i)/(b.stepCount+1)
    end
    if math.abs(u)<=b.width/2 and math.abs(v)<=front then return b.plinth end
    return 0
end

local function overlaps(x,y,box,r)
    local dx=math.max(box[1]-x,0,x-box[3])
    local dy=math.max(box[2]-y,0,y-box[4])
    return dx*dx+dy*dy<r*r
end

function Model:clear(x,y)
    local r=self.data.actor.radius
    if y<self.data.bank.water+r or not Base.clear(self,x,y) then return false end
    for _,wall in ipairs(self.boundaries) do
        if overlaps(x,y,wall,r) then return false end
    end
    for _,t in ipairs(self.data.trees) do
        if (x-t.x)^2+(y-t.y)^2<(r+t.r)^2 then return false end
    end
    return true
end

function Model:closest(x,y)
    local result,dist
    for _,b in ipairs(self.buildings) do
        local dx,dy=x-b.x,y-b.y
        local delta=dx*dx+dy*dy
        if not dist or delta<dist then result,dist=b,delta end
    end
    return result
end

function Model:set(tier,hallTier,facing,ridge)
    assert(tier>=1 and tier<=3 and (hallTier==1 or hallTier==2) and forward[facing])
    assert(ridge=="across" or ridge=="depth")
    local buildings,byId={},{}
    local function add(b)
        local w,d=self:dimensions(b)
        b.footprint={b.x-w/2,b.y-d/2,b.x+w/2,b.y+d/2}
        b.doorAnchor={self:entry(b)}
        b.entranceAnchor={self:entry(b,b.entryStand)}
        b.footZ=b.plinth
        b.walls=self:parts(b)
        buildings[#buildings+1],byId[b.id]=b,b
    end
    for _,site in ipairs(self.data.sites) do
        local configs=self.data.profiles[site.type]
        local pick=site.fixedTier or (site.type=="hall" and hallTier or math.min(#configs,tier))
        local b=copyProfile(configs[pick],site)
        b.tier=pick
        if site.id=="turn" then b.facing,b.ridgeAxis=facing,ridge end
        local f=forward[b.facing]
        if site.center then b.x,b.y=table.unpack(site.center)
        else b.x,b.y=site.door[1]-f[1]*b.depth/2,site.door[2]-f[2]*b.depth/2 end
        if site.id=="terrace" then
            for i=-1,1 do
                local unit=copyProfile(b,{id="terrace-"..(i+2),x=b.x+i*b.width,joinLeft=i>-1,joinRight=i<1})
                add(unit)
            end
        else add(b) end
    end
    local prevBuildings,prevById=self.buildings,self.byId
    self.buildings,self.byId=buildings,byId
    if not self:clear(self.x,self.y) then
        self.buildings,self.byId=prevBuildings,prevById
        return false
    end
    self.tier,self.hallTier,self.facing,self.ridgeAxis=tier,hallTier,facing,ridge
    self.z=self:elevation(self.x,self.y)
    return true
end

function Model.new(data)
    local x0,y0,x1,y1=table.unpack(data.court.bounds)
    local g,half,t=data.court.gateX,data.court.gateWidth/2,data.court.wall
    local self=setmetatable({
        data=data,x=data.spawn[1],y=data.spawn[2],buildings={},
        boundaries={{x0,y0,g-half,y0+t},{g+half,y0,x1,y0+t},
            {x0,y0+t,x0+t,y1},{x1-t,y0+t,x1,y1},{x0+t,y1-t,x1-t,y1}},
    },Model)
    assert(self:set(2,1,"east","across"))
    return self
end

return Model
