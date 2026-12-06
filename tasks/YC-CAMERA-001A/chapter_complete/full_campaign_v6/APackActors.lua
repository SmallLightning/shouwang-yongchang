local D=require("Dora")
local A={paths={}}
for line in assert(D.Content:load("APackActors.csv"),"A pack NPC bindings"):gmatch("[^\r\n]+") do
 local id,path=line:match("^([a-z_]+),(asset_records/models/[^,]+%.glb)$")
 if id then A.paths[id]=path end
end

local scale=16/33.52
local loops={Idle=true,Walk=true,Talk=true,MapHeld=true,ApproachWalk=true,
 CartPush=true,CartPull=true,CartHold=true,CartGuidePush=true,CartGuidePull=true,CartGuideHold=true}
local gait={Walk=true,WalkStart=true,WalkStop=true,ApproachStart=true,ApproachWalk=true,ApproachStop=true}
-- Nominal ground speed from each Walk's supporting foot at the runtime scale.
local walkSpeed={
 pei=.135,de=.155,uncle=.135,shuguo=.138,shuguo_map=.138,boatman=.083,
 farmer=.328,vendor=.337,smith=.260,resident=.56/1.16,visitor=.337
}
function A.play(actor,clip,speed,restart)
 actor.model.speed=speed or 1
 if actor.clip~=clip or restart then
  assert(actor.model:play(clip,loops[clip] or false)>0,actor.id.."/"..clip)
  actor.clip=clip
 end
end

function A.reset(actor,x,z)
 actor.walkX,actor.walkZ=x,z
end

function A.strideRate(actor,distance,dt)
 return math.min(2.4,distance/(dt*walkSpeed[actor.id]))
end

-- Sample world movement after terrain has accepted it. An explicit gait also
-- owns its stationary entry and exit frames, which must finish before Idle.
function A.locomotion(actor,dt,action,restart,rate)
 local x,z=actor.root.x,actor.root.z
 local dx,dz=x-(actor.walkX or x),z-(actor.walkZ or z)
 A.reset(actor,x,z)
 local distance=math.sqrt(dx*dx+dz*dz)
 if action and gait[action] then
  A.play(actor,action,rate or 1,restart)
 elseif dt>0 and distance>.00015 then
  A.play(actor,"Walk",A.strideRate(actor,distance,dt))
 else
  A.play(actor,action or "Idle",1,restart)
 end
 if dt>0 and distance>.00015 then return dx,dz end
end

function A.offsetYaw(current,target)
 return math.atan(math.sin(target-current),math.cos(target-current))
end

-- Turn on the spot before allowing a route to accumulate distance.
function A.face(actor,target,dt)
 local from=actor.facing or target
 local delta=A.offsetYaw(from,target)
 local cap=dt*7
 actor.facing=from+math.max(-cap,math.min(cap,delta))
 actor.root.angleY=math.deg(actor.facing)
 return math.abs(A.offsetYaw(actor.facing,target))<=math.rad(10)
end

function A.pace(actor,map,x,z,amplitude,rate,dt,enabled,restYaw,seed)
 local phase=actor.pacePhase or seed or 0
 local offset=amplitude*math.sin(phase)
 local nextPhase=phase+dt*rate
 local proposed=amplitude*math.sin(nextPhase)
 if enabled and map:clear(x+proposed,z) then
  local yaw=proposed>=offset and math.pi/2 or -math.pi/2
  if A.face(actor,yaw,dt) then phase,offset=nextPhase,proposed end
 elseif restYaw then A.face(actor,restYaw,dt) end
 actor.pacePhase=phase
 return x+offset
end

function A.use(actor,id)
 if actor.id==id then return end
 if actor.model then actor.model:stop();actor.model.visible=false end
 local model=actor.models[id]
 if not model then
  local path=actor.modelPath or (id=="boatman" and "motion/npc/boatman.glb" or assert(A.paths[id],id))
  model=assert(D.Model3D(path),path)
  model.scale=D.Vec3(scale,scale,scale);model.angleY=180
  actor.root:addChild(model);actor.models[id]=model
 end
 model.visible=true
 actor.model,actor.clip,actor.id=model,nil,id
 A.reset(actor)
 A.play(actor,"Idle")
end

function A.new(parent,id,modelPath)
 local actor={root=D.Node3D(),models={},modelPath=modelPath}
 parent:addChild(actor.root)
 A.use(actor,id)
 return actor
end
return A
