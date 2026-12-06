local B={
 station={52.20,53.18},
 mooring={52.10,.46,52.20},
 skiff={49.80,0,51.18},
 skiffBow={51.47,.39,51.18},
 skiffLanding={50.515,51.18},
 deckFloor=.035
}

-- World Z, tread height, and half width. The GLB uses this same profile.
local board={
 {51.10,.163,.257},
 {51.38,.166,.257},
 {51.54,.202,.257},
 {51.66,.245,.257},
 {51.74,.223,.264},
 {52.20,.103,.285},
 {52.52,.050,.300},
 {52.67,.038,.300}
}

function B.gangplankFixtures()
 local parts={}
 for i=2,#board do
  local a,b=board[i-1],board[i]
  local run=b[1]-a[1]
  local grade=(b[2]-a[2])/run
  local tilt=math.atan(grade)
  parts[#parts+1]={x=B.skiffLanding[1],y=(a[2]+b[2])*.5-.016,z=(a[1]+b[1])*.5,
   w=run/math.cos(tilt),h=.032*math.cos(tilt),d=2*math.min(a[3],b[3]),
   yaw=-90,tilt=math.deg(tilt)}
 end
 return parts
end

-- Fitted to the skiff's local gunwales. The boarding opening sits under
-- the ramp on the quay side. The low covered section has limited headroom.
function B.skiffCollision()
 local boxes={{-.53,.746,-.005,1.43,.205,.71}}
 local far={{-1.72,0},{-1.34,-.23},{-.87,-.41},{-.21,-.52},{.82,-.44},{1.36,-.22},{1.68,0}}
 local nearA={{-1.72,0},{-1.34,.23},{-.83,.41},{-.20,.51},{.338,.484}}
 local nearB={{1.105,.346},{1.40,.19},{1.68,0}}
 for _,side in ipairs({far,nearA,nearB}) do
  for i=2,#side do
   local a,b=side[i-1],side[i]
   local dx,dz=b[1]-a[1],b[2]-a[2]
   boxes[#boxes+1]={(a[1]+b[1])/2,.107,(a[2]+b[2])/2,
    (dx^2+dz^2)^.5+.024,.238,.065,math.deg(math.atan(-dz,dx)),
    boardingRail=side~=far}
  end
 end
 return boxes
end

local function rampHeight(x,z)
 local offset=math.abs(x-B.skiffLanding[1])
 if offset>board[#board][3] or z<board[1][1] or z>board[#board][1] then return end
 for i=2,#board do
  local a,b=board[i-1],board[i]
  if z<=b[1] then
   local t=(z-a[1])/(b[1]-a[1])
   if offset<=a[3]+t*(b[3]-a[3]) then return a[2]+t*(b[2]-a[2]) end
   return
  end
 end
end

function B.boardingRadius(x,z,foot,radius)
 local top=rampHeight(x,z)
 -- For the low rails alongside the raised tread, clearance is measured
 -- at the feet. Off the actual plank the full collision radius applies.
 if top and math.abs(foot-top)<=.025 then return math.min(radius,.115) end
 return radius
end

local function quayStepHeight(x,z)
 local u,v=x-47,z-56
 local side=math.abs(u)
 if side>1.025 or v<-.63 or v>1.16 then return end
 local top
 if u>=-.91 and u<=.92 then
  local tread=v+.31763*u
  if tread>=.03421 and tread<=.86421 then top=.126
  elseif tread>=-.33579 and tread<.03421 then top=.049 end
 end
 -- The 0.023 H mortar joints between the side stones cannot admit a foot.
 if side>=.843 and v>=-.5465 and v<=.5105 then
  local curb=v<-.198 and .005 or v<.162 and .031 or .057
  return math.max(top or 0,curb)
 end
 return top
end

-- Walking surfaces measured from the dock, gangplank and moored skiff meshes.
-- The separate skiffBow point is the rope attachment, above the boat floor.
function B.surface(x,z)
 local step=quayStepHeight(x,z)
 if step then return step end
 if x<48.20 or x>54.16 or z<50.91 or z>56.22 then return end
 local ramp=rampHeight(x,z)
 if ramp then return ramp end
 local bowX,bowZ=x-B.skiff[1],z-B.skiff[3]
 local halfDeck=.267-math.max(0,bowX-1.02)*1.25
 if bowX>=.245 and bowX<=1.19 and math.abs(bowZ+.003)<=halfDeck then
  return .1558
 end
 local u,v=x-51.18,z-53.48
 if math.abs(u)<=2.974 and v>=-1.547-.028*u and v<=2.175-.198*u then
  return B.deckFloor
 end
end

return B
