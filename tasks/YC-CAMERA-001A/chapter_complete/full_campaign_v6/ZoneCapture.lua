local march=require("march")
local C={}
local gate=require("GateDefense")
local function inside(a,point,radius)
 return (a.x-point[1])^2+(a.z-point[2])^2 <= radius*radius
end
function C.reset(b)b.capture={0,0,0} end
function C.step(b,dt)
 for z=1,3 do
  local core=gate.core(b,z,march[z][z].points[1])
  local attackers=0
  for _,e in ipairs(b.enemies) do
   if e.zone==z and e.hp>0 and gate.eligible(b,e) and not e.transit and not e.drop and not e.escaped and inside(e,core,2.3) then
    attackers=attackers+1
   end
  end
  local progress=b.capture[z]
  if attackers>0 or progress>0 then
   local defended=b.hero.hp>0 and inside(b.hero,core,4.8)
   if not defended then
    for _,a in ipairs(b.allies) do
     local u=b.units[a.squad]
     if a.hp>0 and u.zone==z and u.eta<=0 and inside(a,core,4.8) then defended=true;break end
    end
   end
   if attackers==0 or defended then progress=math.max(0,progress-dt*.16)
   else progress=progress+dt*.1*math.min(2,1+.25*(attackers-1)) end
   if progress>=1-1e-9 then
    for _,e in ipairs(b.enemies) do
     if e.zone==z and e.hp>0 and gate.eligible(b,e) and not e.transit and not e.drop and not e.escaped and inside(e,core,2.3) then
      e.hp=0;e.escaped=true;b.escaped=b.escaped+1
     end
    end
    b.breaches[z]=b.breaches[z]+1
    b.zoneLoss[z]=b.zoneLoss[z]+1;b.suppliesLost=b.suppliesLost+1;b.loss=b.loss+1;progress=0
   end
   b.capture[z]=progress
  end
 end
end
return C
