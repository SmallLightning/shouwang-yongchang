local physics=require("FortWallPhysics")
local Run={}

function Run.start(c,b,x,z,floor)
 local map=c.g.map
 local target=physics.ascent(map:stageForWalls(),x,z,floor)
 if not target then return false end
 c.wallAscent={target=target,x=x,z=z,base=floor,age=0,battle=b,story=c.g.story}
 c.airAge=0;c.air=0;c.launchFloor=nil;c.g.route=nil
 local heading=math.atan(target.x-x,target.z-z)
 if b then b.hero.yaw=heading;b.hero.guard=false;b.hero.action="Grip"
 else c.g.angle=heading end
 c:emit("WALL_RUN")
 c.fx:play("wall_step",x,floor+.12,z,true)
 return true
end

function Run.step(c,b,dt)
 local run=c.wallAscent
 if not run then return end
 if b~=run.battle or c.g.story~=run.story or b and (b.hero.hp<=0 or b.phase~="交战") then
  c.wallAscent=nil;c.airAge=nil;c.air=0
  return
 end
 local last=run.age;run.age=math.min(.59,last+dt)
 local t=run.age
 c.airAge=t
 local f=math.max(0,math.min(1,(t-.36)/.18))
 f=f*f*(3-2*f)
 local dest=run.target
 local x,z=run.x+(dest.x-run.x)*f,run.z+(dest.z-run.z)*f
 local u=math.min(1,t/.36)
 local y=run.base+(dest.height-run.base+.60)*u^1.2
 if t>.36 then
  local crown=math.max(0,1-(t-.49)/.10)
  y=dest.height+.60*math.min(1,crown)
 end
 if last<.24 and t>=.24 then c.fx:play("wall_step",x,y-.16,z,true) end
 local map=c.g.map
 local ground=map:elevation(x,z)
 if b then b.hero.x,b.hero.z,b.hero.footY=x,z,y
 else map.x,map.y,map.z=x,z,ground end
 c.air=math.max(0,y-ground)
 if t>=.59 then
  c.wallAscent=nil;c.airAge=nil;c.air=0
  c.wallRuns=(c.wallRuns or 0)+1
  c:emit("HERO_FOOTSTEP_STONE")
 end
end
return Run
