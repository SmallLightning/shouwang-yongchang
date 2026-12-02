-- Ground transforms, dimensioned pieces and collision use the same H coordinates.
local Model = {}
Model.__index = Model

-- Local +v points out of the entrance. Each transform has determinant +1.
local matrices = {
    south={1,0,0,1}, east={0,1,-1,0}, north={-1,0,0,-1}, west={0,-1,1,0},
}

function Model:world(building,u,v)
    local r=matrices[building.facing]
    return building.x+r[1]*u+r[2]*v,building.y+r[3]*u+r[4]*v
end

function Model:localPoint(building,x,y)
    local r=matrices[building.facing]
    x,y=x-building.x,y-building.y
    return r[1]*x+r[3]*y,r[2]*x+r[4]*y
end

function Model:dimensions(building)
    local rotated=building.facing=="east" or building.facing=="west"
    if rotated then return building.depth,building.width end
    return building.width,building.depth
end

function Model:opening(building)
    return building.doorWidth/2,building.depth/2,building.plinth,building.doorHeight
end

function Model:apron(building)
    local _,front=self:opening(building)
    return front+(building.courtyard and 1.6 or .78)
end

function Model:parts(building)
    local x,y=building.width/2,building.depth/2
    local door=self:opening(building)
    local t=.10
    return {
        {id="rear", -x,-y,x,-y+t},
        {id="left", -x,-y+t,-x+t,y-t},
        {id="right", x-t,-y+t,x,y-t},
        {id="door-left", -x,y-t,-door,y},
        {id="door-right", door,y-t,x,y},
    }
end

function Model:surface(building,u,v)
    local d,front=self:opening(building)
    local tread=building.courtyard and .24 or .19
    if math.abs(u)<=d+.14 and v>=front and v<=front+3*tread then
        local step=math.min(3,math.ceil((v-front)/tread))
        return building.plinth*(4-math.max(1,step))/4
    end
    if math.abs(u)<=building.width/2 and math.abs(v)<=front then return building.plinth end
    return 0
end

function Model:elevation(x,y)
    for _,b in ipairs(self.buildings) do
        local u,v=self:localPoint(b,x,y)
        local z=self:surface(b,u,v)
        if z>0 then return z end
    end
    return 0
end

local function overlaps(u,v,box,r)
    local x=u-math.max(box[1],math.min(box[3],u))
    local y=v-math.max(box[2],math.min(box[4],v))
    return x*x+y*y<r*r
end

function Model:clear(x,y)
    local b,r=self.data.bounds,self.data.actor.radius
    if x<b[1]+r or x>b[3]-r or y<b[2]+r or y>b[4]-r then return false end
    for _,building in ipairs(self.buildings) do
        local u,v=self:localPoint(building,x,y)
        for _,piece in ipairs(building.walls) do
            if overlaps(u,v,piece,r) then return false end
        end
    end
    return true
end

function Model:move(dx,dy,dt)
    local distance=math.sqrt(dx*dx+dy*dy)
    if distance==0 then return end
    local speed=self.data.actor.speed*math.min(.15,dt)/distance
    local n=math.max(1,math.ceil(distance*speed/.035))
    local sx,sy=dx*speed/n,dy*speed/n
    local function advance(x,y)
        if self:clear(x,y) then
            local z=self:elevation(x,y)
            if math.abs(z-self.z)<=self.data.actor.stepHeight+.000001 then
                self.x,self.y,self.z=x,y,z
            end
        end
    end
    for _=1,n do
        advance(self.x+sx,self.y)
        advance(self.x,self.y+sy)
    end
end

function Model:set(index,facing,ridgeAxis)
    ridgeAxis=ridgeAxis or self.ridgeAxis or self.data.houses[2].ridgeAxis
    assert(ridgeAxis=="across" or ridgeAxis=="depth","Unexpected ridge axis")
    local preset=assert(self.data.presets[index])
    assert(matrices[facing],"Unexpected facing")
    local old=self.buildings
    local buildings={}
    for i,spec in ipairs(self.data.houses) do
        local b={}
        for key,value in pairs(spec) do b[key]=value end
        if not b.eave then for k,v in pairs(preset) do if k~="id" then b[k]=v end end end
        if i==2 then b.facing,b.ridgeAxis=facing,ridgeAxis end
        b.walls=self:parts(b)
        buildings[i]=b
    end
    self.buildings=buildings
    if not self:clear(self.x,self.y) then self.buildings=old; return false end
    self.index,self.facing,self.ridgeAxis=index,facing,ridgeAxis
    self.z=self:elevation(self.x,self.y)
    return true
end

function Model:reset(x,y)
    assert(self:clear(x,y),"Blocked fixture position")
    self.x,self.y,self.z=x,y,self:elevation(x,y)
end

function Model.new(data)
    local self=setmetatable({data=data,x=data.spawn[1],y=data.spawn[2]},Model)
    assert(self:set(2,data.houses[2].facing))
    return self
end

return Model
