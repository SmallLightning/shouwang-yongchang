-- The surveyed bridge axis stays fixed. The deck and its collision pieces share
-- these stations with the timber authoring script.
local B={
 start={19.97268,58.59631},
 finish={33.33675,73.72268},
 halfWidth=1.615435,
 soffitDepth=.234,
 pierStations={2.24,6.10},
 truss={side=1.545,width=.160,topDepth=.132,bottomDepth=.166,post=.150,web=.110,webWidth=.128,
        bottom=.021,top=.51,lowNode=-.062,highNode=.444,panels=4,bearingWidth=3.220,
        transitionPostGap=.55},
 profile={{0,.018},{1,.098},{2,.178},{3,.236},{4,.405},{5,.660},
          {6,.940},{7,1.245},{7.55,1.438}},
}
local dx,dz=B.finish[1]-B.start[1],B.finish[2]-B.start[2]
B.length=math.sqrt(dx*dx+dz*dz)
B.ux,B.uz=dx/B.length,dz/B.length
B.yaw=math.deg(math.atan(-B.uz,B.ux))

function B.deck(along,length)
 return .018+.16*math.min(1,along/2,(length-along)/2)
end

function B.point(along,side)
 return B.start[1]+along*B.ux-side*B.uz,B.start[2]+along*B.uz+side*B.ux
end

function B.localPoint(x,z)
 x,z=x-B.start[1],z-B.start[2]
 return x*B.ux+z*B.uz,-x*B.uz+z*B.ux
end

function B.tread(along)
 local dist=math.max(0,math.min(along,B.length-along))
 for i=2,#B.profile do
  local a,b=B.profile[i-1],B.profile[i]
  if dist<=b[1] then return a[2]+(b[2]-a[2])*(dist-a[1])/(b[1]-a[1]) end
 end
 return B.profile[#B.profile][2]
end

function B.breaks(first,last)
 local seams={first,last}
 local function insert(s)
  if first<s and s<last then seams[#seams+1]=s end
 end
 for _,row in ipairs(B.profile) do insert(row[1]);insert(B.length-row[1]) end
 insert(B.pierStations[2]);insert(B.length-B.pierStations[2])
 table.sort(seams)
 return seams
end

function B.trussNode(i)
 local left=B.pierStations[2]
 return left+(B.length-2*left)*i/B.truss.panels
end

function B.near(x,z)
 return x>=18.35 and x<=34.96 and z>=56.97 and z<=75.35
end

return B
