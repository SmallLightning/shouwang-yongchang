local D=require("Dora")
local V=D.Vec3
local W={}
-- RGB skylight, direct light, intensity, elevation.
local themes={
 morning={0xbddbd1,0xffeed0,1.55,-42},noon={0xd4ddd8,0xfff4db,1.88,-68},
 sunset={0xd18a72,0xffae77,1.16,-21},night={0x34475b,0x91a8c8,.44,-32},
 siege={0x626c79,0xcfbea9,.95,-39},dawn={0xe8c799,0xffdc95,1.45,-28}}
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
 c.hazeNode=veil;c.weatherRoot=root
 local river=require("village_data").riverLine
 local water,birds,smoke,lamps,plants={},{},{},{},{}
 local farWater=mesh("river-far",0,0,0,1);farWater.visible=true
 for i=1,3 do birds[i]=mesh("bird",55,8,64,1.2) end
 local estate=c.estateScene;local market=g:target("merchant").point
 local function lamp(x,y,z,id,tags)
  local n=mesh(id,x,y,z,1.4);n.visible=false
  local glow=mesh("lamplight",x,y+.05,z+.09,1.3);glow.visible=false
  local mount
  if tags=="wall" then
   mount=assert(D.Model3D("PLACEHOLDER_unit.glb"));root:addChild(mount);mount.scale=V(.13,.52,.13)
   mount:getMaterial(0).baseColor=D.Color(0xff74513c)
  end
  lamps[#lamps+1]={n=n,tags=tags,glow=glow,x=x,z=z,mount=mount}
 end
 for j=-2,2 do lamp(estate.x+j*1.28,1.1,estate.z+1.2,"lantern","home") end
 for _,j in ipairs({-2,-1,1,2}) do lamp(estate.x+j*1.38,1.22,estate.z+.39,"casement","home") end
 for j=-1,1 do lamp(estate.restaurant[1]+j*.86,1.85,estate.restaurant[2]-.42,"lantern","home") end
 for _,p in ipairs({{145,26},{34,100},{17,55},{137,24},{130,23}}) do lamp(p[1],2.4,p[2],"torch","wall") end
 c.v6Lamps=lamps
 local point=D.PointLight3D();root:addChild(point);point.color=D.Color3(0xffb95c);point.range=8;point.intensity=0
 for _,p in ipairs({{market[1]+2,2.4,market[2]-2},{g:target("smith").point[1],2.1,g:target("smith").point[2]},{130,7,125},{102,8,135},{46,7,131}}) do
  smoke[#smoke+1]=mesh("smoke",p[1],p[2],p[3],#smoke>=2 and 6 or 1.2)
 end
 local wash=D.DrawNode();D.Director.ui:addChild(wash,-500)
 local close=c.close;function c:close()wash:removeFromParent();close(self)end
 local shadeRGB,shadeW,shadeH
 local elapsed,timer=0,1;local previous=c.tick
 function c:tick(dt,i,draw)
  previous(self,dt,i,draw);elapsed=elapsed+dt;timer=timer+dt
  if timer<.095 then return end;timer=0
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
  local a,b=themes[name],themes[other or name]
  local sky=blend(a[1],b[1],t)
  if self._lastSky~=sky or self._lastAtmos~=name then
   self._lastSky=sky;self._lastAtmos=name
   local dir=self.h.dir
   if not (dir.active and dir.shot[2]<=2) then D.Director.clearColor=D.Color(0xff000000|sky) end
   haze.baseColor=D.Color(0xff000000|sky)
   g.daylight.color=D.Color3(blend(a[2],b[2],t));g.daylight.intensity=a[3]+(b[3]-a[3])*t
   g.daylight.angles=V(a[4]+(b[4]-a[4])*t,-32,0)
  end
  local far=c.tactics.b and c.tactics.lod and c.tactics.lod.active or false
  local evening={night=1,sunset=.46,siege=.8}
  local glow=(evening[name] or 0)*(1-t)+(evening[other or name] or 0)*t
  local shade={night=.55,sunset=.17,siege=.23,dawn=.07}
  local depth=(shade[name] or 0)*(1-t)+(shade[other or name] or 0)*t
  local color=blend(name=="sunset" and 0x8a412c or 0x10233c,other=="sunset" and 0x8a412c or 0x10233c,t)
  local size=D.View.size
  if shadeRGB~=color or size.width~=shadeW or size.height~=shadeH then
   shadeW,shadeH,shadeRGB=size.width,size.height,color
   local w,h=shadeW/2,shadeH/2;wash:clear()
   wash:drawPolygon({D.Vec2(-w,-h),D.Vec2(w,-h),D.Vec2(w,h),D.Vec2(-w,h)},D.Color(0xff000000|color))
  end
  wash.visible=g.root.visible and depth>.005;wash.opacity=depth
  local nearest,d=nil,math.huge
  for _,l in ipairs(lamps) do
   local n=l.n;n.visible=glow>.08 and (l.tags=="home" and home or l.tags=="wall" and not home)
   if l.tags=="wall" and stage~=l.stage then
    l.stage=stage;local geom=require("FortSurface");local cell=geom.nearest(l.x,l.z,stage)
    l.mounted=cell~=nil
    if cell then
     local floor=geom.height(cell,stage);l.mount.position=V(cell[1],floor+.26,cell[2])
     n.position=V(cell[1],floor+.58,cell[2]);l.glow.position=V(n.x,n.y+.18,n.z)
    end
   end
   if l.tags=="wall" then l.mount.visible=l.mounted and not home;if not l.mounted then n.visible=false end end
   l.glow.visible=n.visible
   if n.visible then
    local pose=c.reviewPose or c.h.r.pose
    if pose then l.glow.angleY=math.deg(math.atan(pose[1]-n.x,pose[3]-n.z)) end
    l.glow.opacity=glow
    local dist=(n.x-g.map.x)^2+(n.z-g.map.y)^2
    if dist<d then nearest,d=n,dist end
   end
  end
  point.visible=nearest~=nil and not far;point.intensity=point.visible and glow*6 or 0;if nearest then point.position=nearest.position end
  for j,n in ipairs(birds) do local f=(elapsed*.045+j*.035)%1
   n.visible=f<.54;n.position=V(32+f*96,7+j*.55+math.sin(f*11),56+j+f*15);n.angleZ=8*math.sin(elapsed*3+j)
  end
  for j,n in ipairs(smoke) do n.visible=j<=2 or stage=="alert";n.angleZ=4*math.sin(elapsed*.58+j);n.angleY=elapsed*9+j end
 end
end
return W