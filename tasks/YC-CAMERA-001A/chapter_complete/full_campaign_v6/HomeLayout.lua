local L={}

-- Maintain the serialized cell order: 32 indoor cells, then 18 outdoor
-- cells. Outdoor furnishing stays east of the central walk and crop beds.
local outdoorX={1.49,2.62,3.75,4.88,6.01,7.14}
local outdoorZ={4.67,5.62,6.57}
local indoorX={-3.94,-2.82,-1.70,-.58,.54,1.66,2.78,3.90}
local indoorZ={-4.43,-3.40,-2.37,-1.34}
L.garden={2.20,5.20,2.85,4.17}
L.pond={endWidth=.086,sideWidth=.094,rim=.170,water=.107}
L.villa={z=-2.45,halfWidth=4.8,halfDepth=2.6,floor=.14,opening=1.06,doorHead=2.13,wallTop=2.503}
L.restaurant={halfWidth=2.75,halfDepth=2.25,floor=.14,roofLift=1.12,
 opening=1.06,doorHead=2.12,wallTop=2.49,thickness=.16}
L.shop={halfWidth=1.8,halfDepth=1.55,floor=.14,
 opening=.738,doorHead=2.04,wallTop=2.448,thickness=.15}
L.gallery={left=-4.9,right=4.9,near=-.05,far=1.15,top=.15,
 coverNear=-.14,coverFar=1.28,coverHigh=2.565,coverLow=2.285,coverHalf=5.07}
L.path={left=-.26,right=.78,near=1.15,far=7.375,top=.075,firstEnd=1.435,spacing=.660,slab=.570,count=10}

function L.floor(building,x,z)
 if math.abs(x)<=building.halfWidth and math.abs(z)<=building.halfDepth then return building.floor end
end

function L.yardFloor(x,z)
 local gallery,path=L.gallery,L.path
 if x>=gallery.left and x<=gallery.right and z>=gallery.near and z<=gallery.far then return gallery.top end
 if x>=path.left and x<=path.right and z>=path.near and z<=path.far then return path.top end
 return L.floor(L.villa,x,z-L.villa.z)
end

-- Solid parts, relative to the scene asset pivot. The entrance openings are
-- the gaps between front wall segments, including the real post dimensions.
L.courtyardWalls={
 {-8,.53,0,.20,1.06,14},{8,.53,0,.20,1.06,14},
 {0,.53,-7.10,16.20,1.06,.20},
 {-4.70,.53,7.10,6.80,1.06,.20},{4.70,.53,7.10,6.80,1.06,.20},
}
L.courtyardCaps={
 {-8,1.071,0,.26,.098,14.20},{8,1.071,0,.26,.098,14.20},
 {0,1.071,-7.10,16,.098,.26},
 {-4.65,1.071,7.10,6.70,.098,.26},{4.65,1.071,7.10,6.70,.098,.26},
}
L.courtyardCapMiters={
 {1,-1},{-1,1},{-1,1},{1,0},{0,-1},
}
L.galleryPosts={}
for _,x in ipairs({-4.50,-2.72,-1.05,1.05,2.72,4.50}) do
 L.galleryPosts[#L.galleryPosts+1]={x,1.18,.75,.14,2.36,.14}
end

local function houseWalls(w,d,t,opening)
 local front=(w+opening)*.5
 return {
  {-w,1.25,0,t,2.50,d*2},{w,1.25,0,t,2.50,d*2},
  {0,1.27,-d,w*2,2.54,t},
  {-front,1.22,d,w-opening,2.44,t},{front,1.22,d,w-opening,2.44,t},
 }
end

L.villaWalls=houseWalls(L.villa.halfWidth,L.villa.halfDepth,.16,L.villa.opening)

local function merchantWalls(room)
 local w,d,h,t=room.halfWidth,room.halfDepth,room.wallTop,room.thickness
 local corner=w+t*.5
 local wing=corner-room.opening
 local center=(corner+room.opening)*.5
 return {
  {-w,h*.5,0,t,h,2*d-t},{w,h*.5,0,t,h,2*d-t},
  {0,h*.5,-d,2*corner,h,t},
  {-center,h*.5,d,wing,h,t},{center,h*.5,d,wing,h,t},
 }
end

L.restaurantWalls=merchantWalls(L.restaurant)
L.shopWalls=merchantWalls(L.shop)

local function wallCross(a,b,edge,y,ty,c,tc,width,floor,top)
 local t=(edge-a)/(b-a)
 local u,v=c+(tc-c)*t,y+(ty-y)*t
 if math.abs(u)<=width+.001 and v>=floor and v<=top then return u,v end
end

-- Only the face crossed by the sightline into the room should become translucent.
function L.wallCutaway(room,x,y,z,tx,ty,tz)
 local w,d=room.halfWidth,room.halfDepth
 if z>d and tz<d then
  local u,v=wallCross(z,tz,d,y,ty,x,tx,w,room.floor,room.wallTop)
  if u and (math.abs(u)>=room.opening or v>=room.doorHead) then return 1 end
 elseif z< -d and tz> -d then
  if wallCross(z,tz,-d,y,ty,x,tx,w,room.floor,room.wallTop) then return 4 end
 end
 if x< -w and tx> -w then
  if wallCross(x,tx,-w,y,ty,z,tz,d,room.floor,room.wallTop) then return 2 end
 elseif x>w and tx<w then
  if wallCross(x,tx,w,y,ty,z,tz,d,room.floor,room.wallTop) then return 3 end
 end
end

function L.verandaOccludes(x,y,z,tx,ty,tz)
 local g=L.gallery
 local slope=(g.coverLow-g.coverHigh)/(g.coverFar-g.coverNear)
 local a=y-g.coverHigh-slope*(z-g.coverNear)
 local b=ty-g.coverHigh-slope*(tz-g.coverNear)
 if a*b>=0 then return false end
 local t=a/(a-b)
 local u,v=x+(tx-x)*t,z+(tz-z)*t
 return math.abs(u)<g.coverHalf and v>g.coverNear and v<g.coverFar
end

local function clearance(part,x,z)
 local dx,dz=math.abs(x-part[1])-part[4]*.5,math.abs(z-part[3])-part[6]*.5
 if dx<=0 and dz<=0 then return math.max(dx,dz) end
 return math.max(0,dx)^2+math.max(0,dz)^2
end

function L.blocked(parts,originX,originZ,x,z,radius,fromX,fromZ)
 x,z=x-originX,z-originZ
 if fromX then fromX,fromZ=fromX-originX,fromZ-originZ end
 local limit=radius*radius
 for _,part in ipairs(parts) do
  local d=clearance(part,x,z)
  if d<limit and (not fromX or d<=clearance(part,fromX,fromZ)) then return true end
 end
 return false
end

function L.cells(x,z)
 local cells={}
 for _,row in ipairs(indoorZ) do for _,column in ipairs(indoorX) do
  cells[#cells+1]={x+column,z+row}
 end end
 for _,row in ipairs(outdoorZ) do for _,column in ipairs(outdoorX) do
  cells[#cells+1]={x+column,z+row}
 end end
 return cells
end

function L.plots(x,z)
 local plots={}
 for i=0,11 do
  plots[#plots+1]={x-6.7+(i%4)*1.76,z+1.72+math.floor(i/4)*1.64}
 end
 return plots
end

return L
