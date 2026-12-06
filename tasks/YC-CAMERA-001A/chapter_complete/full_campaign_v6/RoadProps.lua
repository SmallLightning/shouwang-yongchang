local D=require("Dora")
local V=D.Vec3
local tracks=require("RoadPropTracks")
local P={}

local function model(parent,id)
 local path="v3models/road/road-"..id..".glb"
 local node=assert(D.Model3D(path),path)
 parent:addChild(node)
 return node
end

function P.yoke(actor,loaded)
 local n=model(actor.root,"yoke")
 if loaded then
  for _,side in ipairs({-1,1}) do
   local bundle=model(n,"grain-sack")
   bundle.position=V(side*.465,-.408,0)
   bundle.scale=V(.58,.58,.58)
  end
 end
 return n
end

function P.pack(actor)
 return model(actor.root,"pack")
end

function P.pose(actor,mount)
 local modelTracks=tracks[actor.id.."-"..mount]
 local track=modelTracks[actor.clip] or modelTracks.Idle
 local t=actor.model.elapsed
 if actor.clip=="Idle" or actor.clip=="Walk" or actor.clip=="Talk" then t=t%track.seconds end
 local f=math.min(track.steps,math.max(0,t*track.steps/track.seconds))
 local index=math.floor(f)
 local a,b,w=index*6,math.min(index+1,track.steps)*6,f-index
 local function lerp(k)return track[a+k]+(track[b+k]-track[a+k])*w end
 local n=actor.roadProp
 n.position=V(lerp(1),lerp(2),lerp(3))
 n.angleX,n.angleY,n.angleZ=lerp(4),lerp(5),lerp(6)
end

function P.grain(parent)
 local n=model(parent,"grain-sack")
 n.angleZ=72
 n.angleY=-22
 return n
end

function P.practice(actor,id)
 local n=model(actor.right,id)
 local hand=actor.right:getLocalBoundsMin().y+.040
 n.position=V(0,hand,id=="practice-shield" and -.011 or .027)
 if id=="practice-bow" then n.angleZ=-14 end
 return n
end

return P
