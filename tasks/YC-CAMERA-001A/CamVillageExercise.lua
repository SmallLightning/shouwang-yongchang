local D=require("Dora")
return function(c,dir,note)
 local g,h=c.g,c.h;local data=require("registry_data")
 local i={drag=false,dx=0,dy=0,wheel=0,right=0,forward=0}
 g.story:advanceIntro();g.story:advanceIntro();g.story:advanceIntro("镜头校准")
 local before=g.story:encode(g.map.x,g.map.y)
 for frame=1,150 do
  i.drag=true;i.dx=10;c:tick(.016,i,false);if frame%6==0 then D.sleep() end
 end
 assert(math.abs(g.angle)<.00001 and g.story:encode(g.map.x,g.map.y)==before)
 note("actual village: continuous full orbit at dock preserved heading, position, quest and resources")
 i.drag=false;i.dx=0
 local b=g.map.byId["ancestral-main"];local stand=data.buildings[b.id].doorStand
 g.map.x,g.map.y=stand[1],stand[2];g.map.z=g.map:elevation(g.map.x,g.map.y)
 local ex,ez=g.map:entry(b);assert(not g.map:clear(ex,ez) and g:operate("door") and g.map:clear(ex,ez))
 local tx,tz=g.map:entry(b,-.8)
 local function walk(x,z)
  for j=1,420 do
   local dx,dz=x-g.map.x,z-g.map.y;local d=math.sqrt(dx*dx+dz*dz)
   if d<.08 then return end
   -- Inverse of the live orbit basis feeds normal camera-relative movement.
   local yaw=h.r.yaw; i.right=(dx*math.cos(yaw)-dz*math.sin(yaw))/d
   i.forward=(-dx*math.sin(yaw)-dz*math.cos(yaw))/d
   c:tick(1/60,i,false);if j%8==0 then D.sleep() end
  end
  error("threshold movement blocked")
 end
 walk(tx,tz);i.right,i.forward=0,0
 h.r.goal.pitch=.22;h.r.goal.dist=8;h.r.goal.yaw=.84
 for j=1,150 do c:tick(.016,i,false);if j%10==0 then D.sleep() end end
 local roof=g.registry.items[b.id.."_roof"];assert(g.inside==b.id and roof.alpha<.13)
 D.sleep(.15);D.App:saveScreenshot(dir.."/hall-interior.tga")
 note(("actual village hall interior foot %.3f,%.3f roof alpha %.4f native rig hits %d safe distance %.3f"):format(g.map.x,g.map.y,roof.alpha,h.r.rayHits,h.r.safeDist))
 assert(h.r.rayHits>0)
 walk(stand[1],stand[2]);i.right,i.forward=0,0
 for j=1,150 do c:tick(.016,i,false) end
 assert(g.inside==nil);note("returned through same open door; bridge and 14 objectives use live chapter paths in campaignTest")
end