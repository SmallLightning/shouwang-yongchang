-- Projected geometry coverage, evaluated only for objects drawn above the actor.
local Dora=require("Dora")
local Vec,Color=Dora.Vec2,Dora.Color
local Occlusion={}
Occlusion.__index=Occlusion

local ENTRY,EXIT,HOLD=.46,.22,.16
local SHADE=.27
local FADE_IN,FADE_OUT=13,8
local BODY={
    {-2.6,3.2},{0,3.2},{2.6,3.2},
    {-2.8,6.6},{0,6.6},{2.8,6.6},
    {-2.8,10.2},{0,10.2},{2.8,10.2},
    {-1.8,13.5},{0,13.5},{1.8,13.5},
    {-1.8,16.5},{0,16.5},{1.8,16.5},{0,17.7},
}

local Shape={}
Shape.__index=Shape

function Occlusion.shape()
    return setmetatable({polygons={},minX=math.huge,minY=math.huge,maxX=-math.huge,maxY=-math.huge},Shape)
end

function Shape:add(vertices)
    self.polygons[#self.polygons+1]=vertices
    for _,p in ipairs(vertices) do
        self.minX,self.minY=math.min(self.minX,p.x),math.min(self.minY,p.y)
        self.maxX,self.maxY=math.max(self.maxX,p.x),math.max(self.maxY,p.y)
    end
end

function Shape:contains(x,y)
    if x<self.minX or x>self.maxX or y<self.minY or y>self.maxY then return false end
    for _,polygon in ipairs(self.polygons) do
        local hit,a=false,polygon[#polygon]
        for _,b in ipairs(polygon) do
            if (a.y>y)~=(b.y>y) and x<b.x+(a.x-b.x)*(y-b.y)/(a.y-b.y) then hit=not hit end
            a=b
        end
        if hit then return true end
    end
    return false
end

function Shape:worldBounds(at)
    if #self.polygons==0 then return end
    return {minX=self.minX+at.x,minY=self.minY+at.y,maxX=self.maxX+at.x,maxY=self.maxY+at.y}
end

local function fade(now,target,rate,dt)
    local nextValue=target+(now-target)*math.exp(-rate*dt)
    return math.abs(nextValue-target)<.004 and target or nextValue
end

local function cueNode(world)
    local cue=Dora.DrawNode()
    -- Body-height cue under the debug layer, only visible if opaque geometry still hides the player.
    cue:drawPolygon({Vec(-3.2,3),Vec(3.2,3),Vec(4.1,11.1),Vec(-3.6,11.1)},
        Color(0xffeee1bf),.58,Color(0xff575043))
    cue:drawDot(Vec(.15,14.9),2.75,Color(0xfff5e9ce))
    cue:drawSegment(Vec(-3.65,17.1),Vec(3.65,17.1),.55,Color(0xffb18a57))
    cue.visible=false
    world:addChild(cue,35,"local-occlusion-cue")
    return cue
end

function Occlusion.new(world,items)
    local byId={}
    for _,item in ipairs(items) do
        item.opacity,item.coverage,item.release=1,0,0
        byId[item.id]=item
    end
    return setmetatable({
        items=items,byId=byId,cue=cueNode(world),cueAlpha=0,enabled=true,
    },Occlusion)
end

function Occlusion:setEnabled(enabled)
    self.enabled=enabled
    if enabled then return end
    for _,item in ipairs(self.items) do
        item.coverage,item.opacity,item.release,item.active=0,1,0,false
        item.upper.opacity=1
    end
    self.cueAlpha,self.cueActive=0,false
    self.cue.visible=false
end

local function sampleItem(item,actor,loss)
    local dx,dy=actor.position.x-item.root.position.x,actor.position.y-item.root.position.y
    local upper,base=item.upperShape,item.baseShape
    local count=0
    for i,p in ipairs(BODY) do
        local x,y=dx+p[1],dy+p[2]
        local covered=upper:contains(x,y)
        if covered then count=count+1 end
        if base:contains(x,y) then
            loss[i]=1
        elseif covered then
            loss[i]=1-(1-loss[i])*(1-item.opacity)
        end
    end
    return count/#BODY
end

function Occlusion:update(dt,actor,instant)
    if not self.enabled then return end
    local loss={}
    for i=1,#BODY do loss[i]=0 end
    for _,item in ipairs(self.items) do
        local priorOrder=item.root.order>actor.order
        item.coverage=priorOrder and sampleItem(item,actor,loss) or 0
        if item.coverage>=ENTRY then
            item.active,item.release=true,0
        elseif item.coverage<=EXIT and item.active then
            item.release=item.release+dt
            if instant or item.release>=HOLD then item.active,item.release=false,0 end
        else
            item.release=0
        end
        local target=item.active and SHADE or 1
        local value=instant and target or fade(item.opacity,target,item.active and FADE_IN or FADE_OUT,dt)
        if value~=item.opacity then item.upper.opacity=value; item.opacity=value end
    end
    local opacity=0
    for _,value in ipairs(loss) do opacity=opacity+value end
    self.residual=opacity/#BODY
    -- Enter a cue only for strong residual loss. Its release threshold differs from its entry.
    self.cueActive=self.residual>=(self.cueActive and .46 or .68)
    local target=self.cueActive and .94 or 0
    self.cueAlpha=instant and target or fade(self.cueAlpha,target,self.cueActive and 16 or 11,dt)
    self.cue.position,self.cue.opacity=actor.position,self.cueAlpha
    self.cue.visible=self.cueAlpha>0
end

return Occlusion
