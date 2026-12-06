local C=require("registry_data")
local paths=require("RendezvousRoutes")
local R={}
function R.key(step,id)
 if step<=4 and id=="farmer" then return "grain_cart" end
 if step==4 and id=="keeper" then return "grain_receiving" end
 if step>=7 and id=="scout" then return "watch_relay" end
 if step>=10 and id=="uncle" then return "riverside_council" end
 if step>=12 and id=="de" then return "night_watch" end
 if step>=13 and id=="pei" then return "assembly" end
end
function R.target(step,id)
 local key=R.key(step,id)
 return key and {point=paths[key].point,name=C.targets[id].name} or C.targets[id]
end
function R.guide(map,key,pause)
 local x,z=map.x,map.y
 local vertices=paths[key].vertices
 local best,cost
 for idx,p in ipairs(vertices) do
  local dx,dz=p[1]-x,p[2]-z
  local d=math.sqrt(dx*dx+dz*dz)
  if d<14 and (not cost or d+p[3]<cost) then
   local n=math.max(1,math.ceil(d/.14));local clear=true
   for j=1,n do
    if pause and j%16==0 then pause() end
    if not map:clear(x+dx*j/n,z+dz*j/n) then clear=false;break end
   end
   if clear then best,cost=idx,d+p[3] end
  end
 end
 if not best then return end
 local points={}
 while best~=0 do local p=vertices[best];points[#points+1]=p;best=p[4] end
 return {points=points,i=1}
end
return R