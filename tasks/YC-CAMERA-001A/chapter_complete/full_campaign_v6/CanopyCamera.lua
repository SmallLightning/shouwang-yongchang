local data=require("CanopyCameraData")
local Canopy={}
local axes=data.axes
local size=4
local skin=.018
local lens=.13
local grid,empty={},{}
local pad, projected, inverse={},{},{}
local stamp=0

for i,a in ipairs(axes) do
 pad[i]=skin*math.sqrt(a[1]*a[1]+a[2]*a[2]+a[3]*a[3])
end
for _,tree in ipairs(data.trees) do
 local b=tree[1]
 for x=math.floor((b[1]-skin)/size),math.floor((b[2]+skin)/size) do
  local row=grid[x]
  if not row then row={};grid[x]=row end
  for z=math.floor((b[5]-skin)/size),math.floor((b[6]+skin)/size) do
   local list=row[z]
   if not list then list={};row[z]=list end
   list[#list+1]=tree
  end
 end
end

local function interval(bounds,count,far)
 local enter,leave=-math.huge,far
 for i=1,count do
  local low,high=bounds[2*i-1]-pad[i],bounds[2*i]+pad[i]
  local start,reciprocal=projected[i],inverse[i]
  if reciprocal then
   local a,b=(low-start)*reciprocal,(high-start)*reciprocal
   if a>b then a,b=b,a end
   enter,leave=math.max(enter,a),math.min(leave,b)
   if leave<enter or leave<0 then return end
  elseif start<low or start>high then
   return
  end
 end
 return enter
end

function Canopy.limit(x,y,z,dx,dy,dz,distance)
 local ex,ez=x+dx*distance,z+dz*distance
 local minX,maxX=math.floor(math.min(x,ex)/size),math.floor(math.max(x,ex)/size)
 local minZ,maxZ=math.floor(math.min(z,ez)/size),math.floor(math.max(z,ez)/size)
 stamp=stamp+1
 local ready=false
 local far=distance
 for ix=minX,maxX do
  local row=grid[ix]
  if row then
   for iz=minZ,maxZ do
    for _,tree in ipairs(row[iz] or empty) do
     if tree.stamp~=stamp then
      tree.stamp=stamp
      if not ready then
       for i,a in ipairs(axes) do
        projected[i]=x*a[1]+y*a[2]+z*a[3]
        local speed=dx*a[1]+dy*a[2]+dz*a[3]
        inverse[i]=math.abs(speed)>.0000001 and 1/speed or nil
       end
       ready=true
      end
      if interval(tree[1],3,far) then
       for _,part in ipairs(tree[2]) do
        if interval(part,3,far) then
         local enter=interval(part,#axes,far)
         -- The focus can be under an overhanging lobe. Only block a surface
         -- entered on the way to the eye, so it does not trap an orbit inside.
         if enter and enter>=0 then far=math.min(far,math.max(.13,enter-lens)) end
        end
       end
      end
     end
    end
   end
  end
 end
 return far
end

return Canopy
