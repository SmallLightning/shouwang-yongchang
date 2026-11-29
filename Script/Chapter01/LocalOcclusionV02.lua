-- R2 fades actual cover geometry. The only fallback is an abstract HUD pointer.
local Dora=require("Dora")
local Vec,Color,Rect=Dora.Vec2,Dora.Color,Dora.Rect
local Occlusion={}
Occlusion.__index=Occlusion

local ROOF_ENTRY,ROOF_EXIT,CAP_ENTRY,CAP_EXIT=.46,.22,.30,.16
local HOLD,IN_RATE,OUT_RATE=.16,13,8
local BODY={
    {-2.6,3.2},{0,3.2},{2.6,3.2},
    {-2.8,6.6},{0,6.6},{2.8,6.6},
    {-2.8,10.2},{0,10.2},{2.8,10.2},
    {-1.8,13.5},{0,13.5},{1.8,13.5},
    {-1.8,16.5},{0,16.5},{1.8,16.5},{0,17.7},
    {-3,0},{0,0},{3,0},
}
local BODY_COUNT,FEET_COUNT=16,3
local HINT_X,HINT_Y=608,40
local INK=0xff997344

local function fade(old,target,rate,dt)
    local value=target+(old-target)*math.exp(-rate*dt)
    return math.abs(value-target)<.004 and target or value
end

local function hintNode(board)
    local root=Dora.Node()
    root.passOpacity=true
    root.position=Vec(HINT_X,HINT_Y)
    local paper=Dora.DrawNode()
    paper:drawRoundedRect(Rect(-53,-13,106,26),4,Color(0xfff4eedc),.55,Color(0xffa89474))
    root:addChild(paper)
    local glyph=Dora.DrawNode()
    root:addChild(glyph,1)
    local label=assert(Dora.Label("sarasa-mono-sc-regular",12))
    label.text,label.color,label.position="建筑后方",Color(0xff514632),Vec(9,0)
    root:addChild(label,1)
    root.visible=false
    board:addChild(root,4,"occlusion-hud-pointer")
    return root,glyph
end

local function part(node,shape,entry,exit,target)
    return {node=node,shape=shape,entry=entry,exit=exit,target=target,opacity=1,release=0,active=false}
end

local function setPart(item,value)
    if value~=item.opacity then
        if item.cutaway then
            local cut=math.min(1,(1-value)/(1-item.target))
            item.node.opacity=value*(1-cut)
            item.node.visible=cut<1
            item.cutaway.opacity=value*cut
            item.cutaway.visible=cut>0
        else
            item.node.opacity=value
        end
        item.opacity=value
    end
end

local function updatePart(item,ratio,dt,instant)
    if ratio>=item.entry then
        item.active,item.release=true,0
    elseif ratio<=item.exit and item.active then
        item.release=item.release+dt
        if instant or item.release>=HOLD then item.active,item.release=false,0 end
    else
        item.release=0
    end
    local desired=item.active and item.target or 1
    setPart(item,instant and desired or fade(item.opacity,desired,item.active and IN_RATE or OUT_RATE,dt))
end

function Occlusion.new(board,items)
    local byId={}
    for _,item in ipairs(items) do
        item.roofPart=part(item.upper,item.upperShape,ROOF_ENTRY,ROOF_EXIT,item.kind=="roof" and .11 or .27)
        item.roofPart.cutaway=item.cutaway
        if item.cap then item.capPart=part(item.cap,item.capShape,CAP_ENTRY,CAP_EXIT,.08) end
        item.coverage,item.opacity,item.capCoverage,item.capOpacity=0,1,0,1
        item.samples={}
        byId[item.id]=item
    end
    local hint,glyph=hintNode(board)
    return setmetatable({
        items=items,byId=byId,hint=hint,glyph=glyph,hintAlpha=0,enabled=true,
    },Occlusion)
end

function Occlusion:setEnabled(enabled)
    self.enabled=enabled
    if enabled then return end
    for _,item in ipairs(self.items) do
        for _,layer in ipairs({item.roofPart,item.capPart}) do
            layer.active,layer.release=false,0
            setPart(layer,1)
        end
        item.active,item.coverage,item.opacity,item.capCoverage,item.capOpacity=false,0,1,0,1
    end
    self.hintActive,self.hintAlpha=false,0
    self.rawBuilding,self.residual,self.footCover=0,0,0
    self.hint.visible=false
end

local function inspect(item,position,front)
    local count,capCount=0,0
    local anchor=item.root.position
    local dx,dy=position.x-anchor.x,position.y-anchor.y
    for i,p in ipairs(BODY) do
        local x,y=dx+p[1],dy+p[2]
        local roof=front and item.upperShape:contains(x,y)
        local cap=front and item.capShape and item.capShape:contains(x,y)
        local wall=front and item.baseShape:contains(x,y)
        item.samples[i]=(roof and 1 or 0)+(cap and 2 or 0)+(wall and 4 or 0)
        if i<=BODY_COUNT then
            if roof then count=count+1 end
            if cap then capCount=capCount+1 end
        end
    end
    item.coverage,item.capCoverage=count/BODY_COUNT,capCount/BODY_COUNT
end

local function losses(item,visible,rawBuilding,loss)
    for i,mask in ipairs(item.samples) do
        if mask~=0 then
            if item.kind~="canopy" then rawBuilding[i]=true end
            local transmission=mask>=4 and 0 or 1
            if (mask & 1)~=0 then transmission=transmission*(1-item.opacity) end
            if (mask & 2)~=0 then transmission=transmission*(1-item.capOpacity) end
            visible[i]=visible[i]*transmission
            if item.kind~="canopy" then loss[i]=loss[i]*transmission end
        end
    end
end

local function pointToFoot(self,footX,footY)
    local ax,ay=-35,0
    local dx,dy=footX-(HINT_X+ax),footY-(HINT_Y+ay)
    local length=math.sqrt(dx*dx+dy*dy)
    if length<1 then dx,dy,length=0,1,1 end
    dx,dy=dx/length,dy/length
    if self.dx and math.abs(dx-self.dx)+math.abs(dy-self.dy)<.003 then return end
    self.dx,self.dy=dx,dy
    local draw=self.glyph
    draw:clear()
    draw:drawRing(Vec(ax,ay),1.35,2.45,Color(INK))
    local tip=Vec(ax+dx*9,ay+dy*9)
    draw:drawSegment(Vec(ax+dx*3.7,ay+dy*3.7),tip,.72,Color(INK))
    draw:drawSegment(tip,Vec(ax+dx*5.1+dy*2.45,ay+dy*5.1-dx*2.45),.72,Color(INK))
    draw:drawSegment(tip,Vec(ax+dx*5.1-dy*2.45,ay+dy*5.1+dx*2.45),.72,Color(INK))
end

function Occlusion:update(dt,actor,footX,footY,instant)
    if not self.enabled then return end
    local visible,building,loss={},{},{}
    for i=1,#BODY do visible[i],loss[i]=1,1 end
    local position=actor.position
    for _,item in ipairs(self.items) do
        inspect(item,position,item.root.order>actor.order)
        updatePart(item.roofPart,item.coverage,dt,instant)
        if item.capPart then updatePart(item.capPart,item.capCoverage,dt,instant) end
        item.opacity=item.roofPart.opacity
        item.capOpacity=item.capPart and item.capPart.opacity or 1
        item.active=item.roofPart.active or (item.capPart and item.capPart.active) or false
        losses(item,visible,building,loss)
    end
    local raw,residual,feet=0,0,0
    for i=1,BODY_COUNT do if building[i] then raw=raw+1 end end
    for i=1,BODY_COUNT do residual=residual+1-visible[i] end
    for i=BODY_COUNT+1,#BODY do feet=feet+1-loss[i] end
    self.rawBuilding,self.residual,self.footCover=raw/BODY_COUNT,residual/BODY_COUNT,feet/FEET_COUNT
    local rawGate=self.hintActive and .75 or .875
    local feetGate=self.hintActive and .11 or .17
    -- Severe overlap plus projected ground occlusion can be ambiguous even through a faded cap.
    self.hintActive=self.rawBuilding>=rawGate and self.footCover>=feetGate
    local target=self.hintActive and 1 or 0
    self.hintAlpha=instant and target or fade(self.hintAlpha,target,self.hintActive and 14 or 17,dt)
    self.hint.opacity,self.hint.visible=self.hintAlpha,self.hintAlpha>0
    if self.hint.visible then pointToFoot(self,footX,footY) end
end

return Occlusion
