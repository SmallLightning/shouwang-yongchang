local D=require("Dora");local center=require("RiverTrack");local March=require("march")
local S={}
function S.weak(b)
 local count={0,0,0};for _,u in ipairs(b.units) do if u.zone<4 and u.eta<=0 then count[u.zone]=count[u.zone]+u.count end end
 local best=(4-b.wave)%3+1;for i=1,3 do if count[i]<count[best] then best=i end end;return best
end
-- Each water-side reinforcement column rides its own boat until it reaches the bank.
local function advanceBoat(boat,clock)
 local t=clock-boat.depart
 local travel=t<6.4 and math.min(5,t) or math.max(0,5-(t-6.4))
 local from,to,f
 if travel<3 then from,to,f=boat.start,boat.mid,travel/3
 else from,to,f=boat.mid,boat.land,(travel-3)/2 end
 boat.x=from[1]+(to[1]-from[1])*f
 boat.z=from[2]+(to[2]-from[2])*f
 boat.yaw=math.deg(math.atan(to[1]-from[1],to[2]-from[2]))+(t>=6.4 and 180 or 0)
 boat.active=t<11.4
end
function S.embark(b,first)
 local s=b.siege
 if not s then return end
 local route=s.boat
 local ship={start=route.start,mid=route.mid,land=route.land,depart=b.clock}
 s.boats[#s.boats+1]=ship
 advanceBoat(ship,b.clock)
 for j=first,#b.enemies do
  local e=b.enemies[j];e.transit="boat";e.ship=#s.boats;e.seat=j-first;e.x=ship.x;e.z=ship.z
 end
end
function S.start(b)
 b.siege=nil
 if (b.day or 1)<4 then return end
 local p=March[3][3].points[1];local best,d=1,math.huge
 for j,v in ipairs(center) do local n=(v[1]-p[1])^2+(v[2]-p[2])^2;if n<d then best,d=j,n end end
 local a=center[math.max(1,best-7)];local b1=center[best];local boat={x=a[1],z=a[2],start=a,mid=b1,land=p,depart=0}
 b.siege={boat=boat,boats={boat},ladder=(b.fortHeight or 0)>0 and {x=144.95,z=23.88,h=b.fortHeight} or nil,landed=0,climbed=0}
 for _,e in ipairs(b.enemies) do
  if e.zone==3 then e.transit="boat";e.seat=b.siege.landed;b.siege.landed=b.siege.landed+1
  elseif e.zone==1 and b.siege.ladder and e.kind~=1 and e.id%2==1 then e.transit="ladder";e.slot=e.id;e.x=b.siege.ladder.x;e.z=b.siege.ladder.z-.38*b.fortHeight end
 end;b.siege.landed=0
 S.step(b,0)
end
function S.step(b,dt)
 local s=b.siege;if not s then return end;local t=b.clock
 for _,boat in ipairs(s.boats) do advanceBoat(boat,t) end
 for _,e in ipairs(b.enemies) do
  if e.drop then
   local f=math.min(1,(t-e.drop.at)/.38)
   e.z=e.drop.z-2*f;e.floorY=math.max(0,e.drop.y*(1-f*f));e.tilt=42*math.sin(math.pi*f)
   if f>=1 then e.drop=nil;e.tilt=0 end
  elseif e.transit=="boat" then
   local v=s.boats[e.ship or 1]
   local u=math.max(0,math.min(1,(t-v.depart-4.65-e.seat*.12)/.48))
   local yaw=math.rad(v.yaw);local side=(e.seat%2-.5)*.55;local fore=math.floor(e.seat/2)*.46+.75*u
   e.x=v.x+side*math.cos(yaw)+fore*math.sin(yaw);e.z=v.z-side*math.sin(yaw)+fore*math.cos(yaw);e.yaw=yaw
   e.floorY=.28*(1-u)+.38*math.sin(math.pi*u)
   if u>=1 then e.transit=nil;e.floorY=0;s.landed=s.landed+1 end
  elseif e.transit=="ladder" then
   local l=s.ladder;local elapsed=t-2-e.slot*.45
   local climb=math.max(0,math.min(1,elapsed/3.5))
   local crest=math.max(0,math.min(1,(elapsed-3.5)/.7))
   e.x=l.x+(145.4-l.x)*crest
   e.z=l.z-.38*l.h*(1-climb)+(25.83-l.z)*crest
   e.floorY=climb*l.h
   if crest>=1 then e.transit=nil;s.climbed=s.climbed+1 end
  elseif e.zone==1 and e.floorY and e.floorY>0 and math.abs(e.x-145.4)>1 then e.floorY=0 end
 end
end
function S.canPush(b)
 local l=b.siege and b.siege.ladder
 return l and not l.toppled and b.phase=="交战" and b.clock>1.8 and b.hero.hp>0 and (b.hero.footY or 0)>=l.h-.28 and (b.hero.x-l.x)^2+(b.hero.z-l.z)^2<2.2^2
end
function S.push(b)
 if not S.canPush(b) then return false end
 require("DefenseTools").gain(b,40);local s=b.siege;s.ladder.toppled=b.clock;s.fallen=0;b.hero.pushUntil=b.clock+.38
 b.hero.yaw=math.atan(s.ladder.x-b.hero.x,s.ladder.z-b.hero.z)
 for _,e in ipairs(b.enemies) do if e.transit=="ladder" then e.drop={at=b.clock,y=e.floorY or 0,z=e.z};e.transit=nil;e.stun=1.4;e.hp=math.max(0,e.hp-10);s.fallen=s.fallen+1
  if e.hp==0 then e.deadAt=b.clock;b.kills=b.kills+1 end
 end end
 if b.visualHit then b.visualHit("impact",s.ladder) end;if b.sound then b.sound("SFX_TRAINING_WOOD") end;return true
end
function S.draw(field,b)
 local s=b.siege;local visible=s and b.phase=="交战"
 local function model(key,id,on)
  if on and not field[key] then local n=assert(D.Model3D("v2models/"..id..".glb"));field.root:addChild(n);field[key]=n end
  if field[key] then field[key].visible=not not on end;return field[key]
 end
 local used=0
 if visible then for _,v in ipairs(s.boats) do if v.active then
  used=used+1;local n=model("boatNode"..used,"MIL-ENEMY-BOAT-01",true);n.position=D.Vec3(v.x,0,v.z);n.angleY=v.yaw
  field.crew=field.crew or {};if not field.crew[used] then local body,oar=require("FieldSignals").crew(n,true);body.position=D.Vec3(0,.34,-.96);field.crew[used]=oar end
  field.crew[used].angleX=19*math.sin(b.clock*3.6)
 end end end
 for j=used+1,(field.boatCount or 0) do field["boatNode"..j].visible=false end
 field.boatCount=used
 local ladder=model("ladderNode","MIL-SIEGE-LADDER-01",visible and s.ladder)
 if visible then
  if s.ladder then local l=s.ladder;ladder.position=D.Vec3(l.x,0,l.z-.38*l.h);ladder.scale=D.Vec3(1,l.h/2.5,1);ladder.angleX=l.toppled and 20-99*math.min(1,(b.clock-l.toppled)*3) or -79+99*math.min(1,b.clock/1.8) end
 end
end
return S