-- Tactical pieces are a diagram in world space on the local exercise ground.
-- This view reads the encounter state; geometry never contributes to squad strength.
local D=require("Dora")
local V=D.Vec3
local E={};E.__index=E
local march=require("march")
local pads={}
for i=1,4 do pads[i]=march[i][i].points[1] end
local function walking(u)
    if u.eta<=0 then return table.unpack(pads[u.zone]) end
    local remaining=(u.duration-u.eta)*2.45
    for i=2,#u.path.points do
        local a,b=u.path.points[i-1],u.path.points[i]
        local len=math.sqrt((b[1]-a[1])^2+(b[2]-a[2])^2)
        if remaining<=len then local t=remaining/len;return a[1]+(b[1]-a[1])*t,a[2]+(b[2]-a[2])*t end
        remaining=remaining-len
    end
    return table.unpack(pads[u.to])
end
function E.new(root)
    local self=setmetatable({root=D.Node3D(),squads={},pressure={}},E)
    root:addChild(self.root);self.root.visible=false
    for i=1,4 do
        local p=D.Node3D();self.root:addChild(p);self.squads[i]=p
        for j=1,3 do
            local n=D.Model3D(({"models/pei.glb","models/merchant.glb","models/scout.glb","models/de.glb"})[i])
            p:addChild(n);n.position=V((j-2)*.33,0,(j%2)*.18);n.scale=V(.7,.7,.7)
        end
    end
    for i=1,3 do local n=D.Model3D("models/marker.glb");self.root:addChild(n);self.pressure[i]=n end
    return self
end
function E:update(b,x,z)
    self.root.visible=b~=nil
    if not b then self.active=nil;return end
    if b~=self.active then self.active=b;self.root.position=V(0,0,0) end
    for i,u in ipairs(b.units) do
        local px,pz=walking(u)
        local n=self.squads[i];n.visible=u.count>0;n.position=V(px,.018,pz)
    end
    for i,n in ipairs(self.pressure) do local p=pads[i];n.position=V(p[1],1,p[2]-.8)
        n.visible=b.phase=="交战" and b.pressure[i]>0;n.scale=V(1,math.max(.15,b.pressure[i]/4),1) end
end
return E