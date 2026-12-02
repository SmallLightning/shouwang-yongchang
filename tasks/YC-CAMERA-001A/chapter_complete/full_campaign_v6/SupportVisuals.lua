local D=require("Dora")
local V=D.Vec3
local M={}
local function visual(field,key,id)
 field.supportParts=field.supportParts or {}
 local n=field.supportParts[key]
 if not n then n=assert(D.Model3D("v6models/"..id..".glb"));field.root:addChild(n);field.supportParts[key]=n end
 n.visible=true;return n
end
function M.update(field,b)
 for _,n in pairs(field.supportParts or {}) do n.visible=false end
 local time=b.clock or 0
 for i,u in ipairs(b.units) do
  if u.drummer and u.count>0 and (u.eta>0 or b.phase=="交战") then
   local p=require("CombatPeople").home(u,1);local f=(time*.85+i*.31)%1
   local n=visual(field,"beat"..i,"beat");n.position=V(p.x,1.35+.16*f,p.z);n.scale=V(.2+f,1,.2+f);n.opacity=1-f
  end
  if u.healAt and time>=u.healAt and time-u.healAt<1 then
   local f=time-u.healAt;local n=visual(field,"heal"..i,"remedy");n.position=V(u.healX,.6+f*.6,u.healZ);n.opacity=1-f
  end
 end
 local index=0
 for _,a in ipairs(b.arrows or {}) do if a.oil then
  index=index+1;local n=visual(field,"oil"..index,"oil");local u=math.min(1,a.t/a.duration)
  n.position=V(a.x+(a.tx-a.x)*u,.85+4.8*u*(1-u),a.z+(a.tz-a.z)*u);n.angleX=u*260
 end end
 local e=b.boss
 if e and e.hp>0 then
  local yaw=e.yaw or 0;local side=.29;local n=visual(field,"sabre","sabre")
  n.position=V(e.x+side*math.cos(yaw),.72+(e.floorY or 0),e.z-side*math.sin(yaw))
  n.angleY=math.deg(yaw)+(e.tellUntil and -36 or 14);n.angleX=e.tellUntil and -38 or 16
  if e.tellUntil and e.tellUntil>time then
   local t=visual(field,"tell","warning");t.position=V(e.x,.12+(e.floorY or 0),e.z);t.angleY=math.deg(yaw);t.opacity=.62+.33*math.sin(time*21)^2
  end
 end
end
return M