-- Civil ferry motion along the surveyed centreline. The route remains inside
-- the two water gates. Only the time parameter and the heading are derived here.
local points=require("RiverTrack")
local Route={}
local distances={0}
for index=2,#points do
 local from,to=points[index-1],points[index]
 distances[index]=distances[index-1]+math.sqrt((to[1]-from[1])^2+(to[2]-from[2])^2)
end

local function distanceAtStation(station)
 local index=math.floor(station)
 local fraction=station-index
 return distances[index]+(distances[index+1]-distances[index])*fraction
end

local function oldStation(progress)
 return 1+(#points-2)*progress
end

local first=distanceAtStation(oldStation(.08))
local last=distanceAtStation(oldStation(.92))
local initial=distanceAtStation(oldStation(.5+.42*math.sin(-.34)))
local center=(first+last)/2
local radius=(last-first)/2
local offset=math.asin((initial-center)/radius)
local period=2*math.pi
local tangentSpan=.70

local function positionAt(distance)
 local lo,hi=1,#distances
 while hi-lo>1 do
  local mid=(lo+hi)//2
  if distances[mid]<=distance then lo=mid else hi=mid end
 end
 local a,b=points[lo],points[hi]
 local f=(distance-distances[lo])/(distances[hi]-distances[lo])
 return a[1]+(b[1]-a[1])*f,a[2]+(b[2]-a[2])*f
end

function Route.pose(seconds)
 local phase=(seconds*.048+offset)%period
 local distance=center+radius*math.sin(phase)
 local x,z=positionAt(distance)
 local ax,az=positionAt(distance-tangentSpan)
 local bx,bz=positionAt(distance+tangentSpan)
 return x,z,math.deg(math.atan(bx-ax,bz-az)),phase
end

return Route
