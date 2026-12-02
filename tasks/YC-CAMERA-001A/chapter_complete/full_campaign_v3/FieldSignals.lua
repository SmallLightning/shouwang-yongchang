local D=require("Dora")
local S={}
local function mesh(parent,name)
 local n=assert(D.Model3D("v3models/"..name..".glb"));parent:addChild(n);return n
end
function S.crew(parent,hostile)
 local body=mesh(parent,hostile and "raider-oarsman" or "boatman")
 local oar=mesh(body,"oar");oar.position=D.Vec3(.32,.72,0);return body,oar
end
function S.update(field,b,part,line,group)
 local route=b.heroRoute
 if route~=field.heroTrail then
  if field.trailNode then field.trailNode:removeFromParent();field.trailNode=nil end
  field.heroTrail=route
  if route then
   local root=group(field.root);field.trailNode=root;local ax,az=route.x,route.z
   for _,p in ipairs(route.points) do
    local dx,dz=p[1]-ax,p[2]-az;local len=(dx*dx+dz*dz)^.5
    for j=0,math.floor(len/.92) do local u=j*.92/math.max(.001,len);local v=math.min(1,u+.45/math.max(.001,len))
     line(root,ax+dx*u,az+dz*u,ax+dx*v,az+dz*v,.24+field.map:elevation(ax+dx*u,az+dz*u),.16,0x76c1ad)
    end;ax,az=p[1],p[2]
   end
  end
 end
 field.props=field.props or {}
 for _,n in pairs(field.props) do n.visible=false end
 for z,slot in pairs(b.devices or {}) do for kind,prop in pairs(slot) do
  local key=kind..z;local n=field.props[key];if not n then n=mesh(field.root,kind);field.props[key]=n end
  n.position=D.Vec3(prop.mountX or prop.x,(prop.mountY or 0)+.08,prop.mountZ or prop.z);n.visible=not prop.used
 end end
 if b.boss and b.boss.hp>0 then
  if not field.standard then field.standard=mesh(field.root,"boss-standard") end
  local e=b.boss;field.standard.visible=true;field.standard.position=D.Vec3(e.x,(e.floorY or 0)+.9,e.z);field.standard.angleY=math.deg(e.yaw)
 elseif field.standard then field.standard.visible=false end
end
return S