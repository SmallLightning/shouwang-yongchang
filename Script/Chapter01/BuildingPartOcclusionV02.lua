-- At a common affine-projected pixel, greater interpolated Z is closer to this elevated camera.
local Occlusion={}
Occlusion.__index=Occlusion

Occlusion.rules={
    roof_near={.36,.16,.14},roof_far={.48,.22,.40},
    front_wall={.31,.14,.16},side_wall_near={.31,.14,.18},
    rear_wall={.45,.20,.28},gable={.28,.12,.20},
    eaves_fascia={.19,.07,.20},beams_columns={.19,.07,.34},door_frame={.24,.10,.46},
    canopy={.34,.16,.28},tree_trunk={.35,.16,.49},
}
Occlusion.hold=.16
Occlusion.fadeInRate=13
Occlusion.recoverRate=8
local BODY={
    {-2.6,3.2},{0,3.2},{2.6,3.2},{-2.8,6.6},{0,6.6},{2.8,6.6},
    {-2.8,9.5},{0,9.5},{2.8,9.5},{-2.2,11.5},{0,11.5},{2.2,11.5},
    {-2,15},{0,15},{2,15},{0,17.2},{-3,0},{0,0},{3,0},
}
local bodyCount=16

local function facingDepth(mesh,x,y,z)
    local behind=false
    for _,triangle in ipairs(mesh.triangles) do
        local p,q,r,f=table.unpack(triangle)
        local a=((q[2]-r[2])*(x-r[1])+(r[1]-q[1])*(y-r[2]))*f
        local b=((r[2]-p[2])*(x-r[1])+(p[1]-r[1])*(y-r[2]))*f
        local c=1-a-b
        if a>=-.00001 and b>=-.00001 and c>=-.00001 then
            if a*p[3]+b*q[3]+c*r[3]>z+.012 then return 1 end
            behind=true
        end
    end
    return behind and -1 or 0
end

local function coverage(mesh,x,y,z,elevation)
    local hit,foot,behind=0,0,false
    local bounds=mesh.bounds
    if x+3<bounds[1] or x-3>bounds[3] or y+18<bounds[2] or y>bounds[4] then return 0,0,false end
    for i,s in ipairs(BODY) do
        local sx,sy=x+s[1],y+s[2]
        if sx>=bounds[1] and sx<=bounds[3] and sy>=bounds[2] and sy<=bounds[4] then
            local relation=facingDepth(mesh,sx,sy,z+s[2]/elevation)
            if relation>0 then
                if i<=bodyCount then hit=hit+1 else foot=foot+1 end
            elseif relation<0 then behind=true end
        end
    end
    return hit/bodyCount,foot/3,behind
end

local function opacity(mesh,rule,dt,snap,enabled)
    if not enabled then
        mesh.active,mesh.clearTime=false,0
        mesh.alpha,mesh.node.opacity=1,1
        if mesh.details then mesh.details.opacity=1 end
        return
    end
    local score=mesh.coverage+.48*mesh.feet
    if score>=rule[1] then
        mesh.active,mesh.clearTime=true,0
    elseif mesh.active and score>rule[2] then
        mesh.clearTime=0
    elseif mesh.active then
        mesh.clearTime=(mesh.clearTime or 0)+dt
        if snap or mesh.clearTime>=Occlusion.hold then
            mesh.active=false
            dt=math.max(0,mesh.clearTime-Occlusion.hold)
        end
    end
    local target=mesh.active and rule[3] or 1
    local rate=mesh.active and Occlusion.fadeInRate or Occlusion.recoverRate
    -- The renderer exposes an 8-bit opacity. Integrate in floating point to avoid per-frame quantization.
    local value=snap and target or target+(mesh.alpha-target)*math.exp(-rate*dt)
    if math.abs(value-target)<.002 then value=target end
    mesh.alpha,mesh.node.opacity=value,value
    if mesh.details then mesh.details.opacity=math.max(0,(value-.33)/.67) end
end

local function order(a,b)
    if a.rank~=b.rank then return a.rank>b.rank end
    return a.id<b.id
end

function Occlusion.new(world,actor)
    local list={{id=0,node=actor,rank=0}}
    for _,item in ipairs(world.parts) do
        item.alpha=1
        if item.fixedOrder then item.node.order=item.fixedOrder
        else list[#list+1]=item end
    end
    return setmetatable({list=list,actor=actor,elevation=world.projection.elevation,enabled=true},Occlusion)
end

function Occlusion:update(z,dt,snap)
    local at=self.actor.position
    for _,mesh in ipairs(self.list) do
        if mesh.id==0 then
            mesh.rank=at.y
        else
            local rule=Occlusion.rules[mesh.category]
            mesh.rank=mesh.depth-(mesh.bias or 0)
            mesh.coverage,mesh.feet=0,0
            if rule then
                local count,foot,behind=coverage(mesh,at.x,at.y,z,self.elevation)
                mesh.coverage,mesh.feet=count,foot
                if count+foot>0 then mesh.rank=math.min(mesh.rank,at.y-.006)
                elseif behind then mesh.rank=math.max(mesh.rank,at.y+.006) end
                opacity(mesh,rule,dt,snap,self.enabled)
            end
        end
    end
    table.sort(self.list,order)
    for i,mesh in ipairs(self.list) do
        if mesh.node.order~=i then mesh.node.order=i end
    end
end

return Occlusion
