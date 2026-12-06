local D=require("Dora")
local poses=require("ProcessionGripTrack")
local P={}

-- Sample the imported clip in model space, then apply the existing actor root.
function P.position(actor)
 local track=poses[actor.id][actor.clip]
 local points=track.points
 local count=#points//3
 local frames=math.min(count-1,(actor.model.elapsed%track.duration)*(count-1)/track.duration)
 local first=frames//1
 local i=1+first*3
 local j=math.min(i+3,#points-2)
 local t=frames-first
 local function sample(axis)
  return points[i+axis]+(points[j+axis]-points[i+axis])*t
 end
 local s=actor.model.scaleX
 return actor.root:convertToWorldSpace(D.Vec3(-sample(0)*s,sample(1)*s,-sample(2)*s))
end

return P
