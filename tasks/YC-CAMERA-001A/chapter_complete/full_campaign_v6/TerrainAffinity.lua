local T={}
T.notes={"正面巷道 · 刀盾、长枪韧性 +20%","侧翼高台 · 弓箭、工兵压制 +25%","水岸截流 · 长枪、弓箭伤害 +20%"}
function T.apply(b,a,target,damage)
 if target.team=="ally" then
  local u=b.units[target.squad]
  if u.eta<=0 and u.zone==1 and (target.skin~=4 and (target.kind==2 or target.kind==3)) then damage=damage/1.20 end
 elseif a.team=="ally" then
  local u=b.units[a.squad]
  if u.eta<=0 and a.skin~=4 then
   if u.zone==2 and (a.kind==1 or a.oil) then damage=damage*1.25
   elseif u.zone==3 and (a.kind==1 or a.kind==2) then damage=damage*1.20 end
  end
 end
 return damage
end
function T.count(b,z)
 local foot,bow,ladder=0,0,0
 local live=b.phase=="交战"
 if live then
  for _,e in ipairs(b.enemies) do if e.hp>0 and e.zone==z then
   if e.transit=="ladder" then ladder=ladder+1 elseif e.kind==1 then bow=bow+1 else foot=foot+1 end
  end end
 else
  local weak=require("SiegePlay").weak(b)
  local n=3*(2+b.wave+(z==weak and 2 or 0))
  local offset=3*((z-1)*(2+b.wave)+(weak<z and 2 or 0))
  for slot=1,n do
   if slot%4==0 then bow=bow+1
   elseif z==1 and (b.fortHeight or 0)>0 and (b.day or 1)>=4 and (offset+slot)%2==1 then ladder=ladder+1
   else foot=foot+1 end
  end
 end
 return foot,bow,ladder
end
function T.brief(b,z)
 local foot,bow,ladder=T.count(b,z);local live=b.phase=="交战"
 return ("%s　%s\n步卒 %d　弓手 %d　云梯手 %d\n%s"):format(b.zones[z],live and "现场敌情" or "首批来敌预计",foot,bow,ladder,T.notes[z])
end
function T.support(b,allies,enemies)
 if b.clock<(b.supportAt or 0) then return end
 b.supportAt=b.clock+2.8
 for i,u in ipairs(b.units) do
  if u.zone<=3 and u.eta<=0 and u.count>0 and (u.medical or u.engineer) then
   local anchor,wounded
   for _,a in ipairs(allies[u.zone]) do if a.squad==i then
    anchor=anchor or a
    if a.hp<a.maxhp and (not wounded or a.hp/a.maxhp<wounded.hp/wounded.maxhp) then wounded=a end
   end end
   if u.medical and wounded then wounded.hp=math.min(wounded.maxhp,wounded.hp+1.5);u.healAt=b.clock;u.healX=wounded.x;u.healZ=wounded.z end
   if anchor and u.engineer then
    local best,r=nil,12^2
    for _,e in ipairs(enemies[u.zone]) do local d=(anchor.x-e.x)^2+(anchor.z-e.z)^2
     if d<r then r=d;best=e end
    end
    if best then
     local source={x=anchor.x,z=anchor.z,team="ally",squad=i,oil=true,floorY=anchor.floorY}
     b.arrows[#b.arrows+1]={source=source,target=best,x=source.x,z=source.z,tx=best.x,tz=best.z,t=0,duration=.65,oil=true,fire=true}
    end
   end
  end
 end
end
return T