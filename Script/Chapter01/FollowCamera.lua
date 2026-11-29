-- Camera targets are world units; screen offsets and limits are 1280x720 design pixels.
local Follow = {}
Follow.__index = Follow

Follow.defaults = {
    width=1280,height=720,hud=52,footBelowCenter=42,
    minZoom=.85,maxZoom=3.75,followZoom=2.80,detailZoom=3.60,
    positionRate=10,transitionRate=6.5,leadRate=12,stopRate=18,
    leadSeconds=.13,leadLimit=36,detailSeconds=5,detailReach=128,
    edgeX=48,edgeY=65,detailSafeX=112,detailSafeTop=126,detailSafeBottom=44,
}

local function clamp(value,lo,hi)
    return math.min(hi,math.max(lo,value))
end

local function fade(now,goal,rate,dt)
    return goal+(now-goal)*math.exp(-rate*dt)
end

function Follow.clampAxis(value,lo,hi,below,above)
    local min,max=lo+below,hi-above
    if min>max then return (min+max)/2 end
    return clamp(value,min,max)
end

local function extent(points,projection)
    local minX,minY,maxX,maxY=math.huge,math.huge,-math.huge,-math.huge
    for _,p in ipairs(points) do
        local x,y=projection:gridToWorld(p[1],p[2])
        minX,minY,maxX,maxY=math.min(minX,x),math.min(minY,y),math.max(maxX,x),math.max(maxY,y)
    end
    return {minX=minX,minY=minY,maxX=maxX,maxY=maxY}
end

function Follow.new(map,projection,options)
    local config={}
    for name,value in pairs(Follow.defaults) do config[name]=value end
    for name,value in pairs(options or {}) do
        assert(config[name]~=nil,"Unknown follow camera option "..name)
        config[name]=value
    end
    local overviewPoints={}
    for _,zone in ipairs(map.zones) do
        for _,p in ipairs(zone.polygon) do overviewPoints[#overviewPoints+1]=p end
    end
    for _,road in ipairs(map.roads) do
        for _,p in ipairs(road.points) do overviewPoints[#overviewPoints+1]=p end
    end
    local playable=extent(map.terrain,projection)
    local approved=extent(overviewPoints,projection)
    local overviewZoom=math.min(1180/(approved.maxX-approved.minX),548/(approved.maxY-approved.minY),1.10)
    local dockX,dockY=projection:gridToWorld(31.75,37.25)
    local hallX,hallY=projection:gridToWorld(67.00,20.85)
    return setmetatable({
        config=config,bounds=playable,approved=approved,mode="follow",leadX=0,leadY=0,scale=1,
        overview={x=(approved.minX+approved.maxX)/2,y=(approved.minY+approved.maxY)/2+27/overviewZoom,
            zoom=overviewZoom},
        sites={{id="dock",x=dockX,y=dockY},{id="hall",x=hallX,y=hallY}},
    },Follow)
end

function Follow:resize(width,height)
    if width<=0 or height<=0 then return end
    local c=self.config
    self.scale=math.min(width/c.width,height/c.height)
    self.width,self.height=width/self.scale,height/self.scale
end

function Follow:setMode(mode)
    assert(mode=="follow" or mode=="overview","Detail mode needs a local site")
    self.mode=mode
    self.site=nil
end

function Follow:enterDetail(x,y)
    local best,bestDistance=nil,self.config.detailReach^2
    for _,site in ipairs(self.sites) do
        local distance=(site.x-x)^2+(site.y-y)^2
        if distance<bestDistance then best,bestDistance=site,distance end
    end
    if not best then return false end
    self.mode,self.site,self.remaining="detail",best,self.config.detailSeconds
    return true
end

function Follow:clampPosition(x,y,zoom)
    local b,c=self.bounds,self.config
    local halfW,halfH=self.width/(2*zoom),self.height/(2*zoom)
    return Follow.clampAxis(x,b.minX-c.edgeX/zoom,b.maxX+c.edgeX/zoom,halfW,halfW),
        Follow.clampAxis(y,b.minY-c.edgeY/zoom,b.maxY+(c.hud+c.edgeY)/zoom,halfH,halfH)
end

function Follow:overviewTarget(x,y)
    local named,b,c=self.overview,self.approved,self.config
    local margin,top,bottom=26,c.hud+34,26
    local hw,hh=self.width/2,self.height/2
    local left,right=math.min(b.minX,x),math.max(b.maxX,x)
    local low,high=math.min(b.minY,y),math.max(b.maxY,y)
    local zoom=clamp(math.min(named.zoom,(self.width-2*margin)/(right-left),
        (self.height-top-bottom)/(high-low)),c.minZoom,c.maxZoom)
    local xSlack=(hw-margin)/zoom
    local minX,maxX=right-xSlack,left+xSlack
    local minY,maxY=high-(hh-top)/zoom,low+(hh-bottom)/zoom
    local tx=minX>maxX and (minX+maxX)/2 or clamp(named.x,minX,maxX)
    local ty=minY>maxY and (minY+maxY)/2 or clamp(named.y,minY,maxY)
    return tx,ty,zoom
end

function Follow:target(x,y)
    local c=self.config
    if self.mode=="overview" then return self:overviewTarget(x,y) end
    local zoom=clamp(self.mode=="detail" and c.detailZoom or c.followZoom,c.minZoom,c.maxZoom)
    local tx,ty=x+self.leadX,y+c.footBelowCenter/zoom+self.leadY
    if self.mode=="detail" then
        local halfW,halfH=self.width/(2*zoom),self.height/(2*zoom)
        tx=clamp(self.site.x,x-halfW+c.detailSafeX/zoom,x+halfW-c.detailSafeX/zoom)
        ty=clamp(self.site.y+c.footBelowCenter/zoom,y-halfH+c.detailSafeTop/zoom,y+halfH-c.detailSafeBottom/zoom)
    end
    tx,ty=self:clampPosition(tx,ty,zoom)
    return tx,ty,zoom
end

-- Ground deltas supply planar velocity. The target uses the actor's elevated foot.
function Follow:advance(dt,x,y,groundX,groundY,snap)
    local c=self.config
    if not self.width then self:resize(c.width,c.height) end
    if self.mode=="detail" then
        self.remaining=self.remaining-dt
        local tooFar=(self.site.x-x)^2+(self.site.y-y)^2>c.detailReach^2
        if self.remaining<=0 or tooFar then self:setMode("follow") end
    end

    local leadX,leadY=0,0
    if self.groundX and dt>0 and not snap then
        leadX=(groundX-self.groundX)*c.leadSeconds/dt
        leadY=(groundY-self.groundY)*c.leadSeconds/dt
        local magnitude=math.sqrt(leadX^2+leadY^2)
        local limit=c.leadLimit/clamp(c.followZoom,c.minZoom,c.maxZoom)
        if magnitude>limit then leadX,leadY=leadX*limit/magnitude,leadY*limit/magnitude end
    end
    self.groundX,self.groundY=groundX,groundY
    local rate=(leadX==0 and leadY==0) and c.stopRate or c.leadRate
    if snap then
        self.leadX,self.leadY=0,0
    else
        self.leadX=fade(self.leadX,leadX,rate,dt)
        self.leadY=fade(self.leadY,leadY,rate,dt)
    end
    local tx,ty,tz=self:target(x,y)
    if snap or not self.x then
        self.x,self.y,self.zoom=tx,ty,tz
        return
    end
    local nextZoom=fade(self.zoom,tz,c.transitionRate,dt)
    if math.abs(tz-self.zoom)>.00001 then
        -- Interpolate the on-screen displacement as zoom changes. Interpolating
        -- world center and zoom independently can send an edge actor off-screen.
        local offsetX=fade((self.x-x)*self.zoom,(tx-x)*tz,c.transitionRate,dt)
        local offsetY=fade((self.y-y)*self.zoom,(ty-y)*tz,c.transitionRate,dt)
        self.x,self.y=x+offsetX/nextZoom,y+offsetY/nextZoom
    else
        self.x=fade(self.x,tx,c.positionRate,dt)
        self.y=fade(self.y,ty,c.positionRate,dt)
    end
    self.zoom=nextZoom
end

return Follow
