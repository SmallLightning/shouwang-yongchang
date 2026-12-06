local D=require("Dora");local center=require("RiverTrack");local March=require("march")
local Signals=require("FieldSignals")
local S={}
function S.weak(b)
 local count={0,0,0};for _,u in ipairs(b.units) do if u.zone<4 and u.eta<=0 then count[u.zone]=count[u.zone]+u.count end end
 local best=(4-b.wave)%3+1;for i=1,3 do if count[i]<count[best] then best=i end end;return best
end
-- Each water-side reinforcement column rides its own boat until it reaches the bank.
local function advanceBoat(boat,clock)
 local t=clock-boat.depart
 local travel=t<6.4 and math.min(5,t) or math.max(0,5-(t-6.4))
 local path=boat.path
 local distance=math.max(0,math.min(1,travel/5))*path.length
 local i=2
 while i<#path and distance>path[i].distance do i=i+1 end
 local from,to=path[i-1],path[i]
 local f=(distance-from.distance)/math.max(.001,to.distance-from.distance)
 boat.x=from[1]+(to[1]-from[1])*f
 boat.z=from[2]+(to[2]-from[2])*f
 boat.yaw=math.deg(math.atan(to[1]-from[1],to[2]-from[2]))+Signals.turn(t,5.76,.64)
 boat.stroke=t>=5 and t<6.4 and .55 or 1.16
 boat.active=t>=0 and t<11.4
end
local function board(s,e,clock)
 local boat=s.boats[#s.boats]
 if not boat or boat.batch~=clock or boat.seats>=6 then
  boat={path=s.boat.path,landing=s.boat.landing,batch=clock,seats=0,depart=math.max(clock,(s.lastDeparture or -2)+1.65)}
  s.boats[#s.boats+1]=boat;s.lastDeparture=boat.depart
  advanceBoat(boat,clock)
 end
 e.transit="boat";e.ship=#s.boats;e.seat=boat.seats;boat.seats=boat.seats+1;e.x=boat.x;e.z=boat.z
end
function S.embark(b,first)
 if not b.siege then return end
 for j=first,#b.enemies do board(b.siege,b.enemies[j],b.clock) end
end
function S.start(b)
 b.siege=nil
 if (b.day or 1)<4 then return end
 local p=March[3][3].points[1];local best,d=1,math.huge
 for j,v in ipairs(center) do local n=(v[1]-p[1])^2+(v[2]-p[2])^2;if n<d then best,d=j,n end end
 local path={length=0}
 for i=math.max(1,best-10),best do
  local p=center[i];local last=path[#path]
  if last then path.length=path.length+((p[1]-last[1])^2+(p[2]-last[2])^2)^.5 end
  path[#path+1]={p[1],p[2],distance=path.length}
 end
 local siege={boat={path=path,landing=p},boats={},ladders={},landed=0,climbed=0}
 b.siege=siege
 if (b.fortHeight or 0)>0 then
  for _,v in ipairs(require("FortSurface").ladderCells(b.fortStage or "fort")) do
   do
    local angle=math.rad(v[3]);local nx,nz=math.cos(angle),-math.sin(angle)
    siege.ladders[#siege.ladders+1]={x=v[1]+nx*1.48,z=v[2]+nz*1.48,h=require("FortSurface").height(v,b.fortStage or "fort"),nx=nx,nz=nz,angle=v[3]-90,cx=v[1],cz=v[2]}
   end
  end
  siege.ladder=siege.ladders[#siege.ladders]
 end
 local n=0
 for _,e in ipairs(b.enemies) do
  if e.zone==3 then board(siege,e,b.clock)
  elseif e.zone==1 and siege.ladder and e.kind~=1 and e.id%2==1 then
   e.transit="ladder";e.slot=math.floor(n/3);e.site=siege.ladders[n%#siege.ladders+1];n=n+1
   e.x=e.site.x;e.z=e.site.z
  end
 end
 S.step(b,0)
end
function S.step(b,dt)
 local s=b.siege;if not s then return end;local t=b.clock
 for _,boat in ipairs(s.boats) do advanceBoat(boat,t) end
 for _,e in ipairs(b.enemies) do
  if e.hp<=0 then
   e.transit=nil;e.drop=nil
  elseif e.drop then
   local f=math.min(1,(t-e.drop.at)/.38)
   e.x=e.drop.x+e.drop.nx*2*f;e.z=e.drop.z+e.drop.nz*2*f;e.floorY=math.max(0,e.drop.y*(1-f*f));e.tilt=42*math.sin(math.pi*f)
   if f>=1 then e.drop=nil;e.tilt=0 end
  elseif e.transit=="boat" then
   local v=s.boats[e.ship or 1]
   local u=math.max(0,math.min(1,(t-v.depart-4.65-e.seat*.12)/.48))
   local yaw=math.rad(v.yaw);local side=(e.seat%2-.5)*.55;local fore=math.floor(e.seat/2)*.46+.75*u
   e.x=v.x+side*math.cos(yaw)+fore*math.sin(yaw);e.z=v.z-side*math.sin(yaw)+fore*math.cos(yaw);e.yaw=yaw
   if u>0 then e.x=e.x+(v.landing[1]-e.x)*u;e.z=e.z+(v.landing[2]-e.z)*u end
   e.floorY=.28*(1-u)+.38*math.sin(math.pi*u)
   if u>=1 then e.transit=nil;e.floorY=0;s.landed=s.landed+1 end
  elseif e.transit=="ladder" then
   local l=e.site;local elapsed=t-2-e.slot*.45
   local climb=math.max(0,math.min(1,elapsed/3.5))
   local crest=math.max(0,math.min(1,(elapsed-3.5)/.7))
   e.x=l.x+l.nx*.38*l.h*(1-climb)+(l.cx-l.x)*crest
   e.z=l.z+l.nz*.38*l.h*(1-climb)+(l.cz-l.z)*crest
   e.floorY=climb*l.h
   if crest>=1 then e.transit=nil;e.scaledWall=true;s.climbed=s.climbed+1 end
  elseif e.zone==1 and e.floorY and e.floorY>0 and e.site and (e.x-e.site.cx)^2+(e.z-e.site.cz)^2>1.35^2 then e.floorY=0 end
 end
end
function S.canPush(b)
 if not b.siege or b.phase~="交战" or b.clock<=1.8 or b.hero.hp<=0 then return false end
 for _,l in ipairs(b.siege.ladders) do
  if not l.toppled and (b.hero.footY or 0)>=l.h-.28 and (b.hero.x-l.x)^2+(b.hero.z-l.z)^2<2.2^2 then return l end
 end
 return false
end
function S.push(b)
 local ladder=S.canPush(b);if not ladder then return false end
 require("DefenseTools").gain(b,40);local s=b.siege;ladder.toppled=b.clock;s.fallen=0;b.hero.pushUntil=b.clock+.38
 b.hero.yaw=math.atan(ladder.x-b.hero.x,ladder.z-b.hero.z)
 for _,e in ipairs(b.enemies) do if e.transit=="ladder" and e.site==ladder then e.drop={at=b.clock,y=e.floorY or 0,x=e.x,z=e.z,nx=ladder.nx,nz=ladder.nz};e.transit=nil;e.stun=1.4;e.hp=math.max(0,e.hp-10);s.fallen=s.fallen+1
  if e.hp==0 then e.deadAt=b.clock;b.kills=b.kills+1 end
 end end
 if b.visualHit then b.visualHit("impact",ladder) end;if b.sound then b.sound("SFX_TRAINING_WOOD") end;return true
end
function S.draw(field,b)
 local s=b.siege;local visible=s and b.phase=="交战"
 local function model(key,id,on)
  if on and not field[key] then local n=assert(D.Model3D("v2models/"..id..".glb"));field.root:addChild(n);field[key]=n end
  if field[key] then field[key].visible=not not on end;return field[key]
 end
 field.boatOwners=field.boatOwners or {}
 field.crew=field.crew or {}
 local owners=field.boatOwners
 for i,boat in ipairs(owners) do
  if boat and (not visible or field.boatWave~=s or not boat.active) then
   owners[i]=false
   field["boatNode"..i].visible=false
   Signals.pause(field.crew[i])
  end
 end
 field.boatWave=s
 local active=0
 if visible then
  for _,boat in ipairs(s.boats) do
   if boat.active then
    local slot,free
    for i,owner in ipairs(owners) do
     if owner==boat then slot=i;break end
     if not owner and not free then free=i end
    end
    -- Other vessels keep their hull and rowing phase when one vessel leaves.
    slot=slot or free or (#owners+1)
    owners[slot]=boat
    local n=model("boatNode"..slot,"MIL-ENEMY-BOAT-01",true)
    if not field.crew[slot] then field.crew[slot]=Signals.crew(n,true) end
    n.position=D.Vec3(boat.x,0,boat.z);n.angleY=boat.yaw
    Signals.row(field.crew[slot],boat.stroke,field.remote)
    active=active+1
   end
  end
 end
 field.boatCount=active
 for i=1,3 do
  local l=visible and s.ladders[i];local ladder=model("ladderNode"..i,"MIL-SIEGE-LADDER-01",l)
  if l then
   ladder.position=D.Vec3(l.x+l.nx*.38*l.h,0,l.z+l.nz*.38*l.h)
   ladder.scale=D.Vec3(1,l.h/2.5,1);ladder.angleY=l.angle
   ladder.angleX=l.toppled and 20-99*math.min(1,(b.clock-l.toppled)*3) or -79+99*math.min(1,b.clock/1.8)
  end
 end
end
return S
