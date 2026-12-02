-- A packable reed mat laid over the stone landing. Top of the weave is 0.041H.
local R={top=.041}
function R.install(c)
 local p=require("registry_data").spawn
 local parts=c.fixedChapterProps
 local function add(...) parts[#parts+1]=c.h.s:part(c.g.root,...) end
 add(p[1],.033,p[2],1.06,.012,1.82,0xb59c70)
 for j=0,9 do add(p[1],.0395,p[2]-.81+j*.18,1.04,.003,.020,0x947b54) end
 for _,side in ipairs({-1,1}) do add(p[1]+side*.49,.0395,p[2],.022,.003,1.78,0x826e51) end
 c.dressing.staticWorld:compound(c.g.root,"village-props",parts)
 c.fixedChapterProps=nil
end
function R.lift(x,z)
 local p=require("registry_data").spawn
 local dx,dz=math.abs(x-p[1]),math.abs(z-p[2])
 return R.top*math.max(0,math.min(1,(.53-dx)/.10,(.91-dz)/.10))
end
return R