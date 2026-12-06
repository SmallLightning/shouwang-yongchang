local surface = require("FortSurface")
local stair = require("FortStair")
local Wall = {}
local bands = {}
local contactBands = {}
local vicinityBands = {}
local contactPadding = .35
local vicinityPadding = 1.45
local width = 1.35
local function key(x,z) return x*4096+z end
local function index(grid,wall,minX,maxX,minZ,maxZ)
 for x=minX,maxX do
  for z=minZ,maxZ do
   local k=key(x,z)
   local bucket=grid[k]
   if not bucket then bucket={};grid[k]=bucket end
   bucket[#bucket+1]=wall
  end
 end
end
local function indexFine(grid,size,padding,wall,x0,x1,z0,z1)
 -- Fine cells subdivide the original four-unit buckets. Keep the original
 -- envelope for irregular polygons and the same insertion order for ties.
 local scale=4/size
 local loX,hiX=x0*scale,(x1+1)*scale-1
 local loZ,hiZ=z0*scale,(z1+1)*scale-1
 if not wall.edges then
  local a,b=wall.width+padding,wall.span+padding
  local c,s=math.abs(wall.c),math.abs(wall.s)
  local dx,dz=c*a+s*b+.000001,s*a+c*b+.000001
  local x,z=wall.cell[1],wall.cell[2]
  loX,hiX=math.max(loX,math.floor((x-dx)/size)),math.min(hiX,math.floor((x+dx)/size))
  loZ,hiZ=math.max(loZ,math.floor((z-dz)/size)),math.min(hiZ,math.floor((z+dz)/size))
 end
 index(grid,wall,loX,hiX,loZ,hiZ)
end
local function add(cell,halfWidth,halfLength,fortHeight,edges)
 local angle=math.rad(cell[3])
 local wall={cell=cell,c=math.cos(angle),s=math.sin(angle),span=halfLength,width=halfWidth,
  fortHeight=fortHeight,edges=edges,wing=edges and not fortHeight}
 local r=math.sqrt(halfWidth^2+halfLength^2)+2
 local x0,x1=math.floor((cell[1]-r)/4),math.floor((cell[1]+r)/4)
 local z0,z1=math.floor((cell[2]-r)/4),math.floor((cell[2]+r)/4)
 index(bands,wall,x0,x1,z0,z1)
 indexFine(contactBands,1,contactPadding,wall,x0,x1,z0,z1)
 indexFine(vicinityBands,2,vicinityPadding,wall,x0,x1,z0,z1)
end
for _,cell in ipairs(require("WallCells")) do add(cell,width,cell[4]/2+.10) end
-- Footprints of the four solid lookout towers in the fort mesh.
for _,p in ipairs(require("FortCornerPlatforms")) do
 add({p[1],p[2],0},1.90,1.90,3.2)
end
-- Gate piers can be solid at ground level without closing the central opening.
for _,p in ipairs({{148.32650,25.12364,2.87334},{34.65847,101.78217,2.95547},{122.39158,105.67410,10.72793},
 {17.32923,55.07172,3.4}}) do
 local nearest=surface.nearest(p[1],p[2],"fort")
 local a=math.rad(nearest[3]);local side=p[3]*.5+.50
 for _,sign in ipairs({-1,1}) do
  add({p[1]+math.sin(a)*side*sign,p[2]+math.cos(a)*side*sign,nearest[3]},1.15,.75,2.7)
 end
end

local function addWaterGateOutline(gate,outline,height)
 local r=math.rad(gate.yaw)
 local c,s=math.cos(r),math.sin(r)
 local xmin,xmax,zmin,zmax=math.huge,-math.huge,math.huge,-math.huge
 local world={}
 for i,p in ipairs(outline) do
  local x,z=table.unpack(p)
  xmin,xmax=math.min(x,xmin),math.max(x,xmax)
  zmin,zmax=math.min(z,zmin),math.max(z,zmax)
  world[i]={gate.x+x*c+z*s,gate.z-x*s+z*c}
 end
 local edges={}
 for i,a in ipairs(world) do
  local b=world[i%#world+1]
  local dx,dz=b[1]-a[1],b[2]-a[2]
  local length=math.sqrt(dx*dx+dz*dz)
  if length>.00001 then
   local nx,nz=-dz/length,dx/length
   edges[#edges+1]={nx,nz,nx*a[1]+nz*a[2]}
  end
 end
 local x,z=(xmin+xmax)*.5,(zmin+zmax)*.5
 add({gate.x+x*c+z*s,gate.z-x*s+z*c,gate.yaw},(xmax-xmin)*.5,(zmax-zmin)*.5,height,edges)
end

for _,gate in ipairs(require("WaterGateJunctions")) do
 for _,wing in ipairs(gate.wings) do addWaterGateOutline(gate,wing) end
 for _,pier in ipairs(gate.imposts) do addWaterGateOutline(gate,pier,3.075) end
end

local empty={}
local function near(x,z) return bands[key(math.floor(x/4),math.floor(z/4))] or empty end
local function nearAt(x,z,padding)
 if padding<=contactPadding then return contactBands[key(math.floor(x),math.floor(z))] or empty end
 if padding<=vicinityPadding then return vicinityBands[key(math.floor(x/2),math.floor(z/2))] or empty end
 return near(x,z)
end
local function localize(w,x,z)
 local dx,dz=x-w.cell[1],z-w.cell[2]
 return w.c*dx-w.s*dz,w.s*dx+w.c*dz
end
local function point(w,a,b)
 return w.cell[1]+w.c*a+w.s*b,w.cell[2]-w.s*a+w.c*b
end
local function contains(w,x,z,padding,shorterEnds)
 if w.edges then
  for _,edge in ipairs(w.edges) do
   if x*edge[1]+z*edge[2]<edge[3]-padding then return false end
  end
  return true
 end
 local a,b=localize(w,x,z)
 return math.abs(a)<=w.width+padding and math.abs(b)<=w.span+padding-(shorterEnds or 0)
end
local function deckAt(stage,height,x,z,padding,candidates)
 local stairs=stair.deck(height,x,z)
 if stairs then return stairs end
 local fortified=stage=="fort" or stage=="modern"
 -- Work-in-progress runs end at the shaped cap, 0.016 H past the survey.
 -- Finished walls keep their original overlap at dressed corner joints.
 local shorterEnds=not fortified and .084 or 0
 -- Adjacent wall pieces may overlap. Use the uppermost surface in the overlap.
 local deck,hit
 for _,w in ipairs(candidates) do
  if not w.fortHeight and (not w.wing or fortified) and contains(w,x,z,padding,shorterEnds) then
   local h=w.wing and height or surface.height(w.cell,stage)
   if h and (not deck or h>deck) then deck,hit=h,w end
  end
 end
 return deck,hit
end

function Wall.deck(stage,x,z,padding)
 local height=stair.height(stage)
 if not height then return end
 padding=padding or 0
 return deckAt(stage,height,x,z,padding,nearAt(x,z,padding))
end

function Wall.solid(stage,x,z,padding)
 local height=stair.height(stage)
 if not height then return end
 local margin=padding or 0
 local deckMargin=.125+margin
 local candidates=nearAt(x,z,deckMargin)
 local deck,hit=deckAt(stage,height,x,z,deckMargin,candidates)
 if stage=="fort" or stage=="modern" then
  for _,w in ipairs(candidates) do
   if w.fortHeight then
    if contains(w,x,z,margin) and (not deck or w.fortHeight>deck) then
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
  local h=not w.fortHeight and not w.wing and surface.height(w.cell,stage)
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
