-- Surface-mounted props stay within the existing furniture/wall footprint.
return function(c)
 local s,g=c.h.s,c.g;local wood,metal,straw=0x886442,0x555553,0xb99860
 local parts={}
 local function add(x,y,z,w,h,d,col)
  local n=s:part(g.root,x,y,z,w,h,d,col);parts[#parts+1]=n;return n
 end
 -- Anvil on the forge bench, target faces on the yard shed.
 add(124.49,.78,47.99,.42,.12,.27,metal);add(124.49,.91,47.99,.24,.16,.19,metal)
 add(124.44,1.03,47.99,.61,.10,.21,metal)
 for _,x in ipairs({139.52,140.72}) do
  add(x,.98,42.27,.62,.62,.07,straw);add(x,.98,42.315,.24,.24,.025,0x87523a)
 end
 for j=1,3 do add(35.0+j*.22,.92,86.99,.036,1.55,.04,wood) end
 -- Light reeds grow in water alongside the berth, outside its deck.
 for j=1,7 do local y=.19+(j%3)*.05
  local n=add(45.35+j*.07,y,52.1+j%2*.13,.035,y*2,.045,0x788063);n.angleZ=j%2==0 and -9 or 12
 end
 c.fixedChapterProps=parts
end