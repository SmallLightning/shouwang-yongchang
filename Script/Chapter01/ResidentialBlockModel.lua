local Base=require("Script.Chapter01.BuildingScaleModel")
local Block={}
Block.__index=Block
setmetatable(Block,{__index=Base})

local function sqDistanceToSegment(x,y,a,b)
    local dx,dy=b[1]-a[1],b[2]-a[2]
    local t=((x-a[1])*dx+(y-a[2])*dy)/(dx*dx+dy*dy)
    t=math.max(0,math.min(1,t))
    return (x-a[1]-t*dx)^2+(y-a[2]-t*dy)^2
end

local function withinRadius(x,y,box,radius)
    local dx=math.max(box[1]-x,0,x-box[3])
    local dy=math.max(box[2]-y,0,y-box[4])
    return dx*dx+dy*dy<radius*radius
end

function Block:waterBlocks(x,y,radius)
    local shore=self.data.shore
    for i=1,#shore-1 do
        local a,b=shore[i],shore[i+1]
        if x>=a[1] and x<=b[1] then
            local edge=a[2]+(b[2]-a[2])*(x-a[1])/(b[1]-a[1])
            if y<=edge then return true end
        end
        if radius>0 and sqDistanceToSegment(x,y,a,b)<radius*radius then return true end
    end
    return false
end

function Block:clear(x,y)
    if not Base.clear(self,x,y) then return false end
    local radius=self.data.actor.radius
    if self:waterBlocks(x,y,radius) then return false end
    for _,wall in ipairs(self.fixedWalls) do
        if withinRadius(x,y,wall,radius) then return false end
    end
    for _,prop in ipairs(self.data.props) do
        if (x-prop.x)^2+(y-prop.y)^2<(prop.r+radius)^2 then return false end
    end
    return true
end

function Block:doorPoint(b,offset)
    return self:world(b,0,b.depth/2+(offset or 0))
end

function Block.new(data)
    local self=setmetatable({data=data,buildings={},byId={}},Block)
    for index,spec in ipairs(data.houses) do
        local b={}
        for key,value in pairs(spec) do b[key]=value end
        b.walls=self:parts(b)
        local w,d=self:dimensions(b)
        b.footprint={b.x-w/2,b.y-d/2,b.x+w/2,b.y+d/2}
        b.doorAnchor={self:doorPoint(b)}
        b.groupId=b.group
        b.collisionShape="oriented-shell-with-door"
        self.buildings[index],self.byId[b.id]=b,b
    end
    local c=data.court
    local x0,y0,x1,y1=table.unpack(c.bounds)
    local gx,gy=table.unpack(c.gate)
    local half,t=c.gateWidth/2,c.wall
    self.fixedWalls={{x0,y0,gx-half,gy+t},{gx+half,y0,x1,gy+t},
        {x0,y0+t,x0+t,y1},{x1-t,y0+t,x1,y1},{x0+t,y1-t,x1-t,y1}}
    self:reset(table.unpack(data.spawn))
    return self
end

return Block
