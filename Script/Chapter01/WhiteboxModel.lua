-- YC-004A logical movement and geometry. No rendering or engine state.
local Model = {}
Model.__index = Model
local abs, sqrt, ceil = math.abs, math.sqrt, math.ceil
local RADIUS, SPEED, STEP = .29, 10, .11
local DIAGONAL = RADIUS / math.sqrt(2)
local probes = {{0,0},{RADIUS,0},{-RADIUS,0},{0,RADIUS},{0,-RADIUS},
    {DIAGONAL,DIAGONAL},{-DIAGONAL,DIAGONAL},{DIAGONAL,-DIAGONAL},{-DIAGONAL,-DIAGONAL}}

local function inside(poly,x,y)
    local hit = false
    local prev = poly[#poly]
    for _, point in ipairs(poly) do
        local y0,y1 = prev[2],point[2]
        if (y0>y) ~= (y1>y) and x < prev[1]+(point[1]-prev[1])*(y-y0)/(y1-y0) then
            hit = not hit
        end
        prev = point
    end
    return hit
end

-- The source ribbon can have hundreds of edges. Each integer Y band keeps only
-- edges capable of crossing a horizontal ray in that band.
local function prepareWater(poly)
    local bands = {}
    local prev = poly[#poly]
    for _, p in ipairs(poly) do
        if p[2] ~= prev[2] then
            for row=math.floor(math.min(prev[2],p[2])),math.floor(math.max(prev[2],p[2])) do
                local list = bands[row] or {}
                bands[row] = list
                list[#list+1] = {prev,p}
            end
        end
        prev = p
    end
    return bands
end

local function bridge(road)
    local segments, total = {}, 0
    for i=1,#road.points-1 do
        local a,b = road.points[i],road.points[i+1]
        local dx,dy = b[1]-a[1],b[2]-a[2]
        local length = sqrt(dx*dx+dy*dy)
        segments[i] = {a=a, x=dx, y=dy, length=length, before=total}
        total = total+length
    end
    return {id=road.id, half=road.width/2, height=road.id=="main_bridge" and .62 or .25,
        segments=segments, total=total}
end

local function closest(deck,x,y)
    local dist, along = math.huge,0
    for _, s in ipairs(deck.segments) do
        local px,py = x-s.a[1],y-s.a[2]
        local t = math.min(1,math.max(0,(px*s.x+py*s.y)/(s.length*s.length)))
        local ex,ey = px-t*s.x,py-t*s.y
        local d2 = ex*ex+ey*ey
        if d2 < dist then dist,along = d2,s.before+t*s.length end
    end
    return dist,along/deck.total
end

function Model.new(data)
    local self = setmetatable({data=data, roads={}, decks={}, bands=prepareWater(data.water)},Model)
    for _, road in ipairs(data.roads) do
        self.roads[road.id] = road
        if road.id=="main_bridge" or road.id=="second_bridge" then
            self.decks[#self.decks+1] = bridge(road)
        end
    end
    self:reset(data.spawn)
    return self
end

function Model:isWater(x,y)
    local hit = false
    for _, edge in ipairs(self.bands[math.floor(y)] or {}) do
        local a,b = edge[1],edge[2]
        if (a[2]>y) ~= (b[2]>y) and x < a[1]+(b[1]-a[1])*(y-a[2])/(b[2]-a[2]) then
            hit = not hit
        end
    end
    return hit
end

function Model:bridgeAt(x,y)
    for _, deck in ipairs(self.decks) do
        local distance, t = closest(deck,x,y)
        if distance <= deck.half*deck.half then
            return deck.id, math.sin(math.pi*t)*deck.height
        end
    end
    return nil,0
end

function Model:walkable(x,y)
    local lo,hi = self.data.terrain[1],self.data.terrain[3]
    if x-RADIUS < lo[1] or x+RADIUS > hi[1] or y-RADIUS < lo[2] or y+RADIUS > hi[2] then
        return false,"bounds"
    end
    for _, b in ipairs(self.data.buildings) do
        local clampedX = math.min(b.max[1],math.max(b.min[1],x))
        local clampedY = math.min(b.max[2],math.max(b.min[2],y))
        local dx,dy = x-clampedX,y-clampedY
        if dx*dx+dy*dy <= RADIUS*RADIUS then return false,"solid" end
    end
    for _, p in ipairs(probes) do
        local px,py=x+p[1],y+p[2]
        if self:isWater(px,py) and not self:bridgeAt(px,py) then return false,"water" end
    end
    return true
end

function Model:regionAt(x,y)
    for _, zone in ipairs(self.data.zones) do
        if inside(zone.polygon,x,y) then return zone end
    end
end

function Model:reset(point)
    assert(self:walkable(point[1],point[2]),"Whitebox reset must be on a dry floor or bridge")
    self.x,self.y = point[1],point[2]
    self.zone = self:regionAt(self.x,self.y)
    self.events = {}
    self.blocked = nil
end

function Model:move(dx,dy,dt)
    local magnitude = sqrt(dx*dx+dy*dy)
    self.events = {}
    self.blocked = nil
    if magnitude == 0 or dt <= 0 then return end
    local distance = dt*SPEED
    local pieces = ceil(distance/STEP)
    local vx,vy = dx/math.max(magnitude,1)*distance/pieces,dy/math.max(magnitude,1)*distance/pieces
    for _=1,pieces do
        local x,y = self.x+vx,self.y+vy
        local allowed,why = self:walkable(x,y)
        if allowed then
            self.x,self.y = x,y
        else
            self.blocked = why
            -- Sliding may move along one axis at a time; it never skips collision.
            if abs(vx) > 1e-7 and abs(vy) > 1e-7 then
                if self:walkable(x,self.y) then self.x=x
                elseif self:walkable(self.x,y) then self.y=y
                end
            end
        end
        local zone = self:regionAt(self.x,self.y)
        if zone ~= self.zone then
            if self.zone then self.events[#self.events+1]={phase="exit",id=self.zone.id} end
            if zone then self.events[#self.events+1]={phase="enter",id=zone.id} end
            self.zone = zone
        end
    end
end

Model.speed = SPEED
return Model
