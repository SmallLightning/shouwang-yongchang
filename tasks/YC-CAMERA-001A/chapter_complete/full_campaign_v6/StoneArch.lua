-- Existing main bridge axis, center and crossing width in world H units.
local A={x=84.14959,z=61.09290,dx=6.90232,dz=-8.95834,width=4.69945,
 deckRise=2.86,opening=8.56,soffitRise=2.38}
A.half=(A.dx^2+A.dz^2)^.5
A.ux,A.uz=A.dx/A.half,A.dz/A.half
function A.localPoint(x,z)
 x,z=x-A.x,z-A.z
 return x*A.ux+z*A.uz,-x*A.uz+z*A.ux
end
function A.world(s,t)
 return A.x+s*A.ux-t*A.uz,A.z+s*A.uz+t*A.ux
end
function A.deck(s)
 return A.deckRise*math.max(0,1-(s/A.half)^2)
end
function A.soffit(s)
 return A.soffitRise*math.sqrt(math.max(0,1-(s/A.opening)^2))
end
function A.support(x,z)
 -- A cheap broad phase lets combat actors use the same profile as the player.
 if math.abs(x-A.x)>10 or math.abs(z-A.z)>11 then return end
 local s,t=A.localPoint(x,z)
 if math.abs(s)<=A.half and math.abs(t)<=A.width*.5+.02 then return A.deck(s) end
end
function A.install(c)
 local D=require("Dora")
 local g=c.g
 local old=g.registry.items.main_bridge.node
 local visual=assert(D.Model3D("quality_models/main-stone-arch-b2.glb"))
 g.root:addChild(visual);old.visible=false;c.dressing.nodes["main_bridge-rail"].visible=false
 c.stoneArch=visual
end
return A
