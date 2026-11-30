local fort=require("FutureFortSolids")
local D=require("Dora")
local A={flight=1.08,cycle=1.60}
local V=D.Vec3
-- Arrow GLB: axial extent -0.66..0.215 and transverse half-width 0.0225.
local lengthScale,widthScale=.70,.72
A.scale=V(widthScale,widthScale,lengthScale)
local tipLocal=.215
local back,tip=-.66*lengthScale,tipLocal*lengthScale
local radius=.0225*widthScale*math.sqrt(2)
local slices=384
-- Conservative allowance for the trajectory and tangent curvature between two samples.
local sweepPad=.009
-- Arrow index, courtyard X/Z, arc height parameter. The earlier arrivals keep their paths.
local yardLandings={
 {4,89.14,1.42,8.75},
 {23,90.42,2.63,7.55},
 {39,90.46,1.57,9.00},{42,89.05,2.06,7.60},
 {52,89.19,2.83,7.60},{61,90.49,3.04,7.15},
}

local function pose(a,u)
 local dx,dz=a.x1-a.x0,a.z1-a.z0
 local rise=(a.y1 or .12)-1.05
 local dy=rise+a.peak*4*(1-2*u)
 return a.x0+u*dx,1.05+rise*u+a.peak*4*u*(1-u),a.z0+u*dz,dx,dy,dz
end

local function shaft(x,y,z,dx,dy,dz)
 local norm=math.sqrt(dx*dx+dy*dy+dz*dz)
 dx,dy,dz=dx/norm,dy/norm,dz/norm
 local bx,by,bz=x+back*dx,y+back*dy,z+back*dz
 local tx,ty,tz=x+tip*dx,y+tip*dy,z+tip*dz
 return math.min(bx,tx)-radius,math.min(by,ty)-radius,math.min(bz,tz)-radius,
        math.max(bx,tx)+radius,math.max(by,ty)+radius,math.max(bz,tz)+radius,tx,ty,tz
end

local function aim(a,x,y,z,dx,dy,dz)
 local yawNode=a.yawPivot or a.n
 yawNode.position=V(x,y,z)
 yawNode.angleY=math.deg(math.atan(dx,dz))
 a.n.angleX=math.deg(-math.atan(dy,math.sqrt(dx*dx+dz*dz)))
end

local function sweptImpact(sample,first,last,candidates)
 local x0,y0,pz0,x1,y1,pz1=shaft(sample(first/slices))
 for i=first+1,last do
  local fraction=i/slices
  local qx0,qy0,qz0,qx1,qy1,qz1,tx,ty,tz=shaft(sample(fraction))
  local loX,loY,loZ=math.min(x0,qx0)-sweepPad,math.min(y0,qy0)-sweepPad,math.min(pz0,qz0)-sweepPad
  local hiX,hiY,hiZ=math.max(x1,qx1)+sweepPad,math.max(y1,qy1)+sweepPad,math.max(pz1,qz1)+sweepPad
  for _,b in ipairs(candidates) do
   if loZ<=b[6] and hiZ>=b[3] and loX<=b[4] and hiX>=b[1] and loY<=b[5] and hiY>=b[2] then
    return (i-1)/slices,V(math.max(b[1],math.min(b[4],tx)),
      math.max(b[2],math.min(b[5],ty)),math.max(b[3],math.min(b[6],tz))-.033)
   end
  end
  x0,y0,pz0,x1,y1,pz1=qx0,qy0,qz0,qx1,qy1,qz1
 end
end

local function firstImpact(a)
 local margin=math.abs(back)+radius+sweepPad
 local x0,x1=math.min(a.x0,a.x1)-margin,math.max(a.x0,a.x1)+margin
 local candidates={}
 local z0,z1=math.huge,-math.huge
 for _,b in ipairs(fort.boxes) do
  if x0<=b[4] and x1>=b[1] and a.z0-margin<=b[6] and a.z1+margin>=b[3] then
   candidates[#candidates+1]=b
   z0,z1=math.min(z0,b[3]),math.max(z1,b[6])
  end
 end
 if #candidates==0 then return end
 local dz=a.z1-a.z0
 local first=math.max(0,math.floor((z0-margin-a.z0)*slices/dz))
 local last=math.min(slices,math.ceil((z1+margin-a.z0)*slices/dz))
 if first>=last then return end
 return sweptImpact(function(u) return pose(a,u) end,first,last,candidates)
end

function A.prepare(arrows,heroX,heroZ)
 for _,a in ipairs(arrows) do a.stop,a.impact=firstImpact(a) end
 for first=1,#arrows,16 do
  local reachesYard,nearest,distance=false,nil,math.huge
  for i=first,first+15 do
   local a=arrows[i]
   if a.stop==nil and a.z1>=0 then reachesYard=true end
   local d=(a.x1-heroX)^2+(a.z1-heroZ)^2
   if d<distance then nearest,distance=a,d end
  end
  if not reachesYard then
   nearest.z1=math.max(.9,nearest.z1)
   repeat
    nearest.stop,nearest.impact=firstImpact(nearest)
    if nearest.stop~=nil then nearest.peak=nearest.peak+.25 end
   until nearest.stop==nil or nearest.peak>20
   assert(nearest.stop==nil,"prologue volley has no clear path into the courtyard")
  end
 end
 for _,mark in ipairs(yardLandings) do
  local index,x,z,peak=table.unpack(mark)
  local a=arrows[index]
  assert(a.stop~=nil,"expected a blocked arrow for courtyard route "..index)
  a.x1,a.z1,a.peak=x,z,peak
  a.stop,a.impact=firstImpact(a)
  assert(a.stop==nil,"courtyard route overlaps the fort: "..index)
 end
end

function A.sample(a,t)
 local p=(t+a.delay)%A.cycle
 local u=math.min(1,p/A.flight)
 local x,y,z,dx,dy,dz=pose(a,u)
 local blocked=a.stop~=nil and u>=a.stop
 a.n.visible=p<1.52 and not blocked
 if a.n.visible then
  aim(a,x,y,z,dx,dy,dz)
 end

 local spark=a.spark
 if blocked and a.isFire and p<a.stop*A.flight+.105 then
  spark.visible=true
  spark.position=a.impact
 elseif not blocked and p<=A.flight and a.isFire then
  spark.visible=true
  spark.position=V(x,y,z)
 elseif not blocked and p>A.flight and p<1.34 then
  local v=(p-A.flight)/.26
  spark.visible=true
  spark.position=V(a.x1+v*.16,.12+.68*v*(1-v),a.z1+v*.22)
 else
  spark.visible=false
 end
end

local approachDistance,strikeSpeed=.45,5.82
local plantedTipY,fallDelay=-.023,.10
local arcTime=A.flight-approachDistance/strikeSpeed

local function offset(p,d,length)
 return V(p.x+d.x*length,p.y+d.y*length,p.z+d.z*length)
end

local function strikeFlight(s,u)
 local t=u*A.flight
 local d=s.direction
 if t>=arcTime then
  local p=offset(s.contact,d,(t-A.flight)*strikeSpeed-tip)
  return p.x,p.y,p.z,d.x,d.y,d.z
 end
 t=t/arcTime
 local q=1-t
 local a,b,c,e=s.start,s.rise,s.handle,s.approach
 local function curve(k)
  return q^3*a[k]+3*q*q*t*b[k]+3*q*t*t*c[k]+t^3*e[k]
 end
 local function tangent(k)
  return q*q*(b[k]-a[k])+2*q*t*(c[k]-b[k])+t*t*(e[k]-c[k])
 end
 return curve("x"),curve("y"),curve("z"),tangent("x"),tangent("y"),tangent("z")
end

function A.armStrike(a,contact,direction,hitAt)
 local start=V(a.x0-15,1.05,a.z0)
 local approach=offset(contact,direction,-(approachDistance+tip))
 -- Match both the tangent and speed where the arch becomes a straight pass.
 local strike={start=start,rise=V(start.x+2,20,.45),approach=approach,
  handle=offset(approach,direction,-arcTime*strikeSpeed/3),contact=contact,direction=direction,launch=hitAt-A.flight,
  plantDistance=(plantedTipY-contact.y)/direction.y}
 assert(not sweptImpact(function(u) return strikeFlight(strike,u) end,0,slices,fort.boxes),
  "prologue strike route overlaps the closed fort")
 assert(not sweptImpact(function(u)
  local p=offset(contact,direction,strike.plantDistance*u-tip)
  return p.x,p.y,p.z,direction.x,direction.y,direction.z
 end,0,slices,fort.boxes),"prologue spear cannot reach the courtyard floor")
 return strike
end

function A.sampleStrike(a,strike,t,shot,hero)
 a.spark.visible=false
 if t<strike.launch then a.n.visible=false;return end
 a.n.visible=true
 if not strike.hit then
  local u=math.min(1,(t-strike.launch)/A.flight)
  if u>1-1e-6 then u=1 end
  aim(a,strikeFlight(strike,u))
  if shot~=3 or u<1 or not hero or hero.clip~="Block" then return end
  local point=a.n:convertToWorldSpace(V(0,0,tipLocal))
  local coat=hero:prologueStrikeMark()
  if (point.x-coat.x)^2+(point.y-coat.y)^2+(point.z-coat.z)^2>.018^2 then return end
  strike.hit=t
  return "SFX_CLOTH_MOVE"
 end

 local d=strike.direction
 local advance=strike.planted and strike.plantDistance or math.max(0,t-strike.hit)*strikeSpeed
 local p=offset(strike.contact,d,math.min(advance,strike.plantDistance)-tip)
 aim(a,p.x,p.y,p.z,d.x,d.y,d.z)
 if not strike.planted and advance>=strike.plantDistance then
  strike.planted=t
  return "SFX_ARROW_TARGET"
 end
 if strike.planted and t>=strike.planted+fallDelay-1e-6 then strike.fallReady=true end
end

return A
