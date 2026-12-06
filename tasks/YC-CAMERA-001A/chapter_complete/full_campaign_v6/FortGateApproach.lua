-- Ground corridor from the inner apron around the foot of the wall stairs.
local A={}
A.apron={142.89276,30.10587}
A.gate={148.3265,25.12364}
A.bends={{143.35,32.78},{147.30,32.78},{147.47,28.80},{147.94,26.73}}

function A.apply(routes)
 local function same(point,endpoint)
  return point[1]==endpoint[1] and point[2]==endpoint[2]
 end
 for _,row in ipairs(routes) do for _,route in ipairs(row) do
  local points=route.points
  local changed=false
  local i=1
  while i<#points do
   local forward=same(points[i],A.apron) and same(points[i+1],A.gate)
   local reverse=same(points[i],A.gate) and same(points[i+1],A.apron)
   if forward or reverse then
    for j=1,#A.bends do
     table.insert(points,i+j,A.bends[forward and j or #A.bends+1-j])
    end
    i=i+#A.bends
    changed=true
   end
   i=i+1
  end
  if changed then
   local length=0
   for j=2,#points do
    local p,q=points[j-1],points[j]
    length=length+((p[1]-q[1])^2+(p[2]-q[2])^2)^.5
   end
   route.length=length
  end
 end end
 return routes
end

return A
