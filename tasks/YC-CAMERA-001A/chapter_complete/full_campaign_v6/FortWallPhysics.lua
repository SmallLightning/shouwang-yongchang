local surface = require("FortSurface")
local Wall = {}
local bands = {}
local width = 1.35
local function key(x,z) return x*4096+z end
local function add(cell,halfWidth,halfLength,fortHeight)
 local angle=math.rad(cell[3])
 local wall={cell=cell,c=math.cos(angle),s=math.sin(angle),span=halfLength,width=halfWidth,fortHeight=fortHeight}
 local r=math.sqrt(halfWidth^2+halfLength^2)+2
 for x=math.floor((cell[1]-r)/4),math.floor((cell[1]+r)/4) do
  for z=math.floor((cell[2]-r)/4),math.floor((cell[2]+r)/4) do
   local bucket=key(x,z)
   bands[bucket]=bands[bucket] or {}
   table.insert(bands[bucket],wall)
  end
 end
end
for _,cell in ipairs(require("WallCells")) do add(cell,width,cell[4]/2+.10) end
-- Footprints of the four solid lookout towers in the fort mesh.
for _,p in ipairs({{52.13456,19.53210},{156.25683,27.02186},{147.59221,89.87705},{41.41393,103.38798}}) do
 add({p[1],p[2],0},1.90,1.90,3.2)
end
-- Gate piers can be solid at ground level without closing the central opening.
for _,p in ipairs({{148.32650,25.12364,2.87334},{34.65847,101.78217,2.95547},{122.39158,105.67410,10.72793},
 {13.68992,77.78034,14.88215},{162.05495,53.27433,14.64855},{17.32923,55.07172,3.4}}) do
 local nearest=surface.nearest(p[1],p[2],"fort")
 local a=math.rad(nearest[3]);local side=p[3]*.5+.50
 for _,sign in ipairs({-1,1}) do
  add({p[1]+math.sin(a)*side*sign,p[2]+math.cos(a)*side*sign,nearest[3]},1.15,.75,2.7)
 end
end

local empty={}
local function near(x,z) return bands[key(math.floor(x/4),math.floor(z/4))] or empty end
local function localize(w,x,z)
 local dx,dz=x-w.cell[1],z-w.cell[2]
 return w.c*dx-w.s*dz,w.s*dx+w.c*dz
end
local function point(w,a,b)
 return w.cell[1]+w.c*a+w.s*b,w.cell[2]-w.s*a+w.c*b
end
function Wall.deck(stage,x,z,padding)
 local height=stage=="works" and .65 or stage=="raised" and 1.55 or (stage=="fort" or stage=="modern") and 2.25
 if not height then return end
 if math.abs(x-145.4)<=1.35 and z>=25.39 and z<=32.345 then
  return height*math.max(1,math.min(12,1+math.floor((32.345-z)/.38)))/12
 end
 padding=padding or 0
 -- Adjacent wall pieces may overlap. Use the uppermost surface in the overlap.
 local deck,hit
 for _,w in ipairs(near(x,z)) do
  local a,b=localize(w,x,z)
  if not w.fortHeight and math.abs(a)<=width+padding and math.abs(b)<=w.span+padding then
   local h=surface.height(w.cell,stage)
   if h and (not deck or h>deck) then deck,hit=h,w end
  end
 end
 return deck,hit
end

function Wall.solid(stage,x,z,padding)
 local deck,hit=Wall.deck(stage,x,z,.125+(padding or 0))
 if stage=="fort" or stage=="modern" then
  for _,w in ipairs(near(x,z)) do
   if w.fortHeight then
    local a,b=localize(w,x,z)
    local margin=padding or 0
    if math.abs(a)<=w.width+margin and math.abs(b)<=w.span+margin and (not deck or w.fortHeight>deck) then
     deck,hit=w.fortHeight,w
    end
   end
  end
 end
 return deck,hit
end

function Wall.escape(map,stage,x,z,wall,px,pz,deck)
 local function clear(cx,cz)
  return not Wall.solid(stage,cx,cz,.12) and not map:waterAt(cx,cz) and not map:reason(cx,cz,.17)
 end
 -- Moving actors stay on their incoming side. Spawned actors use the closest open face.
 local best,bx,bz=math.huge
 if wall then
  local a,b=localize(wall,x,z)
  local source=px and localize(wall,px,pz)
  local side=(source or a)<0 and -1 or 1
  for _,face in ipairs({side,-side}) do
   for _,along in ipairs({0,.35,-.35,.75,-.75,1.4,-1.4}) do
    local cx,cz=point(wall,face*(wall.width+.31),math.max(-wall.span,math.min(wall.span,b+along)))
    local d=(cx-x)^2+(cz-z)^2+(px and face~=side and 16 or 0)
    if d<best and clear(cx,cz) then bx,bz,best=cx,cz,d end
   end
  end
 end
 if bx then return bx,bz end
 if px and clear(px,pz) then return px,pz end
 for r=1,12 do
  local radius=r*.35
  for j=0,15 do
   local angle=j*math.pi/8
   local cx,cz=x+radius*math.cos(angle),z+radius*math.sin(angle)
   if clear(cx,cz) then return cx,cz end
  end
 end
end

function Wall.ascent(stage,x,z,ground)
 local best,target=1.05^2
 for _,w in ipairs(near(x,z)) do
  local h=not w.fortHeight and surface.height(w.cell,stage)
  local a,b=localize(w,x,z)
  if h and h-ground>.40 and math.abs(b)<w.span-.08 and math.abs(a)>=1.46 then
   local tx,tz=point(w,a<0 and -1.06 or 1.06,b)
   local d=(x-tx)^2+(z-tz)^2
   if d<best and Wall.solid(stage,tx,tz)==h and Wall.deck(stage,tx,tz)==h then best,target=d,{x=tx,z=tz,height=h} end
  end
 end
 return target
end
return Wall
