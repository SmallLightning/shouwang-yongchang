local D=require("Dora")
local March=require("march")
local Siege=require("SiegePlay")
local defense=require("DefenseTools")
local terrain=require("TerrainAffinity")
local P={}
local gate=require("GateDefense")
local walls=require("FortWallPhysics")
local arch=require("StoneArch")
local westBridge=require("WestBridge")
P.bearing={{.88,-.47},{-.64,.77},{-.30,-.954}}
local function clone(o)
 if type(o)~="table" then return o end
 local copy={};for k,v in pairs(o) do if k~="target" then copy[k]=clone(v) end end;return copy
end
local function dist(a,b)return ((a.x-b.x)^2+(a.z-b.z)^2)^.5 end
-- Preserve stable actor ordering for tied targets. Build each zone's candidate list once per step.
local function closest(a,zone)
 local best,d2=nil,math.huge
 for _,other in ipairs(zone) do
  if other.hp>0 then
   local dx,dz=a.x-other.x,a.z-other.z;local squared=dx*dx+dz*dz
   if squared<d2 then best,d2=other,squared end
  end
 end
 return best,math.sqrt(d2)
end
local function head(a,b)
 a.yaw=math.atan(b.x-a.x,b.z-a.z)
end
local function toward(a,b,speed,dt)
 local d=dist(a,b);if d<.025 then return end
 head(a,b);local f=math.min(1,dt*speed/d);a.x=a.x+(b.x-a.x)*f;a.z=a.z+(b.z-a.z)*f
end
local function sound(b,id)
 if b.sound then b.sound(id) end
end
local function unsupportedWater(map,x,z)
 return map and map:waterAt(x,z) and map:bridgeHeight(x,z)<=0
end

function P.home(u,slot,map)
 local gx,gz=require("FortSurface").stand(u,slot);if gx then return {x=gx,z=gz} end
 local p=March[u.zone][u.zone].points[1];local x,z=p[1],p[2]
 if u.eta>0 then
  -- Keep the rear ranks on the same polyline, even when the column bends
  -- onto a bridge. Narrow to three files and close ranks at the destination.
  local row=math.floor((slot-1)/3)
  local spacing=.46*math.min(1,u.eta/2)
  local progress=math.max(0,(1-u.eta/u.duration)*u.path.length-row*spacing)
  local side=((slot-1)%3-1)*.56
  local points=u.path.points
  for i=2,#points do
   local a,n=points[i-1],points[i]
   local dx,dz=n[1]-a[1],n[2]-a[2]
   local len=(dx*dx+dz*dz)^.5
   if len>0 and (progress<=len or i==#points) then
    local f=math.min(1,progress/len)
    x,z=a[1]+dx*f,a[2]+dz*f
    local px,pz=x+side*dz/len,z-side*dx/len
    if westBridge.near(x,z) then px,pz=x+side*.4*dz/len,z-side*.4*dx/len end
    if not unsupportedWater(map,px,pz) then x,z=px,pz end
    return {x=x,z=z}
   end
   progress=progress-len
  end
 end
 local v=P.bearing[u.zone] or {0,1};local lateral=(u.lane or 0)+((slot-1)%3-1)*.75;local row=.45-math.floor((slot-1)/3)*.85
 x,z=x+lateral*v[2]+row*v[1],z-lateral*v[1]+row*v[2]
 if u.zone==1 and (not u.fortStage or u.fortStage=="open" or u.fortStage=="alert") then
  local along,across=arch.localPoint(x,z)
  if math.abs(along)<arch.half and math.abs(across)<3.5 then
   x,z=arch.world(along,math.max(-1.72,math.min(1.72,across)))
  end
 end
 return {x=x,z=z}
end
function P.init(b)
 b.spirit=0;b.devices={};b.spawnedTotal=0
 b.allies={};b.enemies={};b.arrows={};b.kills=0;b.escaped=0;b.shots=0;b.impacts=0;b.blocks=0;b.heroHits=0;b.zoneLoss={0,0,0}
 local p=March[1][1].points[1]
 b.hero={x=p[1],z=p[2],hp=48,maxhp=48,yaw=0,cool=0,stun=0,actionAge=0,guard=false,action="Grip",team="hero"}
 P.rebuildAllies(b)
end
function P.rebuildAllies(b)
 b.allies={}
 for i,u in ipairs(b.units) do
  u.first=#b.allies+1;u.roster=u.count
  for slot=1,u.count do
   local a=P.home(u,slot)
   if b.surfaceMap then a.floorY=b.surfaceMap:elevation(a.x,a.z) end
   a.team="ally";a.squad=i;a.slot=slot;a.hp=27;a.maxhp=27;a.skin=u.roles and u.roles[slot] or u.skin;a.kind=a.skin==4 and 2 or a.skin or u.kind;a.yaw=0;a.cool=slot*.11;a.stun=0
   b.allies[#b.allies+1]=a
  end
 end
end
local saved={"spirit","devices","spawnedTotal","units","allies","hero","loss","aid","wounded","suppliesLost","rescued","kills","escaped","zoneLoss","shots","impacts","blocks","heroHits"}
function P.ground(b)
 if b.surfaceMap and b.boundUnits~=b.units then
  b.boundUnits=b.units
  for j,u in ipairs(b.units) do u.fortIndex=j;u.fortStage=b.fortStage;require("FortSurface").bind(u,b.surfaceMap) end
 end
 local map=b.surfaceMap
 if not map then return end
 local scene=map.sceneCollision
 local function againstScene(a,px,pz)
  if px and scene and (a.x~=px or a.z~=pz) then
   local foot=a.bridgeFootY or a.floorY or map:elevation(a.x,a.z)
   a.x,a.z=scene:constrain(px,pz,a.x,a.z,foot,.24,.94)
  end
 end
 local function marchFoot(a,x,z)
  if a.team~="ally" then return x,z end
  local marching=b.units[a.squad].eta>0
  local wasMarching=a.wasMarching
  a.wasMarching=marching or nil
  if (marching or wasMarching) and a.sceneX and unsupportedWater(map,x,z) then
   return a.sceneX,a.sceneZ
  end
  return x,z
 end
 if (b.fortHeight or 0)<=0 then
  for _,team in ipairs({b.allies,b.enemies}) do
   for _,a in ipairs(team) do
    if a.hp>0 and not a.transit and not a.drop then
     againstScene(a,a.sceneX,a.sceneZ)
     a.x,a.z=marchFoot(a,a.x,a.z)
     local height=arch.support(a.x,a.z)
     if height or a.onStoneArch then a.floorY=height or 0 end
     a.onStoneArch=height~=nil
     -- The low western bridge needs foot contact without activating the
     -- raised-position damage and ranged bonuses tied to floorY.
     a.bridgeFootY=nil
     if westBridge.near(a.x,a.z) then
      local west,id=map:bridgeHeight(a.x,a.z)
      if id=="second_bridge" then a.bridgeFootY=west end
     end
     a.sceneX,a.sceneZ=a.x,a.z
    else
     a.sceneX,a.sceneZ=nil,nil
     if a.transit then a.bridgeFootY=nil end
    end
   end
  end
  return
 end
 local stage=b.fortStage
 local function support(a)
  if a.hp<=0 or a.transit or a.drop then
   a.sceneX,a.sceneZ=nil,nil
   if a.transit then a.bridgeFootY=nil end
   return
  end
  againstScene(a,a.sceneX,a.sceneZ)
  local x,z=a.x,a.z
  local px,pz=a.groundX,a.groundZ
  if x==px and z==pz and a.floorY==a.groundY then return end
  a.bridgeFootY,a.onStoneArch=nil,nil
  if px then
   local stopX,stopZ=gate.blocked(b,px,pz,x,z,a.floorY or 0)
   if stopX then x,z=stopX,stopZ end
  end
  local solid,cell=walls.solid(stage,x,z)
  if solid and (a.floorY or 0)<solid-.12 then
   x,z=walls.escape(map,stage,x,z,cell,px,pz)
   if x then
    b.wallCorrections=(b.wallCorrections or 0)+1
   else
    -- The safe assembly point is used only if both faces and the previous point are inaccessible.
    local fallback=March[a.team=="ally" and 4 or a.zone][a.team=="ally" and 4 or a.zone].points[1]
    x,z=walls.escape(map,stage,fallback[1],fallback[2])
    if not x then return end
   end
  end
  local height=walls.deck(stage,x,z)
  local safeX,safeZ=marchFoot(a,x,z)
  if safeX~=x or safeZ~=z then
   x,z=safeX,safeZ;height=walls.deck(stage,x,z);solid=walls.solid(stage,x,z)
  end
  a.x,a.z=x,z
  a.floorY=height or (solid and (a.floorY or 0)>=solid-.12 and solid) or arch.support(x,z) or map:elevation(x,z)
  if not height and not solid and westBridge.near(x,z) then
   local visual,id,previous=map:bridgeHeight(x,z)
   if id=="second_bridge" then a.bridgeFootY,a.floorY=visual,previous end
  end
  a.wallAdjacent=height~=nil or walls.deck(stage,x,z,1.45)~=nil
  a.groundX,a.groundZ,a.groundY=x,z,a.floorY
  a.sceneX,a.sceneZ=x,z
 end
 for _,a in ipairs(b.allies) do support(a) end
 for _,a in ipairs(b.enemies) do support(a) end
end

function P.capture(b)
 if b.savedWave==b.wave then return end
 b.savedWave=b.wave;gate.snapshot(b)
 for _,a in ipairs(b.allies) do if a.hp==0 then a.deadAt=-100 end end
 b.checkpoint={};for _,k in ipairs(saved) do b.checkpoint[k]=clone(b[k]) end
end
local function reinforce(b)
 local z=b.column%3==0 and Siege.weak(b) or (b.column+b.wave-2)%3+1
 local first=#b.enemies+1
 local p=March[z][z].points[1];local v=P.bearing[z]
 for j=1,3*(2+(b.column%3==0 and 1 or 0)) do
  local d=9+j*.7;local side=(j-2)*.83;local hp=(10+b.wave)*1.5
  b.serial=b.serial+1;b.spawnedTotal=b.spawnedTotal+1
  b.enemies[#b.enemies+1]={id=b.serial,team="enemy",zone=z,kind=(b.column+j)%4==0 and 1 or 2,
   x=p[1]+v[1]*d+v[2]*side,z=p[2]+v[2]*d-v[1]*side,yaw=math.atan(-v[1],-v[2]),hp=hp,maxhp=hp,stun=0,cool=.1*j}
 end
 if b.column==8 and b.wave==3 and b.wave==b.waves then
  local e=b.enemies[first];e.boss=true;e.kind=2;e.hp=52;e.maxhp=52;e.posture=20;e.enteredAt=b.clock;b.boss=e
 end
 if z==3 then Siege.embark(b,first) end
 b.column=b.column+1
end
function P.start(b)
 b.hero.art=nil;b.hero.armorUntil=nil;b.hero.dashArtReady=nil;b.hero.whirlReady=nil;b.hero.parryUntil=nil
 require("ZoneCapture").reset(b)
 P.capture(b)
 for _,a in ipairs(b.allies) do if a.hp>0 and b.units[a.squad].medical then a.hp=math.min(a.maxhp,a.hp+5) end end
 b.supportAt=1;b.execution=nil;b.impact=nil;b.boss=nil;b.rallyUntil=0;b.enemies={};b.arrows={};b.pressure={0,0,0};b.lastContact={};b.breaches={0,0,0};b.cooldown=0;b.clock=0;b.phase="交战"
 b.spawnedTotal=(b.spawnedTotal or 0)+3*(3*(2+b.wave)+2);b.column=1;b.serial=1000;b.hitStop=0
 local threat=Siege.weak(b)
 for z=1,3 do
  local p=March[z][z].points[1];local v=P.bearing[z]
  for slot=1,3*(2+b.wave+(z==threat and 2 or 0)) do
   local offset=((slot-1)%3-1)*.88;local d=5+math.floor((slot-1)/3)*1.4
   b.enemies[#b.enemies+1]={id=#b.enemies+1,team="enemy",zone=z,kind=slot%4==0 and 1 or 2,
    x=p[1]+v[1]*d+v[2]*offset,z=p[2]+v[2]*d-v[1]*offset,yaw=math.atan(-v[1],-v[2]),hp=(10+b.wave)*1.5,maxhp=(10+b.wave)*1.5,stun=0,cool=slot*.12}
   b.pressure[z]=b.pressure[z]+1
  end
 end
 Siege.start(b)
end
function P.rewind(b)
 if b.phase~="交战" or b.rewound==b.wave or not b.checkpoint then return false end
 require("ZoneCapture").reset(b)
 local oldHero=b.hero
 if b.nativeFX then b.nativeFX("jade_converge",oldHero) end
 if b.visualHit then b.visualHit("jade",oldHero) end
 for _,k in ipairs(saved) do b[k]=clone(b.checkpoint[k]) end
 gate.restore(b)
 b.rewound=b.wave;b.phase="部署";b.orders=2;b.pressure={0,0,0};b.enemies={};b.arrows={};b.lastContact={};b.clock=0
 sound(b,"SFX_REWIND_START");sound(b,"SFX_JADE_MUSIC_RELEASE");return true
end
local function hit(b,a,target,damage,shield)
 if target.hp<=0 then return end
 if b.boss and b.boss.duel and b.heroMode and b.boss.hp>0 then
  if target==b.boss and a.team~="hero" or target==b.hero and a.team=="enemy" and a~=b.boss then return end
 end
 damage=terrain.apply(b,a,target,damage)
 if target.boss and target.posture>0 then
  local force=a.artPosture or a.team=="hero" and a.chain==4 and 8 or a.team=="hero" and (a.mult or 1)>1 and 6 or 1
  if a.team=="ally" then target.underPressure=true end
  if force>=6 then target.guardOpening=true end
  local exposed=target.guardOpening
  target.posture=math.max(exposed and 0 or 1,target.posture-force)
  if target.posture==0 then
   if b.nativeFX then b.nativeFX("boss_break",target) end
   if D.Content:exist("SFX_HEAVY_BOOM.wav") then D.Audio:play("SFX_HEAVY_BOOM.wav") end
   b.popups=b.popups or {};b.popups[#b.popups+1]={x=target.x,y=(target.floorY or 0)+1.6,z=target.z,text="破架!",crit=true,born=b.clock}
   b.execution={left=1,x=target.x,z=target.z,yaw=a.yaw or 0}
   damage=damage+target.maxhp*.36;defense.gain(b,100)
  end
  damage=damage*(target.posture>0 and .58 or 1.4)
  if target.posture>0 then damage=math.min(damage,math.max(0,target.hp-1)) end
 end
 if a.team~="hero" and a.team~="device" then damage=damage*.575 end
 if a.team=="ally" then damage=damage*(1+math.min(.25,(b.units[a.squad].experience or 0)*.0125)) end
 if target.team=="ally" then damage=damage/(1+math.min(.25,(b.units[target.squad].experience or 0)*.0125)) end
 if target.team=="hero" then
  if (target.parryUntil or -1)>=b.clock and target.guard and (a.x-target.x)*math.sin(target.yaw)+(a.z-target.z)*math.cos(target.yaw)>0 then
   target.parryUntil=nil;a.stun=.45;b.blocks=b.blocks+1;defense.gain(b,8);sound(b,"SFX_METAL_CLASH")
   sound(b,"SFX_SWORD_PARRY")
   if b.visualHit then b.visualHit("spark",target) end;return
  end
  if (target.dash or 0)>0 then return end
  if target.guard and math.cos(target.yaw)*(a.z-target.z)+math.sin(target.yaw)*(a.x-target.x)>0 then
   if b.visualHit then b.visualHit("spark",target) end
   damage=damage*.18;b.blocks=b.blocks+1;sound(b,"SFX_METAL_CLASH")
  else
   damage=damage*.68
  end
 elseif shield and target.kind==3 then damage=damage*.55;sound(b,"SFX_SHIELD_HIT") end
 if target.team=="ally" and b.units[target.squad].engineer and (b.fortHeight or 0)>0 then damage=damage/1.12 end
 if target.team=="ally" and b.units[target.squad].medical then damage=damage*.86 end
 if target.team=="ally" and (target.floorY or 0)>0 and a.team=="enemy" then damage=damage*.79 end
 if a.team=="ally" and target.team=="enemy" then defense.gain(b,.36);local u=b.units[a.squad];u.experience=(u.experience or 0)+.015 end
 target.hp=math.max(0,target.hp-damage);if (target.armorUntil or -1)<b.clock then target.stun=.18 end;target.hitAt=b.clock
 local d=math.max(.1,dist(a,target))
 if target.team=="enemy" then target.x=target.x+.18*(target.x-a.x)/d;target.z=target.z+.18*(target.z-a.z)/d end
 if target.hp==0 then
  target.deadAt=b.clock
  if target.team=="enemy" then b.kills=b.kills+1;defense.gain(b,target.boss and 100 or 2)
  elseif target.team=="ally" then
   local u=b.units[target.squad];u.count=u.count-1;u.morale=math.max(.45,u.morale-.055);b.wounded=b.wounded+1;b.loss=b.loss+1
  end
 end
end
P.deviceHit=hit
local function attack(b,a,target,dt,morale)
 if a.boss and b.heroMode and target==b.hero and dist(a,target)<2.1 then
  if not a.tellUntil and a.cool<=0 then a.tellUntil=b.clock+.64;a.tellSerial=(a.tellSerial or 0)+1;sound(b,"SFX_ANTICIPATE") end
  if a.tellUntil and b.clock<a.tellUntil then a.target=target;head(a,target);return end
  if a.tellUntil then a.tellUntil=nil end
 end
 a.target=target;local ranged=a.kind==1
 local reach=ranged and ((a.floorY or 0)>0 and 12 or 7.6) or a.kind==2 and 1.65 or 1.18
 if dist(a,target)>reach then toward(a,target,a.team=="enemy" and 1.45*defense.slow(b,a) or 1.85,dt);return end
 head(a,target)
 if a.cool>0 then return end
 local inspired=a.team=="ally" and (b.rallyUntil or 0)>b.clock
 a.cool=(inspired and .57 or 1)*(ranged and 1.35 or 1.04)/morale;a.attackAt=b.clock
 if ranged then
  local length=dist(a,target)
  if inspired then b.rallyShots=(b.rallyShots or 0)+1 end
  b.arrows[#b.arrows+1]={x=a.x,z=a.z,tx=target.x,tz=target.z,t=0,duration=math.max(.16,length/10),fire=inspired,source=a,target=target}
  b.shots=b.shots+1
  local nearHero=b.hero and dist(a,b.hero)<=12.5
  if nearHero and (b.clock-(b.lastBowSfx or -9))>=.48 then
   b.lastBowSfx=b.clock
   sound(b,"SFX_ARROW_RELEASE")
  end
 else
  hit(b,a,target,a.team=="enemy" and 3.5 or 4,true)
  local nearHero=b.hero and dist(a,b.hero)<=12.5
  if nearHero and (b.clock-(b.lastMeleeSfx or -9))>=.26 then
   b.lastMeleeSfx=b.clock
   sound(b,a.kind==2 and "SFX_SPEAR_SWING" or "SFX_METAL_CLASH")
  end
 end
end
function P.heroInput(b,i,yaw,dt,map)
 local h=b.hero
 if not b.heroMode or b.phase=="结束" or h.hp<=0 then h.guard=false;return end
 local dx,dz=i.right or 0,i.forward or 0;local n=math.max(1,(dx*dx+dz*dz)^.5)
 local x,z=(dx*math.cos(yaw)-dz*math.sin(yaw))/n,(-dx*math.sin(yaw)-dz*math.cos(yaw))/n
 local engaged=b.phase=="交战"
 if x~=0 or z~=0 then h.yaw=math.atan(x,z) end
 if engaged and i.guard and not h.guard then h.parryUntil=b.clock+.16 end
 h.guard=engaged and i.guard and (h.dash or 0)<=0
 h.dashCD=math.max(0,(h.dashCD or 0)-dt);h.dash=math.max(0,(h.dash or 0)-dt)
 h.bonus=math.max(0,(h.bonus or 0)-dt)
 if i.roll and h.dashCD==0 then
  local imminent=false
  for _,a in ipairs(b.arrows) do if a.target==h and a.duration-a.t<=.34 then imminent=true end end
  for _,e in ipairs(b.enemies) do if e.hp>0 and e.target==h and e.kind~=1 and ((e.tellUntil and e.tellUntil-b.clock<=.34) or (not e.tellUntil and e.cool>=0 and e.cool<=.34)) and e.stun==0 and dist(e,h)<1.65 then imminent=true end end
  h.dash=.16;h.dashCD=.62;h.action="Dodge";h.actionAge=0
  if imminent then defense.gain(b,34);b.slow=.25;h.bonus=2;h.perfect=(h.perfect or 0)+1
   if b.nativeFX then b.nativeFX("perfect_dodge",h) end; sound(b,"SFX_JADE_RELEASE");if b.visualHit then b.visualHit("dodge",h) end
  elseif b.visualHit then b.visualHit("trail",h) end
 end
 if engaged and (h.art or i.skillDash or i.skillWhirl) then
  require("SwordArts").input(b,i,dt,map,hit);if h.art then return end
 end
 if engaged and i.strike then h.buffer=.22 else h.buffer=math.max(0,(h.buffer or 0)-dt) end
 if engaged and h.buffer>0 and h.cool<=0 and h.dash<=0 then
  h.chain=b.clock-(h.lastStrike or -10)<1.05 and (h.chain or 0)%4+1 or 1
  h.thrust=h.chain==3 and (i.forward or 0)>.45;h.lastStrike=b.clock;h.swingSerial=(h.swingSerial or 0)+1;h.buffer=0
  h.chainWindow=(h.chainWindow or 0)+1;h.action="Attack01";h.actionAge=0;h.cool=h.chain==4 and .64 or .34;h.struck=false;h.mult=h.bonus>0 and 2 or 1;h.bonus=0
  sound(b,"SFX_SPEAR_SWING")
  if b.nativeFX then b.nativeFX("slash",h,true) end
 end
 if h.dash>0 then h.action="Dodge"
 elseif h.guard then h.action="Block"
 elseif h.action~="Attack01" or h.cool<=0 then h.action=h.guard and "Block" or (dx~=0 or dz~=0) and (i.run and "Run" or "Walk") or "Grip" end
 local speed=h.guard and h.action~="Attack01" and 1.1 or i.run and 5 or 2.45
 if h.dash>0 then x,z=math.sin(h.yaw),math.cos(h.yaw);speed=10.2 end
 local lunge=h.thrust and h.action=="Attack01" and h.actionAge<.16 and 2.8*dt or 0
 local nx,nz=h.x+x*speed*dt+lunge*math.sin(h.yaw),h.z+z*speed*dt+lunge*math.cos(h.yaw)
 local scene=map.sceneCollision
 local foot=h.footY or h.floorY or map:elevation(h.x,h.z)
 local underArch=foot<.45 and (map:bridgeHeight(nx,h.z)>0 or map:bridgeHeight(h.x,nz)>0)
 local headroom=underArch and .68 or 1
 if scene then nx=scene:constrain(h.x,h.z,nx,h.z,foot,.27,headroom) end
 if map:clear(nx,h.z,foot,false,h.x,h.z) and (not map:waterAt(nx,h.z) or map:bridgeHeight(nx,h.z)>0) then h.x=nx end
 if scene then local _,stop=scene:constrain(h.x,h.z,h.x,nz,foot,.27,headroom);nz=stop end
 if map:clear(h.x,nz,foot,false,h.x,h.z) and (not map:waterAt(h.x,nz) or map:bridgeHeight(h.x,nz)>0) then h.z=nz end
end
function P.strike(b)
 local h=b.hero
 if h.action~="Attack01" or h.struck or h.hp<=0 then return end
 h.struck=true
 local landed,landedHeavy,landedGuard,landedKill=false,false,false,false
 for _,e in ipairs(b.enemies) do if e.hp>0 and dist(h,e)<(h.chain==4 and 3.05 or h.thrust and 2.65 or 2.22) and (e.x-h.x)*math.sin(h.yaw)+(e.z-h.z)*math.cos(h.yaw)>-.16 then
  local guarding=e.kind==2 and (e.brokenUntil or 0)<=b.clock and e.stun==0
  local heavy=h.chain==4
  local damage=heavy and 8.9 or 3.45
  if guarding then
   if heavy then e.brokenUntil=b.clock+1;damage=damage+2.25
   else damage=damage*.72 end
  end
  if heavy and h.lastSpirit~=h.chainWindow then defense.gain(b,24);h.lastSpirit=h.chainWindow end
  local dealt=damage*(h.mult or 1)
  local wasAlive=e.hp>0
  hit(b,h,e,dealt,false);b.hitStop=heavy and .068 or .042;b.impact={left=.13,yaw=h.yaw,px=heavy and 7.5 or 3.5}
  landed=true;landedHeavy=landedHeavy or heavy;landedGuard=landedGuard or guarding
  if wasAlive and e.hp<=0 then landedKill=true end
  if b.nativeFX then b.nativeFX(heavy and "hit_heavy" or "hit_slash",e,not heavy) end
  b.popups=b.popups or {};local crit=heavy or (h.mult or 1)>1
  b.popups[#b.popups+1]={x=e.x,y=(e.floorY or 0)+1.25,z=e.z,text=tostring(math.floor(dealt*10+.5)),crit=crit,born=b.clock}
  local kb=heavy and 1.35 or .42
  e.x=e.x+math.sin(h.yaw)*kb;e.z=e.z+math.cos(h.yaw)*kb;e.flashUntil=b.clock+.16;e.stun=.48;b.heroHits=b.heroHits+1
  for _,u in ipairs(b.units) do if u.zone==e.zone and u.eta<=0 then u.morale=math.min(u.maxMorale or 1.12,u.morale+.023) end end
 end end
 if landed then
  if landedHeavy and D.Content:exist("SFX_HEAVY_BOOM.wav") then D.Audio:play("SFX_HEAVY_BOOM.wav") end
  if landedGuard then
   sound(b,"SFX_SWORD_PARRY")
  else
   sound(b,"SFX_METAL_CLASH")
   sound(b,"SFX_SHIELD_HIT")
  end
  if landedKill then sound(b,"SFX_SWORD_PARRY") end
 end
end
function P.aid(b,z)
 if b.phase~="交战" or b.cooldown>0 then return false end
 for _,e in ipairs(b.enemies) do if e.zone==z and e.hp>0 then
  hit(b,b.hero,e,1.75,false);b.cooldown=1.65;b.aid=b.aid+1;return true
 end end
 return false
end
-- Keep melee ranks individually legible even when two agents lock the same target.
local function separate(list,dt)
 -- Compare only neighbours within one cell of the current soldier.
 local cells={}
 for _,a in ipairs(list) do if a.hp>0 and not a.transit and not a.drop then
  local ix,iz=math.floor(a.x),math.floor(a.z)
  for x=ix-1,ix+1 do for z=iz-1,iz+1 do
   local cell=cells[x*4096+z]
   if cell then for _,other in ipairs(cell) do if not a.zone or a.zone==other.zone then
    local dx,dz=a.x-other.x,a.z-other.z
    local d2=dx*dx+dz*dz
    if d2<.48^2 then
     local d=math.sqrt(d2);local push=math.min(.075,(.48-d)*dt*5)
     if d<.001 then dx,dz=1,0 else dx,dz=dx/d,dz/d end
     a.x,a.z=a.x+dx*push,a.z+dz*push
     other.x,other.z=other.x-dx*push,other.z-dz*push
    end
   end end end
  end end
  local key=math.floor(a.x)*4096+math.floor(a.z);local cell=cells[key] or {}
  cell[#cell+1]=a;cells[key]=cell
 end end
end
local function advance(b,dt)
 b.clock=b.clock+dt;Siege.step(b,dt)
 if b.column<=8 and b.clock>=b.column*4 then
  for j=#b.enemies,1,-1 do local e=b.enemies[j];if e.hp<=0 and (e.escaped or b.clock-(e.deadAt or 0)>1) then table.remove(b.enemies,j) end end
  reinforce(b)
 end
 b.cooldown=math.max(0,b.cooldown-dt)
 local h=b.hero;h.cool=math.max(0,h.cool-dt);h.actionAge=h.actionAge+dt
 if h.action=="Attack01" and not h.struck and h.actionAge>=(h.chain==4 and .20 or .11) then
  if h.chain==4 and b.nativeFX then b.nativeFX("combo_heavy",h) end
  if b.visualHit then b.visualHit(h.chain==4 and "heavy" or "slash",h) end;P.strike(b)
 end
 local enemiesByZone={{},{},{}}
 local marchGrid={}
 local marchers={}
 local function grid(x,z) return math.floor(x/4)*4096+math.floor(z/4) end
 local marching=false
 for _,u in ipairs(b.units) do if u.eta>0 then marching=true;break end end
 for _,e in ipairs(b.enemies) do
  if e.hp>0 and not e.transit and not e.duel and not e.drop then
   local zone=enemiesByZone[e.zone];zone[#zone+1]=e
   if marching then
    local key=grid(e.x,e.z);local bucket=marchGrid[key] or {};marchGrid[key]=bucket;bucket[#bucket+1]=e
   end
  end
 end
 local function nearby(a)
  local key=grid(a.x,a.z);local nearest,best=nil,3.5^2
  for ix=-1,1 do for iz=-1,1 do
   local bucket=marchGrid[key+ix*4096+iz]
   if bucket then for _,e in ipairs(bucket) do
    local d=(e.x-a.x)^2+(e.z-a.z)^2
    local floor=math.abs((e.floorY or 0)-(a.floorY or 0))
    if d<best and floor<.65 and not gate.blocked(b,a.x,a.z,e.x,e.z,a.floorY or 0) then nearest,best=e,d end
   end end
  end end
  return nearest
 end
 if marching then
  for _,u in ipairs(b.units) do u.intercepting=false end
  for _,a in ipairs(b.allies) do
   local u=b.units[a.squad]
   if a.hp>0 and u.eta>0 then
    local target=nearby(a)
    if target then
     marchers[a]=target;u.intercepting=true
     target.marchOpponent=a
    end
   end
  end
  for _,u in ipairs(b.units) do
   if u.eta>0 and not u.intercepting then
    u.eta=math.max(0,u.eta-dt)
    if u.eta==0 then u.zone=u.to;require("Battalions").arrange(b) end
   end
  end
 end
 local function canReach(a,target)
  if not target or target.hp<=0 then return false end
  if a.kind==1 then return true end
  local fy=math.min(a.floorY or a.footY or 0,target.floorY or target.footY or 0)
  if gate.blocked(b,a.x,a.z,target.x,target.z,fy) then return false end
  if math.abs((a.floorY or a.footY or 0)-(target.floorY or target.footY or 0))>.85 then return false end
  local stage=b.fortStage or "open"
  if stage~="open" then
   local mx,mz=(a.x+target.x)*.5,(a.z+target.z)*.5
   local solid=walls.solid(stage,mx,mz)
   if solid and solid>fy+.45 then return false end
  end
  return true
 end
 local function closestReachable(a,list)
  local best,d=nil,math.huge
  for _,t in ipairs(list) do
   local r=dist(a,t)
   -- A farther candidate cannot replace the current reachable target.
   -- Keep the original iteration order and strict comparison for ties.
   if r<d and canReach(a,t) then best,d=t,r end
  end
  return best,d
 end
 local alliesByZone={{},{},{}}
 for _,a in ipairs(b.allies) do if a.hp>0 then
  local u=b.units[a.squad];a.cool=a.cool-dt;a.stun=math.max(0,a.stun-dt)
  if u.eta<=0 and u.zone<=3 then local zone=alliesByZone[u.zone];zone[#zone+1]=a end
  local intercept=marchers[a]
  if intercept and a.stun==0 then
   attack(b,a,intercept,dt,u.morale)
  elseif u.eta>0 and u.intercepting then
   if not intercept then a.target=nil end
  elseif u.eta>0 or u.zone==4 then
   local p=P.home(u,a.slot,b.surfaceMap)
   toward(a,p,math.max(5,b:marchSpeed(u)+1.25),dt);a.target=nil
  elseif a.stun==0 then
   local e=closestReachable(a,enemiesByZone[u.zone])
   if b.surfaceMap and a.kind==1 and u.zone==1 and (b.fortHeight or 0)>0 then
    local post=P.home(u,a.slot);a.x,a.z=post.x,post.z
    a.floorY=b.surfaceMap:fortDeck(a.x,a.z) or 0
    if e and dist(a,e)<=12 then attack(b,a,e,dt,u.morale) end
   elseif e then attack(b,a,e,dt,u.morale) else toward(a,P.home(u,a.slot),1.85,dt) end
  end
 end end
 for _,e in ipairs(b.enemies) do if e.hp>0 then
  e.cool=e.cool-dt;e.stun=math.max(0,e.stun-dt)
  local marchOpponent=e.marchOpponent;e.marchOpponent=nil
  if e.stun==0 and not e.transit and not e.drop then
   local a,d=closestReachable(e,alliesByZone[e.zone])
   if marchOpponent and marchOpponent.hp>0 and canReach(e,marchOpponent) and dist(e,marchOpponent)<d then a,d=marchOpponent,dist(e,marchOpponent) end
   local duel=b.boss and b.boss.hp>0 and b.boss.duel and b.heroMode
   if h.hp>0 and canReach(e,h) and (not duel or e.boss) and (dist(e,h)<math.min(3,d) or e.boss and b.heroMode and dist(e,h)<10) then a=h end
   if a and (gate.blocked(b,e.x,e.z,a.x,a.z,math.min(e.floorY or 0,a.floorY or a.footY or 0)) or
    e.kind~=1 and math.abs((e.floorY or 0)-(a.floorY or a.footY or 0))>.8) then a=nil end
   if e.boss and a==h and b.heroMode then e.duel=true;e.duelAt=e.duelAt or b.clock else e.duel=false end
   if marchOpponent and a==marchOpponent then attack(b,e,a,dt,1)
   elseif (not a or dist(e,a)>2.1) and gate.engage(b,e,dt,toward) then
    e.target=nil
   elseif a then attack(b,e,a,dt,1)
   else
    local p=gate.core(b,e.zone,March[e.zone][e.zone].points[1]);local endpt={x=p[1],z=p[2]}
    toward(e,endpt,1.55*defense.slow(b,e),dt)

   end
  end
 end end
 terrain.support(b,alliesByZone,enemiesByZone)
 separate(b.enemies,dt);separate(b.allies,dt)
 for i=#b.arrows,1,-1 do
  local a=b.arrows[i];a.t=a.t+dt
  if a.t>=a.duration then
   if a.target.hp>0 and (a.target.x-a.tx)^2+(a.target.z-a.tz)^2<1.2^2 then hit(b,a.source,a.target,a.oil and 5 or 3,true);if a.fire and b.nativeFX then b.nativeFX("oil_fire",a.target,true) end;b.impacts=b.impacts+1;if b.visualHit then b.visualHit("impact",a.target) end;sound(b,"SFX_ARROW_TARGET") end
   table.remove(b.arrows,i)
  end
 end
 -- A worn-down captain can retreat when the player stays in command view.
 -- Withdrawal clears his presence without awarding a kill or breaching a gate.
 local boss=b.boss
 if boss and boss.hp>0 and boss.posture>0 and boss.hp<=1.01 and b.clock-boss.enteredAt>20 then
  boss.retreatAt=boss.retreatAt or b.clock
  local direction=P.bearing[boss.zone]
  boss.x=boss.x+direction[1]*dt*3.2;boss.z=boss.z+direction[2]*dt*3.2
  boss.yaw=math.atan(direction[1],direction[2])
  if b.clock-boss.retreatAt>=2 then boss.hp=0;boss.escaped=true;boss.withdrew=true end
 end
 P.ground(b)
 require("ZoneCapture").step(b,dt)
 local live=0;b.pressure={0,0,0}
 for _,e in ipairs(b.enemies) do if e.hp>0 then
  if b.column>8 then
   local moved=(e.lastCheckX and ((e.x-e.lastCheckX)^2+(e.z-e.lastCheckZ)^2)^.5) or 1
   local activeCombat=(b.clock-(e.attackAt or -99)<4) or (b.clock-(e.hitAt or -99)<4)
   if moved<.04 and not activeCombat then
    e.stuckTime=(e.stuckTime or 0)+dt
    if e.stuckTime>=10 and not e.unstuckOnce then
     e.unstuckOnce=true;e.transit=nil;e.drop=nil
     local p=gate.core(b,e.zone,March[e.zone][e.zone].points[1])
     e.x,e.z=p[1],p[2];e.floorY=b.surfaceMap and b.surfaceMap:elevation(e.x,e.z) or 0
    elseif e.stuckTime>=22 then
     e.hp=0;e.escaped=true;e.withdrew=true
    end
   else
    e.stuckTime=0
   end
   e.lastCheckX,e.lastCheckZ=e.x,e.z
  end
  if e.hp>0 then b.pressure[e.zone]=b.pressure[e.zone]+e.hp/e.maxhp;live=live+1 end
 end end
 if live==0 and b.column>8 then
  b.waveDurations=b.waveDurations or {};b.waveDurations[#b.waveDurations+1]=b.clock
  if b.timingLog then b.timingLog(("wave_duration %d/%d %.3f"):format(b.wave,b.waves,b.clock)) end
  for z=1,3 do if b.breaches[z]==0 then b.rescued=b.rescued+1 end end
  if b.wave==b.waves then
   if b.story then local estate=require("Estate").state(b.story)
    for _,u in ipairs(b.units) do if u.id then estate["campexp"..u.id]=math.max(estate["campexp"..u.id] or 0,math.min(20,(u.experience or 0)-(u.initialTraining or 0))) end end
   end
   b.phase="结束" else
   b.wave=b.wave+1;b.phase="间歇";b.orders=2
   if h.hp<=0 then h.hp=18;h.action="GetUp";h.actionAge=0;h.guard=false;h.cool=1.7 end
  end
 end
end
function P.tick(b,dt)
 if (b.slow or 0)>0 then local hold=math.min(b.slow,dt);b.slow=b.slow-hold;dt=dt-hold*.65 end
 if (b.hitStop or 0)>0 then
  local held=math.min(b.hitStop,dt);b.hitStop=b.hitStop-held;dt=dt-held
 end
 while dt>.000001 and b.phase=="交战" do local step=math.min(.04,dt);advance(b,step);dt=dt-step end
end
return P
