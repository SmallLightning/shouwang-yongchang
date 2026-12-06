local D=require("Dora")
-- The original outline and 0.041 H top still drive the hero's contact pose.
local R={top=.041}
function R.install(c)
 local p=require("registry_data").spawn
 local mat=assert(D.Model3D("scene_new/props_r04/landing-sleeping-mat.glb"))
 c.g.root:addChild(mat)
 mat.position=D.Vec3(p[1],.027,p[2])
 c.sleepingMat=mat
 mat.visible=false
end
function R.lift(c,x,z)
 if not c.sleepingMat.visible then return 0 end
 local p=require("registry_data").spawn
 local dx,dz=math.abs(x-p[1]),math.abs(z-p[2])
 return R.top*math.max(0,math.min(1,(.53-dx)/.10,(.91-dz)/.10))
end

function R.sync(c)
 local story=c.g.story
 local page=story.page
 local introductory=page=="序章" or page=="命名"
  or story.step==1 and (page=="探索" or page=="交谈")
 local map=c.g.map
 -- Leave the mat under the player until the last foot contact clears its taper.
 local leaving=story.step==2 and page=="探索" and R.lift(c,map.x,map.y)>0
 local visible=introductory or leaving
 if c.sleepingMat.visible~=visible then c.sleepingMat.visible=visible end
end

return R
