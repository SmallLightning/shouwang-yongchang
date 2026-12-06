local D=require("Dora")
local outside=require("SiegeOuterSoleData")
local V=D.Vec3
local Contact={}

local function blend(a,b,f,k)
 return a[k]+(b[k]-a[k])*f
end

local function sample(track,elapsed)
 if not track then return end
 local frames=track.frames
 local time=track.loop==false and math.min(elapsed,track.seconds) or elapsed%track.seconds
 local u=time/track.seconds*(#frames-1)
 local low=math.floor(u)
 return frames[low+1],frames[math.min(low+2,#frames)],u-low
end

local function solePose(foot,i,a,b,f)
 local k=2+3*(i-1)
 local py,pz,angle=-foot[4],0,0
 if a then
  py,pz,angle=blend(a,b,f,k),blend(a,b,f,k+1),blend(a,b,f,k+2)
  py=py+blend(a,b,f,1)
 end
 return py,pz,math.cos(angle),math.sin(angle)
end

local function corner(model,foot,py,pz,cs,sn,x,z)
 return model:convertToWorldSpace(V(foot[1]+foot[x],py+foot[4]*cs-foot[z]*sn,pz+foot[4]*sn+foot[z]*cs))
end

function Contact.height(model,clip)
 local a,b,f=sample(outside.tracks[clip],model.elapsed)
 local minimum=math.huge
 for i,foot in ipairs(outside.soles) do
  local py,pz,cs,sn=solePose(foot,i,a,b,f)
  for x=2,3 do
   for z=5,6 do
    minimum=math.min(minimum,corner(model,foot,py,pz,cs,sn,x,z).y)
   end
  end
 end
 return minimum
end

function Contact.sampleFeet(model,clip,data,points)
 local a,b,f=sample(data.tracks[clip],model.elapsed)
 local lowest=math.huge
 for i,foot in ipairs(data.soles) do
  local py,pz,cs,sn=solePose(foot,i,a,b,f)
  local heel=corner(model,foot,py,pz,cs,sn,2,5)
  local toe=corner(model,foot,py,pz,cs,sn,3,6)
  local low=math.min(heel.y,toe.y,
   corner(model,foot,py,pz,cs,sn,2,6).y,corner(model,foot,py,pz,cs,sn,3,5).y)
  local point=points[i]
  point.x,point.y,point.z=(heel.x+toe.x)*.5,low,(heel.z+toe.z)*.5
  lowest=math.min(lowest,low)
 end
 return lowest
end

return Contact
