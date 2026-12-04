local D=require("Dora")
-- Surface-mounted props stay within the existing furniture/wall footprint.
return function(c)
 local s,g=c.h.s,c.g;local wood=0x886442
 local parts={}
 local function add(x,y,z,w,h,d,col)
  local n=s:part(g.root,x,y,z,w,h,d,col);parts[#parts+1]=n;return n
 end
 -- Reuse the original shed locations for the two new practice boards.
 for _,x in ipairs({139.52,140.72}) do
  local target=assert(D.Model3D("scene_new/55-yard-target.glb"))
  target.position=D.Vec3(x,.36,42.35);target.scale=D.Vec3(.76,.76,.76)
  g.root:addChild(target);parts[#parts+1]=target
 end
 for j=1,3 do add(35.0+j*.22,.92,86.99,.036,1.55,.04,wood) end
 -- Light reeds grow in water alongside the berth, outside its deck.
 for j=1,7 do local y=.19+(j%3)*.05
  local n=add(45.35+j*.07,y,52.1+j%2*.13,.035,y*2,.045,0x788063);n.angleZ=j%2==0 and -9 or 12
 end
 c.fixedChapterProps=parts
end