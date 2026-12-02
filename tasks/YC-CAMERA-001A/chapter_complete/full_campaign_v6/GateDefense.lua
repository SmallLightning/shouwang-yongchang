local Gate={}
local maxHP=120

function Gate.bind(b,visuals)
 if b.fortStage~="fort" and b.fortStage~="modern" then return end
 local bearing=require("CombatPeople").bearing
 b.gates={}
 -- The water approach uses the separate river landing, with no paired wooden leaves.
 for zone=1,2 do
  local model=visuals[zone]
  local nx,nz=math.cos(model.angle),-math.sin(model.angle)
  if nx*bearing[zone][1]+nz*bearing[zone][2]<0 then nx,nz=-nx,-nz end
  b.gates[zone]={x=model.x,z=model.z,nx=nx,nz=nz,width=model.width,
   hp=maxHP,maxhp=maxHP,inside={model.x-nx*2.05,model.z-nz*2.05}}
 end
end
function Gate.snapshot(b)
 b.gateCheckpoint={}
 for i,g in ipairs(b.gates or {}) do b.gateCheckpoint[i]=g.hp end
end
function Gate.restore(b)
 for i,g in ipairs(b.gates or {}) do g.hp=b.gateCheckpoint[i] end
end
function Gate.side(g,x,z)
 return (x-g.x)*g.nx+(z-g.z)*g.nz
end
function Gate.eligible(b,e)
 local g=b.gates and b.gates[e.zone]
 return not g or g.hp<=0 or e.scaledWall==true
end

function Gate.blocked(b,ax,az,x,z,foot)
 if foot>=2.1 then return end
 for _,g in ipairs(b.gates or {}) do
  if g.hp>0 then
   local from,to=Gate.side(g,ax,az),Gate.side(g,x,z)
   local lateral=(x-g.x)*g.nz-(z-g.z)*g.nx
   if math.abs(lateral)<g.width*.5+.17 and math.abs(to)<.28 and math.abs(to)<math.abs(from) then return ax,az end
   if from*to<0 then
    local f=from/(from-to)
    local cross=((ax+(x-ax)*f)-g.x)*g.nz-((az+(z-az)*f)-g.z)*g.nx
    if math.abs(cross)<g.width*.5+.17 then return ax,az end
   end
  end
 end
end
function Gate.engage(b,e,dt,toward)
 local g=b.gates and b.gates[e.zone]
 if not g or e.scaledWall then return false end
 local side=Gate.side(g,e.x,e.z)
 if g.hp<=0 then
  if side>-.40 and math.abs(e.x-g.x)+math.abs(e.z-g.z)<20 then
   toward(e,{x=g.x-g.nx*.85,z=g.z-g.nz*.85},1.55,dt)
   return true
  end
  return false
 end
 local sideOffset=((e.id or 1)%3-1)*g.width*.22
 local target={x=g.x+g.nx*.78+g.nz*sideOffset,z=g.z+g.nz*.78-g.nx*sideOffset}
 local dist=(e.x-target.x)^2+(e.z-target.z)^2
 if dist>.40^2 then toward(e,target,1.55,dt)
 elseif e.cool<=0 then
  e.yaw=math.atan(-g.nx,-g.nz);e.cool=1.12;e.attackAt=b.clock
  g.hp=math.max(0,g.hp-(e.kind==1 and 1.4 or 3.4))
  if g.hp==0 then
   if b.nativeFX then b.nativeFX("gate_splinter",g) end
   if b.sound then b.sound("SFX_TRAINING_WOOD") end
   b.gateNotice=b.zones[e.zone].." · 城门已破"
  end
 end
 return true
end
function Gate.core(b,zone,fallback)
 local g=b.gates and b.gates[zone]
 return g and g.inside or fallback
end
return Gate
