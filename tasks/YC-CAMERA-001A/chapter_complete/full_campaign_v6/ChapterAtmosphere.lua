local D=require("Dora")
local Startup=require("CampaignStartup")
local V=D.Vec3
local FortSurface=require("FortSurface")
local W={}
local HALO_NEAR,HALO_FAR=32,64

local function haloStrength(distance2)
 if distance2<=HALO_NEAR^2 then return 1 end
 if distance2>=HALO_FAR^2 then return 0 end
 local t=(math.sqrt(distance2)-HALO_NEAR)/(HALO_FAR-HALO_NEAR)
 return 1-t*t*(3-2*t)
end

-- RGB skylight, direct light, intensity, elevation.
local themes={
 morning={0xc2d7c7,0xffeac7,1.38,-38},noon={0xd0d9d1,0xffeed6,1.66,-61},
 sunset={0xd09a7d,0xffba81,1.12,-21},night={0x34495c,0x9eb4d0,.48,-32},
 siege={0x68747e,0xd8c7ad,.91,-39},dawn={0xe5c69e,0xffdeab,1.34,-28}}
local function blend(a,b,t)
 local value=0
 for _,shift in ipairs({16,8,0}) do
  local x,y=(a>>shift)&255,(b>>shift)&255
  value=value|(math.floor(x+(y-x)*t+.5)<<shift)
 end
 return value
end
function W.install(c)
 local g=c.g;local root=D.Node3D();g.root:addChild(root)
 local function mesh(id,x,y,z,scale,parent)
  local n=assert(D.Model3D("v6models/"..id..".glb"));(parent or root):addChild(n)
  n.position=V(x,y,z);n.scale=V(scale,scale,scale);return n
 end
 local veil=mesh("haze",85,-4,56,1);local haze=veil:getMaterial(0)
 local skyLayer=require("ChapterSky").install(c.h.r,blend)
 local lighting=require("NaturalLighting").install(c,root)
 c.sky=skyLayer;c.hazeNode=veil;c.weatherRoot=root
 local roofSmoke=require("RoofSmoke").install(c,root)
 Startup.checkpoint()
 local birds,lamps={},{}
 local farWater=mesh("river-far",0,0,0,1);farWater.visible=true
 for i=1,3 do birds[i]=mesh("bird",55,8,64,1.2) end
 local estate=c.estateScene
 local function lamp(x,y,z,id,tags)
  local n=mesh(id,x,y,z,1.4);n.visible=false
  local glow=mesh("lamplight",x,y+.05,z+.09,1.3);glow.visible=false
  local mount,wallCell
  if tags=="wall" then
   mount=assert(D.Model3D("scene_new/props_r04/fort-torch-support.glb"))
   root:addChild(mount)
   -- Each support belongs to the same wall section throughout construction.
   wallCell=assert(FortSurface.nearest(x,z,"fort"))
  end
  lamps[#lamps+1]={n=n,tags=tags,kind=id,glow=glow,x=x,z=z,mount=mount,wallCell=wallCell}
 end
 for j=-2,2 do lamp(estate.x+j*1.28,1.1,estate.z+1.2,"lantern","home") end
 for _,j in ipairs({-2,-1,1,2}) do lamp(estate.x+j*1.38,1.22,estate.z+.39,"casement","home") end
 for j=-1,1 do lamp(estate.restaurant[1]+j*.86,1.85,estate.restaurant[2]-.42,"lantern","home") end
 for _,p in ipairs({{145,26},{34,100},{17,55},{137,24},{130,23}}) do lamp(p[1],2.4,p[2],"torch","wall") end
 c.v6Lamps=lamps
 local point=D.PointLight3D();root:addChild(point);point.color=D.Color3(0xffae58);point.range=6.5;point.intensity=0
 local wash=D.DrawNode();D.Director.ui:addChild(wash,-500)
 local close=c.close;function c:close()lighting:close();skyLayer:close();wash:removeFromParent();close(self)end
 local shadeRGB,shadeW,shadeH,wasFuture
 local elapsed,timer=0,1;local previous=c.tick
 function c:tick(dt,i,draw)
  previous(self,dt,i,draw);elapsed=elapsed+dt;timer=timer+dt
  local dir=self.h.dir
  local future=dir.active and dir.shot and dir.shot[2]<=2 or false
  skyLayer:frame(dt,future or g.root.visible)
  lighting:frame(dt,future)
  roofSmoke:frame(elapsed,not future and g.root.visible and not self.tactics.b,c.reviewPose or c.h.r.pose)
  if timer<.095 and future==wasFuture then return end
  timer=0;wasFuture=future
  local story=g.story;local stage=c.worldStage;local home=story.optional.atHome;local name,other,t="morning",nil,0
  if home then
   local e=require("Estate").state(story);local names={"morning","noon","sunset","night"}
   local phase=(e.clock/55)%4
   if e.sky and e.sky>0 then phase=e.sky-1 end
   local index=math.floor(phase);name=names[index+1];other=names[(index+1)%4+1];t=phase-index;t=t*t*(3-2*t)
  elseif stage=="alert" then name="sunset"
  elseif stage=="works" or stage=="raised" then name="noon"
  elseif stage=="fort" then name=(story.step or 0)>=30 and "dawn" or "siege"
  elseif stage=="modern" then name="dawn" end
  self.atmosphere=name
  if future then skyLayer:apply("future") else skyLayer:apply(name,other,t) end
  local a,b=themes[name],themes[other or name]
  local sky=blend(a[1],b[1],t)
  if self._lastSky~=sky or self._lastAtmos~=name then
   self._lastSky=sky;self._lastAtmos=name
   haze.baseColor=D.Color(0xff000000|sky)
   g.daylight.color=D.Color3(blend(a[2],b[2],t));g.daylight.intensity=a[3]+(b[3]-a[3])*t
   g.daylight.angles=V(a[4]+(b[4]-a[4])*t,-32,0)
  end
  local far=c.tactics.b and c.tactics.lod and c.tactics.lod.active or false
  local evening={night=1,sunset=.46,siege=.8}
  local glow=(evening[name] or 0)*(1-t)+(evening[other or name] or 0)*t
  local night=(name=="night" and 1-t or 0)+(other=="night" and t or 0)
  lighting:grade(sky,blend(0xbdd3e8,0x9db8df,night),night,glow)
  local shade={night=.48,sunset=.12,siege=.18,dawn=.055}
  local depth=(shade[name] or 0)*(1-t)+(shade[other or name] or 0)*t
  local color=blend(name=="sunset" and 0x8a412c or 0x10233c,other=="sunset" and 0x8a412c or 0x10233c,t)
  local size=D.View.size
  if shadeRGB~=color or size.width~=shadeW or size.height~=shadeH then
   shadeW,shadeH,shadeRGB=size.width,size.height,color
   local w,h=shadeW/2,shadeH/2;wash:clear()
   wash:drawPolygon({D.Vec2(-w,-h),D.Vec2(w,-h),D.Vec2(w,h),D.Vec2(-w,h)},D.Color(0xff000000|color))
  end
  wash.visible=g.root.visible and depth>.005;wash.opacity=depth
  local pose=c.reviewPose or c.h.r.pose
  local nearest,d=nil,math.huge
  for _,l in ipairs(lamps) do
   local n=l.n;n.visible=glow>.08 and (l.tags=="home" and home or l.tags=="wall" and not home)
   if l.tags=="wall" and stage~=l.stage then
    l.stage=stage
    local cell=l.wallCell
    local floor=FortSurface.height(cell,stage)
    l.mounted=floor~=nil
    if floor then
     l.mount.position=V(cell[1],floor,cell[2])
     n.position=V(cell[1],floor+.58,cell[2]);l.glow.position=V(n.x,n.y+.18,n.z)
    end
   end
   if l.tags=="wall" then l.mount.visible=l.mounted and not home;if not l.mounted then n.visible=false end end
   local opacity=0
   if n.visible then
    opacity=glow
    if pose then
     local dx,dy,dz=pose[1]-n.x,pose[2]-l.glow.y,pose[3]-n.z
     opacity=opacity*haloStrength(dx*dx+dy*dy+dz*dz)
     if opacity>0 then l.glow.angleY=math.deg(math.atan(dx,dz)) end
    end
    local dist=(n.x-g.map.x)^2+(n.z-g.map.y)^2
    if dist<d then nearest,d=n,dist end
   end
   -- Only the transparent billboard fades. The torch and its light follow their original rules.
   l.glow.visible=opacity>0
   if l.glow.visible then l.glow.opacity=opacity end
  end
  if home then lighting:choose(lamps) end
  point.visible=nearest~=nil and not home and not far;point.intensity=point.visible and glow*7 or 0
  if nearest and point.visible then point.position=nearest.position end
  for j,n in ipairs(birds) do local f=(elapsed*.045+j*.035)%1
   n.visible=f<.54;n.position=V(32+f*96,7+j*.55+math.sin(f*11),56+j+f*15);n.angleZ=8*math.sin(elapsed*3+j)
  end
 end
end
return W