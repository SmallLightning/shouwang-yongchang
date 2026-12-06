local data=require("FarmFieldData")
local culvert=require("FarmCulvertData")
local F={origin=data.origin}
local ox,oy,oz=table.unpack(F.origin)

local function index(faces)
 local cells={}
 for _,t in ipairs(faces) do
  local x,y,z,ax,ay,az,bx,by,bz=table.unpack(t)
  local ux,uz,vx,vz=ax-x,az-z,bx-x,bz-z
  local d=ux*vz-uz*vx
  if math.abs(d)>.000001 then
   local face={x,y,z,vz/d,-vx/d,-uz/d,ux/d,ay-y,by-y}
   for ix=math.floor(math.min(x,ax,bx)),math.floor(math.max(x,ax,bx)) do
    local row=cells[ix] or {};cells[ix]=row
    for iz=math.floor(math.min(z,az,bz)),math.floor(math.max(z,az,bz)) do
     local list=row[iz] or {};row[iz]=list
     list[#list+1]=face
    end
   end
  end
 end
 return cells
end
local open=index(data.faces)
local covered=index(culvert.faces)
local x0,x1,z0,z1=table.unpack(culvert.cut)

function F.height(x,z,buried)
 x,z=x-ox,z-oz
 local cells=buried and x>=x0 and x<=x1 and z>=z0 and z<=z1 and covered or open
 local row=cells[math.floor(x)]
 local list=row and row[math.floor(z)]
 if not list then return end
 local highest
 for _,face in ipairs(list) do
  local dx,dz=x-face[1],z-face[3]
  local a,b=face[4]*dx+face[5]*dz,face[6]*dx+face[7]*dz
  if a>=-.00001 and b>=-.00001 and a+b<=1.00001 then
   local y=oy+face[2]+a*face[8]+b*face[9]
   if not highest or y>highest then highest=y end
  end
 end
 return highest
end

return F
