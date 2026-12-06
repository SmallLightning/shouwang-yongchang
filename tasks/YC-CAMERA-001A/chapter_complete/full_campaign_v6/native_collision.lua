local D=require("Dora")
local V=D.Vec3
local N={};N.__index=N
function N.new(root,registry,doorHit)
    local self=setmetatable({world=D.PhysicsWorld3D(),doors={},registry=registry,root=root,count=0,doorHit=doorHit},N)
    D.Director.entry:addChild(self.world)
    for _,v in ipairs(require("solids3d")) do self:box(v[2],v[3],v[4],v[5],v[6],v[7],0) end
    local c=registry.items["cargo-crate"].spec.position
    self:box(c[1],.24,c[3],.62,.48,.44,0)
    if not doorHit then for id in pairs(registry.data.buildings) do self:setDoor(id,false) end end
    return self
end
function N:box(x,y,z,w,h,d,yaw,tilt)
    local def=D.BodyDef3D();def.type=D.PhysicsWorld3D.Static
    local shape=D.FixtureDef3D:box(V(w/2,h/2,d/2))
    if tilt then
        assert(def:attach(shape,V(0,0,0),V(0,0,tilt)))
    else assert(def:attach(shape)) end
    local body=D.Body3D(def,self.world,V(x,y,z),V(0,yaw,0));self.root:addChild(body);self.count=self.count+1
    return body
end
function N:compound(x,y,z,yaw,parts,bodyType)
    local c,s=math.cos(math.rad(yaw)),math.sin(math.rad(yaw))
    local shape=D.FixtureDef3D:compound()
    for _,b in ipairs(parts) do
        local dx,dz=b.x-x,b.z-z
        local box=D.FixtureDef3D:box(V((b.nativeWidth or b.w)/2,(b.nativeHeight or b.h)/2,b.d/2))
        assert(shape:addChild(box,V(dx*c-dz*s,b.y-y,dx*s+dz*c),V(0,b.yaw-yaw,b.tilt or 0)))
    end
    assert(shape:build())
    local def=D.BodyDef3D();def.type=bodyType or D.PhysicsWorld3D.Static;assert(def:attach(shape))
    local body=D.Body3D(def,self.world,V(x,y,z),V(0,yaw,0));self.root:addChild(body);self.count=self.count+1
    return body
end
function N:setDoor(id,opened)
    local part=self.registry.items[id.."_door"];if not part then return end
    if self.doors[id] then self.doors[id]:removeFromParent();self.count=self.count-1 end
    local b=self.registry.data.buildings[id];local theta=part.spec.yaw+(opened and 90 or 0)
    local r=math.rad(theta);local w,h=table.unpack(b.opening)
    self.doors[id]=self:box(b.hinge[1]+w/2*math.cos(r),b.profile.plinth+h/2,b.hinge[2]-w/2*math.sin(r),w,h,.055,theta)
end
function N:hit(ax,ay,az,bx,by,bz)
    local hit=false;self.world:raycast(V(ax,ay,az),V(bx,by,bz),function() hit=true;return true end)
    return hit or (self.doorHit and self.doorHit(ax,ay,az,bx,by,bz)) or false
end
function N:headroom(x,y,z,height)
    return not self:hit(x,y+height+.005,z,x,y+.02,z)
end
return N
