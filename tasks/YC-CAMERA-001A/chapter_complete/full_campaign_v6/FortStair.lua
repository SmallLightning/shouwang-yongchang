-- Surveyed stair flight and landing, shared by the walk surface and camera rays.
local Stair={x=145.4,width=2.70,foot=32.345,landingEnd=25.39,going=.38,riseCount=12}
local heights={works=.65,raised=1.55,fort=2.25,modern=2.25}

function Stair.height(phase)
 return heights[phase]
end

function Stair.deck(height,x,z)
 if math.abs(x-Stair.x)>Stair.width*.5 or z<Stair.landingEnd or z>Stair.foot then return end
 local tread=math.min(Stair.riseCount,1+math.floor((Stair.foot-z)/Stair.going))
 return height*tread/Stair.riseCount
end

function Stair.cameraBoxes(height)
 local boxes={}
 for i=1,Stair.riseCount do
  local near=Stair.foot-(i-1)*Stair.going
  local far=i==Stair.riseCount and Stair.landingEnd or near-Stair.going
  local top=height*i/Stair.riseCount
  boxes[i]={x=Stair.x,y=top*.5,z=(near+far)*.5,w=Stair.width,h=top,d=near-far,yaw=0}
 end
 return boxes
end

return Stair
