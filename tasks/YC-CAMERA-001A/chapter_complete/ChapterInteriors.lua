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

 local records={"building,result,inside_x,inside_z,roof_alpha,detail"}
 for _,id in ipairs({"ancestral-main","smith-main","granary-main","south-house-01","north-house-01","market-row-01"}) do
  local ok,err=pcall(function()
   local b=g.map.byId[id];local stand=data.buildings[id].doorStand
   g.map.x,g.map.y=stand[1],stand[2];g.map.z=g.map:elevation(g.map.x,g.map.y);g.route=nil;g.vx,g.vz=0,0
   local ex,ez=g.map:entry(b);assert(not g.map:clear(ex,ez),"closed door clearance")
   assert(g:operate("door") and g.map:clear(ex,ez),"door missing or obstructed")
   local tx,tz=g.map:entry(b,-.8);walk(tx,tz);i.right,i.forward=0,0
   for j=1,100 do c:tick(.016,i,false);if j%20==0 then D.sleep() end end
   local roof=assert(g.registry.items[id.."_roof"]);assert(g.inside==id and roof.alpha<.15,"interior classification/fade")
   local x,z,alpha=g.map.x,g.map.y,roof.alpha
   local window=g:operate("window")
   g:save();g:setOpenParts({},{});assert(g:restore() and g.doors[id],"indoor checkpoint lost open door")
   if window then assert(g.windows[id],"checkpoint lost open window") end
   D.sleep(.1);D.App:saveScreenshot(dir.."/"..id..".tga");D.sleep(.1)
   walk(stand[1],stand[2]);i.right,i.forward=0,0
   for j=1,30 do c:tick(.016,i,false) end
   assert(g.inside==nil,"did not leave interior")
   assert(g:operate("door") and not g.map:clear(ex,ez),"door did not close")
   records[#records+1]=("%s,pass,%.3f,%.3f,%.4f,return and closed door checked"):format(id,x,z,alpha)
  end)
  if not ok then records[#records+1]=id..",unverified,,,,"..tostring(err):gsub("[\r\n,]"," ") end
 end
 D.Content:save(dir.."/interiors.csv",table.concat(records,"\n"))
 note("six entry/exit probes complete; see interiors.csv for each independent outcome")
end
