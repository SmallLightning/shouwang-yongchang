local P=require("VillagePath")
local berth=require("DockBerth")
local D={}
local gaitScale=.503707109/.56
local stride=.503707109
local startLength=.12128878281622915*gaitScale
local stopLength=.15871121718377088*gaitScale
local speed=.60
local departureTime,closeTime=2.1,2.6
local finalCycles=4
-- Eye and focus offsets, measured from the berth for departure and the mat
-- for the other two shots. All eyes stay on the same side of the approach.
local introCamera={
 depart={-1.62,1.24,-2.60,-.61,.49,1.05},
 wake={-1.38,1.15,1.68,.08,.43,.14},
 arrive={-2.20,1.39,2.85,.25,.52,.24}
}

local function distance(x,z,tx,tz)
 return math.sqrt((tx-x)^2+(tz-z)^2)
end

local function floor(map,x,z)
 return math.max(berth.deckFloor,map:elevation(x,z))
end

local function set(c,x,z,heading,reset)
 local map=c.g.map
 local actor=c.h.s.actors.boatman
 actor.x,actor.z,actor.floorY=x,z,floor(map,x,z)
 if heading then actor.heading=heading end
 if reset and c.dressing then
  local render=c.dressing.actors.boatman
  render.walkX,render.walkZ=x,z
  c.dockPlaced=true
 end
end

local function route(c)
 if c.dockRoute then return c.dockRoute end
 local map=c.g.map
 local spawn=require("registry_data").spawn
 local hx,hz=spawn[1],spawn[2]
 local anchor=require("registry_data").targets.boat.point
 local dx,dz=anchor[1]-hx,anchor[2]-hz
 local length=math.sqrt(dx*dx+dz*dz)
 local target={hx+1.03*dx/length,hz+1.03*dz/length}
 local proxy={data=map.data}
 function proxy:clear(x,z)
  return (x-hx)^2+(z-hz)^2>=.75^2 and map:clear(x,z)
 end
 function proxy:elevation(x,z) return map:elevation(x,z) end
 local a,b=table.unpack(berth.station)
 local points=P.find(proxy,a,b,target[1],target[2],nil,.20)
 if points then
  local fromX,fromZ=a,b
  for _,p in ipairs(points) do
   if not P.direct(proxy,fromX,fromZ,p[1],p[2],nil,.20) then points=nil;break end
   fromX,fromZ=p[1],p[2]
  end
 end
 if not points then
  c.log("dock approach route obstructed; use dock interaction")
  return
 end
 table.insert(points,1,{a,b})
 c.dockRoute=points
 return points
end

function D.reset(c)
 c.dockMove,c.dockReturned=nil,nil
 local a,b=table.unpack(berth.station)
 local spawn=require("registry_data").spawn
 set(c,a,b,math.atan(spawn[1]-a,spawn[2]-b),true)
end

function D.begin(c,returning)
 local points=route(c)
 if not points then return end
 local p={}
 for i=1,#points do p[i]=points[returning and #points+1-i or i] end
 local segments,total={},0
 for i=2,#p do
  local previous,nextPoint=p[i-1],p[i]
  local length=distance(previous[1],previous[2],nextPoint[1],nextPoint[2])
  if length>.0001 then
   segments[#segments+1]={from=previous,to=nextPoint,length=length,start=total}
   total=total+length
  end
 end
 if total<=0 then return end
 local cycles=math.max(1,math.floor((total-startLength-stopLength)/stride+.5))
 local lengthScale=total/(startLength+cycles*stride+stopLength)
 local rate=speed/(stride*lengthScale/1.16)
 local move={segments=segments,remaining=total,total=total,time=0,rate=rate,
             lengthScale=lengthScale,walkEnd=.78+cycles*1.16,direction=returning and "return" or "approach"}
 move.duration=(move.walkEnd+.92)/rate
 c.dockMove=move
 set(c,p[1][1],p[1][2],math.atan(p[2][1]-p[1][1],p[2][2]-p[1][2]),true)
 return move
end

local function integral(u) return u^3-.5*u^4 end

local function angleDelta(from,to)
 return math.atan(math.sin(to-from),math.cos(to-from))
end

local function legHeading(leg)
 return math.atan(leg.to[1]-leg.from[1],leg.to[2]-leg.from[2])
end

local function editHeading(move,index,along,heading)
 local segments=move.segments
 local lead=segments[index].length-along
 local blendLength=.16
 if segments[index+1] and lead<blendLength then
  return heading+angleDelta(heading,legHeading(segments[index+1]))*.5*(1-lead/blendLength)
 end
 if segments[index-1] and along<blendLength then
  return heading+angleDelta(heading,legHeading(segments[index-1]))*.5*(1-along/blendLength)
 end
 return heading
end

local function progress(move,t)
 if t<.78 then
  local u=math.max(0,(t-.27751789976133645)/.5024821002386636)
  return 2*startLength*integral(u),"ApproachStart"
 end
 if t<move.walkEnd then
  return startLength+(t-.78)*stride/1.16,"ApproachWalk"
 end
 local u=math.min(1,(t-move.walkEnd)/.6575178997613363)
 return move.total/move.lengthScale-stopLength+2*stopLength*(u-integral(u)),
        t<move.walkEnd+.92 and "ApproachStop" or nil
end

function D.step(c,dt)
 local move=c.dockMove
 if not move or move.done then return end
 move.time=math.min(move.duration,move.time+dt)
 local distanceAt,clip=progress(move,move.time*move.rate)
 local at=math.min(move.total,distanceAt*move.lengthScale)
 move.remaining=move.total-at;move.clip=clip
 local index=#move.segments
 for i,leg in ipairs(move.segments) do
  if at<leg.start+leg.length then index=i;break end
 end
 local leg=move.segments[index]
 local along=math.min(leg.length,at-leg.start)
 local t=along/leg.length
 local x,z=leg.from[1]+(leg.to[1]-leg.from[1])*t,leg.from[2]+(leg.to[2]-leg.from[2])*t
 local heading=legHeading(leg)
 if move.edit then heading=editHeading(move,index,along,heading)
 elseif move.direction=="approach" and not clip then
  local spawn=require("registry_data").spawn
  heading=math.atan(spawn[1]-x,spawn[2]-z)
 end
 set(c,x,z,heading)
 if move.time>=move.duration-1e-8 then move.done=true;move.clip=nil end
end

function D.beginIntro(c)
 local move=D.begin(c,false)
 if not move then return end
 local finalStart=math.max(.78,move.walkEnd-finalCycles*1.16)/move.rate
 if finalStart<=departureTime then return move.duration+4.8 end
 move.edit={phase="depart",elapsed=0,finalStart=finalStart}
 return departureTime+closeTime+move.duration-finalStart
end

function D.stepIntro(c,dt)
 local move=c.dockMove
 local edit=move and move.edit
 if not edit then D.step(c,dt);return end
 edit.elapsed=edit.elapsed+dt
 if edit.phase=="depart" then
  if edit.elapsed<departureTime then D.step(c,dt)
  else edit.phase="wake" end
 elseif edit.phase=="wake" then
  if not edit.placed and edit.elapsed>=departureTime+.25 then
   -- This time cut belongs to the hero close-up. The renderer hides the boatman
   -- before his route cursor jumps and restarts the planted gait on the reveal.
   edit.placed=true
   move.time=edit.finalStart
   D.step(c,0)
  end
  if edit.elapsed>=departureTime+closeTime then
   edit.phase="arrive"
   edit.restart=true
  end
 else
  D.step(c,dt)
  if move.done then
   local boat=c.h.s.actors.boatman
   local spawn=require("registry_data").spawn
   local target=math.atan(spawn[1]-boat.x,spawn[2]-boat.z)
   local delta=angleDelta(boat.heading,target)
   local limit=math.pi*dt
   boat.heading=boat.heading+math.max(-limit,math.min(limit,delta))
   edit.facingHero=math.abs(delta)<=limit
  end
 end
end

function D.ready(c)
 local move=c.dockMove
 return not move or move.done and (not move.edit or move.edit.facingHero)
end

function D.finishIntro(c)
 local path=route(c)
 if not path then D.reset(c);return end
 local move=c.dockMove
 if not move or not move.done then
  local last=path[#path]
  local spawn=require("registry_data").spawn
  set(c,last[1],last[2],math.atan(spawn[1]-last[1],spawn[2]-last[2]),true)
 end
 c.dockMove=nil
end

function D.returnHome(c,dt)
 if c.dockReturned then return end
 if not c.dockMove then
  local a=c.h.s.actors.boatman
  local x,z=table.unpack(berth.station)
  if distance(x,z,a.x,a.z)<.02 then c.dockReturned=true;return end
  if not D.begin(c,true) then return end
 end
 D.step(c,dt)
 if c.dockMove.done then c.dockReturned=true;c.dockMove=nil end
end

function D.camera(c)
 local move=c.dockMove
 local edit=move and move.edit
 if not edit then return end
 local hero=c.h.s.hero
 local x,y,z=hero.x,hero.floorY,hero.z
 if edit.phase=="depart" then
  x,y,z=berth.station[1],berth.deckFloor,berth.station[2]
 end
 local p=introCamera[edit.phase]
 c.h.r:look({x+p[1],y+p[2],z+p[3],x+p[4],y+p[5],z+p[6]})
end

return D
