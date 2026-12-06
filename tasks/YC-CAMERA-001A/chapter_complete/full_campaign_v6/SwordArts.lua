local M={}
local function effect(b,id,a)
 if b.nativeFX then b.nativeFX(id,a) end
end
function M.input(b,i,dt,map,hit)
 local h=b.hero
 if b.phase~="交战" or h.hp<=0 then return end
 if i.skillDash and not h.art and b.clock>=(h.dashArtReady or 0) then
  h.art={name="dash",left=5,targets={},trail=0};h.dashArtReady=b.clock+6
  h.action="Attack01";h.swingSerial=(h.swingSerial or 0)+1;h.struck=true;h.actionAge=0;h.cool=.25
  if b.sound then b.sound("SFX_SPEAR_SWING") end
  effect(b,"combo_heavy",h)
 elseif i.skillWhirl and not h.art and b.clock>=(h.whirlReady or 0) then
  h.art={name="whirl",age=0};h.whirlReady=b.clock+10;h.armorUntil=b.clock+.52
  h.action="Attack01";h.swingSerial=(h.swingSerial or 0)+1;h.actionAge=0;h.cool=.52;h.struck=true
  if b.sound then b.sound("SFX_SPEAR_SWING") end
 end
 local art=h.art
 if not art then return end
 if art.name=="dash" then
  local travel=math.min(art.left,dt*25);local dx,dz=math.sin(h.yaw),math.cos(h.yaw)
  while travel>.0001 do
   local step=math.min(.18,travel);local x,z=h.x+dx*step,h.z+dz*step
   if not map:clear(x,z,h.footY or h.floorY,false,h.x,h.z) then art.left=0;break end
   h.x,h.z=x,z;travel=travel-step;art.left=art.left-step;art.trail=art.trail+step
   for _,e in ipairs(b.enemies) do
    if e.hp>0 and not art.targets[e.id or e] and (e.x-x)^2+(e.z-z)^2<=1.35^2 then
     art.targets[e.id or e]=true;hit(b,h,e,10,false);e.x=e.x+dx*1.15;e.z=e.z+dz*1.15;e.stun=.45;b.heroHits=b.heroHits+1
     effect(b,"hit_heavy",e)
     if b.sound then b.sound("SFX_METAL_CLASH");b.sound("SFX_SHIELD_HIT") end
     if require("Dora").Content:exist("SFX_HEAVY_BOOM.wav") then require("Dora").Audio:play("SFX_HEAVY_BOOM.wav") end
     b.hitStop=.055;b.impact={left=.13,yaw=h.yaw,px=6.5}
     b.popups=b.popups or {};b.popups[#b.popups+1]={x=e.x,y=(e.floorY or 0)+1.30,z=e.z,text="100",crit=true,born=b.clock}
    end
   end
   if art.trail>=1.15 then art.trail=0;if b.visualHit then b.visualHit("trail",h) end;effect(b,"perfect_dodge",h) end
  end
  if art.left<.001 then h.art=nil end
 else
  art.age=art.age+dt
  if not art.released and art.age>=.13 then
   art.released=true;effect(b,"whirlwind",h);effect(b,"combo_heavy",h)
   if b.sound then b.sound("SFX_METAL_CLASH");b.sound("SFX_SHIELD_HIT") end
   if require("Dora").Content:exist("SFX_HEAVY_BOOM.wav") then require("Dora").Audio:play("SFX_HEAVY_BOOM.wav") end
   h.artPosture=9
   for _,e in ipairs(b.enemies) do if e.hp>0 and (e.x-h.x)^2+(e.z-h.z)^2<=4.1^2 then
    hit(b,h,e,12,false);e.stun=.52;b.heroHits=b.heroHits+1
    effect(b,"hit_slash",e)
    local rx,rz=e.x-h.x,e.z-h.z;local rl=math.max(.1,(rx*rx+rz*rz)^.5)
    e.x=e.x+rx/rl*1.35;e.z=e.z+rz/rl*1.35
    b.popups=b.popups or {};b.popups[#b.popups+1]={x=e.x,y=(e.floorY or 0)+1.32,z=e.z,text="120",crit=true,born=b.clock}
   end end
   h.artPosture=nil;b.hitStop=.055;b.impact={left=.13,yaw=h.yaw,px=6}
  end
  if art.age>=.52 then h.art=nil end
 end
end
return M