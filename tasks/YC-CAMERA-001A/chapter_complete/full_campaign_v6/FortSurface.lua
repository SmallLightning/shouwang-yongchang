-- Same section indices, orientation and crown heights as build_walls.py.
local cells=require("WallCells")
local M={}
function M.height(cell,stage)
 local id=cell[5]
 if stage=="works" then if id%3~=1 then return id%2==0 and .65 or .32 end
 elseif stage=="raised" then return id%3==0 and 1.55 or .90
 elseif stage=="fort" or stage=="modern" then return 2.25 end
end
function M.nearest(x,z,stage)
 local best,at=math.huge,nil
 for _,p in ipairs(cells) do
  local d=(p[1]-x)^2+(p[2]-z)^2
  if d<best and M.height(p,stage) then best,at=d,p end
 end
 return at
end
local cache={}
function M.frame(zone,stage)
 if not stage or stage=="open" or stage=="alert" then return end
 local key=stage..zone
 if cache[key] then return cache[key] end
 local p=require("FortMarch")[zone][zone].points[1]
 local cell=M.nearest(p[1],p[2],stage)
 if not cell then return end
 local a=math.rad(cell[3]);local nx,nz=math.cos(a),-math.sin(a)
 if nx*(85-cell[1])+nz*(56-cell[2])<0 then nx,nz=-nx,-nz end
 local f={p[1],p[2],nx,nz,cell};cache[key]=f;return f
end
local bindings=setmetatable({},{__mode="k"})
function M.bind(unit,map)
 if map and not bindings[unit] then bindings[unit]={map=map,positions={}} end
end
local function groundSlot(unit,slot,x,z,f)
 local binding=bindings[unit]
 if not binding then return x,z end
 local key=unit.zone.."/"..(unit.lane or 0)
 local group=binding.positions[key]
 if not group then group={used={},slots={}};binding.positions[key]=group end
 local position=group.slots[slot]
 if position then return position[1],position[2] end
 local map=binding.map
 local scene=map.sceneCollision
 local function place(px,pz)
  if map:waterAt(px,pz) or map:fortDeck(px,pz,.28) or map:reason(px,pz,.27) then return end
  if scene and scene:blocker(px,pz,map:elevation(px,pz),.24,.94) then return end
  for _,p in ipairs(group.used) do if (p[1]-px)^2+(p[2]-pz)^2<.40 then return end end
  local p={px,pz};group.slots[slot]=p;group.used[#group.used+1]=p
  return px,pz
 end
 local px,pz=place(x,z)
 if px then return px,pz end
 for ring=1,32 do
  local distance=ring*.70;local count=math.ceil(6.3*ring)
  for j=0,count-1 do
   local a=j*2*math.pi/count
   local along,across=distance*math.cos(a),distance*math.sin(a)
   px,pz=place(x+along*f[3]+across*f[4],z+along*f[4]-across*f[3])
   if px then return px,pz end
  end
 end
 return x,z
end
function M.stand(u,slot)
 local f=M.frame(u.zone,u.fortStage)
 if not f or u.eta>0 or u.zone==4 then return end
 local kind=u.roles and u.roles[slot] or u.skin or u.kind
 if kind==1 and u.zone==1 then
  local key="posts"..u.fortStage
  if not cache[key] then
   local posts={}
   for _,v in ipairs(cells) do
    local d=(v[1]-f[1])^2+(v[2]-f[2])^2
    if d<23^2 and M.height(v,u.fortStage) and v[6]%6~=0 and v[6]>1 then posts[#posts+1]={d,v} end
   end
   table.sort(posts,function(a,b)return a[1]<b[1] end);cache[key]=posts
  end
  local posts=cache[key]
  if #posts>0 then
   local n=(slot-1)+((u.fortIndex or 1)-1)*11
   local v=posts[1+n%#posts][2];local a=math.rad(v[3]);local side=((math.floor(n/#posts)%3)-1)*.54
   return v[1]+side*math.cos(a),v[2]-side*math.sin(a)
  end
 end
 local column=(slot-1)%6;local row=math.floor((slot-1)/6)
 local side=(u.lane or 0)*1.55+(column-2.5)*.68
 local inset=3.8+row*.72
 return groundSlot(u,slot,f[1]+inset*f[3]+side*f[4],f[2]+inset*f[4]-side*f[3],f)
end
function M.ladderCells(stage)
 local key="ladder"..tostring(stage)
 if cache[key] then return cache[key] end
 local chosen={}
 for _,p in ipairs(cells) do
  if p[5]==(stage=="works" and 3 or 4) and (p[6]==5 or p[6]==10 or p[6]==14) then chosen[#chosen+1]=p end
 end
 cache[key]=chosen;return chosen
end
return M