local cuts=require("LayoutR02Data").cuts
local Restore={}

-- Project onto the first reachable inside edge. Keep all restore probes on
-- the original bank and at ground level, even during the water-stride story.
function Restore.fromTrim(map,x,z,phase)
 local radius=map.data.actor.radius
 if map:reason(x,z,radius,true) or map:waterAt(x,z) then return end
 local options={}
 local function add(px,pz)
  if not map:trimmedAt(px,pz,radius) then
   options[#options+1]={x=px,z=pz,d=(px-x)^2+(pz-z)^2}
  end
 end
 for _,ring in ipairs(cuts) do
  local a=ring[#ring]
  for _,b in ipairs(ring) do
   local dx,dz=b[1]-a[1],b[2]-a[2]
   local length=math.sqrt(dx*dx+dz*dz)
   if length>0 then
    local nx,nz=-dz/length,dx/length
    local u=math.max(0,math.min(length,((x-a[1])*dx+(z-a[2])*dz)/length))
    for j=-4,4 do
     local along=math.max(0,math.min(length,u+j*.6))
     local cx,cz=a[1]+dx*along/length,a[2]+dz*along/length
     for _,offset in ipairs({.48,-.48,.94,-.94}) do
      add(cx+nx*offset,cz+nz*offset)
     end
    end
   end
   a=b
  end
 end
 table.sort(options,function(a,b)return a.d<b.d end)
 local scene=map.sceneCollision
 local function connected(p)
  local steps=math.max(1,math.ceil(math.sqrt(p.d)/.3))
  local prev=map:elevation(x,z)
  for i=1,steps do
   local u=i/steps
   local px,pz=x+(p.x-x)*u,z+(p.z-z)*u
   local y=map:elevation(px,pz)
   if map:waterAt(px,pz) or map:reason(px,pz,radius,true) or math.abs(y-prev)>.19
    or scene and scene:blocker(px,pz,y,radius,map.data.actor.height,phase) then return false end
   prev=y
  end
  return map:clear(p.x,p.z,prev,true)
 end
 for _,p in ipairs(options) do
  if connected(p) then return p.x,p.z end
 end
end
return Restore
