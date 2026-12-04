local D=require("Dora")
local R={}
local loops={Walk=true,Run=true,Climb=true,Ride=true}
local rates={Walk=.82,Run=1.52}

function R.model(parent,id)
 local path="motion/npc/"..id..".glb"
 local model=assert(D.Model3D(path),path)
 parent:addChild(model)
 return model
end

function R.reset(state)
 state.rigidClip,state.rigidX,state.rigidZ=nil,nil,nil
end

-- Use simulation world coordinates so translating a squad parent cannot
-- conceal individual movement. Pose playback still uses engine time.
function R.update(state,model,dt,x,z,special,scale,clockRate)
 local dx,dz=x-(state.rigidX or x),z-(state.rigidZ or z)
 state.rigidX,state.rigidZ=x,z
 local distance=math.sqrt(dx*dx+dz*dz)
 local pace=dt>0 and distance/dt or 0
 local clip=special or (distance>.00015 and dt>0 and (pace>2.4 and "Run" or "Walk") or "Idle")
 if state.rigidClip~=clip then
  if clip=="Idle" then model:stop()
  else assert(model:play(clip,loops[clip] or false)>0,clip) end
  state.rigidClip=clip
 end
 model.speed=dt<=0 and 0 or rates[clip] and math.min(3,pace/(rates[clip]*(scale or 1))) or clockRate or 1
 return dx,dz
end

return R
