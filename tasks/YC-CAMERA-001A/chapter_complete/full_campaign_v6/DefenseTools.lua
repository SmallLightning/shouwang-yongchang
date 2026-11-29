local M={}
function M.gain(b,amount)b.spirit=math.min(100,(b.spirit or 0)+amount) end
function M.rally(b)
 if b.phase~="交战" or (b.spirit or 0)<100 then return false end
 b.spirit=0;b.rallyUntil=b.clock+10;b.flameAt=b.clock+1.27
 if b.hero and b.hero.hp>0 then b.hero.hp=math.min(b.hero.maxhp or 48,b.hero.hp+18) end
 for _,u in ipairs(b.units) do if u.count>0 then u.morale=u.maxMorale or 1 end end
 for zone=1,3 do
  local stationed=0
  for _,u in ipairs(b.units) do if u.zone==zone and u.eta==0 then stationed=stationed+u.count end end
  if stationed==0 then
   local squad=#b.units+1
   local u={zone=zone,count=5,roster=5,first=#b.allies+1,kind=2,skin=2,eta=0,morale=1,militia=true}
   u.fortStage=b.fortStage;u.fortIndex=squad
   require("FortSurface").bind(u,b.surfaceMap)
   b.units[squad]=u
   for slot=1,u.count do
    local a=require("CombatPeople").home(u,slot)
    a.team="ally";a.squad=squad;a.slot=slot;a.kind=2;a.hp=18;a.maxhp=18;a.yaw=0;a.cool=.12*slot;a.stun=0
    b.allies[#b.allies+1]=a
   end
  end
 end
 if b.nativeFX then b.nativeFX("rally_horn",b.hero);b.nativeFX("rally_flame",b.hero) end
 if b.sound then b.sound("SFX_V3_RALLY") end
 return true
end
function M.place(t,kind)
 local b=t.b;if b.phase=="交战" or b.phase=="结束" or not ({log=true,pot=true,barrier=true})[kind] then return false end
 b.devices=b.devices or {};local z=t.zone;local slot=b.devices[z] or {};b.devices[z]=slot
 if slot[kind] then t.notice="本区已布置此器械";return false end
 local p=t.field.pads[z];local v=require("CombatPeople").bearing[z];local d=kind=="barrier" and 3.5 or 2
 local tool={x=p[1]+d*v[1],z=p[2]+d*v[2],kind=kind}
 if kind~="barrier" and (b.fortHeight or 0)>0 then
  local best=math.huge
  for _,cell in ipairs(require("WallCells")) do
   local dx,dz=cell[1]-tool.x,cell[2]-tool.z
   local distance=dx*dx+dz*dz;local height=t.field.map:elevation(cell[1],cell[2])
   if height>.31 and distance<best then
    best=distance;tool.mountX,tool.mountZ,tool.mountY=cell[1],cell[2],height
   end
  end
 end
 slot[kind]=tool;t.notice=b.zones[z].."已备守具";return true
end
function M.release(t)
 local b=t.b;if b.phase~="交战" then return false end
 local zone=t.zone;if b.heroMode then
  local d=math.huge
  for z,slot in pairs(b.devices or {}) do for _,k in ipairs({"log","pot"}) do local tool=slot[k]
   if tool and not tool.used then local r=((tool.mountX or tool.x)-b.hero.x)^2+((tool.mountZ or tool.z)-b.hero.z)^2+((tool.mountY or 0)-(b.hero.footY or 0))^2;if r<d then d=r;zone=z end end end end
  if d>9 then return false end
 end
 local slot=(b.devices or {})[zone] or {}
 for _,kind in ipairs({"log","pot"}) do local source=slot[kind]
  if source and not source.used then
   if kind=="pot" and b.nativeFX then b.nativeFX("oil_fire",source) end
   local bonus=1;for _,u in ipairs(b.units) do if u.engineer and u.zone==zone and u.count>0 and u.eta==0 then bonus=1.25*(zone==2 and 1.25 or 1) end end
   source.used=true;source.team="device";local n=0
   for _,e in ipairs(b.enemies) do if e.hp>0 and not e.transit and (e.x-source.x)^2+(e.z-source.z)^2<20 then
    require("CombatPeople").deviceHit(b,source,e,(kind=="log" and 8 or 11)*bonus,false);n=n+1 end end
   if b.visualHit then b.visualHit("heavy",source);b.visualHit("spark",source) end
   if b.sound then b.sound("SFX_TRAINING_WOOD") end;t.notice=("守具启用 · 波及 %d 人"):format(n);return true
  end
 end
 return false
end
function M.slow(b,e)
 local trap=b.devices and b.devices[e.zone] and b.devices[e.zone].barrier
 return trap and (e.x-trap.x)^2+(e.z-trap.z)^2<5 and .5 or 1
end
return M
