local D=require("Dora")
local A={paths={}}
for line in assert(D.Content:load("APackActors.csv"),"A pack NPC bindings"):gmatch("[^\r\n]+") do
 local id,path=line:match("^([a-z_]+),(asset_records/models/[^,]+%.glb)$")
 if id then A.paths[id]=path end
end

local scale=16/33.52
local loops={Idle=true,Walk=true,Talk=true,MapHeld=true}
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

-- Routes and terrain own the root. The visual Walk follows its actual planar displacement.
function A.locomotion(actor,dt,action,restart)
 local x,z=actor.root.x,actor.root.z
 local dx,dz=x-(actor.walkX or x),z-(actor.walkZ or z)
 actor.walkX,actor.walkZ=x,z
 if action then
  A.play(actor,action,1,restart)
  return
 end
 local distance=math.sqrt(dx*dx+dz*dz)
 local pace=dt>0 and distance/dt or 0
 local threshold=actor.clip=="Walk" and .022 or .040
 if pace>=threshold and pace<6 and distance<.55 then
  A.play(actor,"Walk",math.min(2.1,pace/walkSpeed[actor.id]))
  return dx,dz
 end
 A.play(actor,"Idle")
end

function A.use(actor,id)
 if actor.id==id then return end
 if actor.model then actor.model:stop();actor.model.visible=false end
 local model=actor.models[id]
 if not model then
  local path=assert(A.paths[id],id)
  model=assert(D.Model3D(path),path)
  model.scale=D.Vec3(scale,scale,scale);model.angleY=180
  actor.root:addChild(model);actor.models[id]=model
 end
 model.visible=true
 actor.model,actor.clip,actor.id=model,nil,id
 actor.walkX,actor.walkZ=nil,nil
 A.play(actor,"Idle")
end

function A.new(parent,id)
 local actor={root=D.Node3D(),models={}}
 parent:addChild(actor.root)
 A.use(actor,id)
 return actor
end
return A
