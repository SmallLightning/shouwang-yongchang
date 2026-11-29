local M={}
function M.gain(b,amount)b.spirit=math.min(100,(b.spirit or 0)+amount) end
function M.rally(b)
 if b.phase~="交战" or (b.spirit or 0)<100 then return false end
 b.spirit=0;b.rallyUntil=b.clock+10
 for _,u in ipairs(b.units) do if u.count>0 then u.morale=1 end end
 if b.nativeFX then b.nativeFX("rally_horn",b.hero) end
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
   source.used=true;source.team="device";local n=0
   for _,e in ipairs(b.enemies) do if e.hp>0 and not e.transit and (e.x-source.x)^2+(e.z-source.z)^2<20 then
    require("CombatPeople").deviceHit(b,source,e,kind=="log" and 8 or 11,false);n=n+1 end end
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
