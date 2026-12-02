local D=require("Dora")
local V=D.Vec3
local Stage={};Stage.__index=Stage
local clay,wood,stone,roof,cream=0xb48566,0x896447,0xa6a398,0x505d61,0xe3ddc8
function Stage.new()
 local s=setmetatable({root=D.Node3D(),world=D.PhysicsWorld3D(),blocks={},actors={},time=0},Stage)
 D.Director.entry:addChild(s.root);D.Director.entry:addChild(s.world)
 local light=D.DirectionalLight3D();light.angles=V(-55,-32,0);light.intensity=.72;s.root:addChild(light)
 s.keyLight=light
 function s:part(parent,x,y,z,w,h,d,color)
  local n=assert(D.Model3D("PLACEHOLDER_unit.glb"));parent:addChild(n)
  n.position=V(x,y,z);n.scale=V(w,h,d);n:getMaterial(0).baseColor=D.Color(0xff000000|color);return n
 end
 function s:block(x,y,z,w,h,d,color,solid,fade,roll)
  local n=s:part(s.root,x,y,z,w,h,d,color)
  if solid then
   local def=D.BodyDef3D();def.type=D.PhysicsWorld3D.Static
   assert(def:attach(D.FixtureDef3D:box(V(w/2,h/2,d/2))))
   local b=D.Body3D(def,s.world,V(x,y,z),V(roll or 0,0,0));s.root:addChild(b)
   s.blocks[#s.blocks+1]={body=b,node=n,x=x,y=y,z=z,w=w,h=h,d=d,rgb=color,fade=fade,alpha=1,hold=0}
  end
  return n
 end
 local function box(...)return s:block(...)end
 box(0,-.19,0,49,.34,35,0xa6b48a)
 box(0,-.035,5.6,49,.055,4.6,0x639b99)
 for i=-22,22,2 do box(i,-.002,3.28,1.93,.08,.24,stone);box(i,-.002,7.92,1.93,.08,.24,stone) end
 box(1,.015,.5,41,.07,1.8,0xc8bca2);box(5,.02,2,2,.08,6,stone)
 box(5,.12,5.65,2.15,.24,5.5,stone)
 for _,x in ipairs({3.96,6.04}) do
  box(x,.47,5.65,.09,.12,4.6,cream,true)
  for z=3.65,7.7,1 do box(x,.31,z,.13,.59,.13,stone,true) end
 end
 for x=-9,-4,.35 do box(x,.10,3.21,.32,.17,1.85,wood) end
 for _,x in ipairs({-9,-6.5,-4}) do box(x,.25,4.05,.15,.60,.15,wood,true) end
 box(-7,.13,4.98,2.15,.24,.68,wood);box(-7,.28,4.66,2.15,.18,.07,clay)
 box(-7,.28,5.29,2.15,.18,.07,clay)
 for x=-7.8,-6.1,.65 do box(x,.29,4.98,.18,.13,.56,cream) end
 s.rope=box(-7.9,.23,3.94,.88,.05,.07,0xc4a27b)
 for i=1,3 do box(-10+i*.42,.22,2.7,.37,.42,.42,wood) end
 function s:house(x,z,w,h,d,grand)
  local door=grand and 1.5 or .95
  box(x,.025,z,w,.07,d,0xc3aa8c)
  box(x,h/2,z-d/2,w,h,.15,cream,true,true)
  for _,side in ipairs({-1,1}) do
   box(x+side*w/2,h/2,z,.14,h,d,cream,true,true)
   box(x+side*(w+door)/4,h/2,z+d/2,(w-door)/2,h,.16,cream,true,true)
   for i=1,3 do box(x+side*(door/2+(w-door)*i/9),h*.62,z+d/2+.09,.055,.43,.04,wood) end
  end
  box(x,h-.10,z+d/2,door,.2,.16,wood,true,true)
  for _,side in ipairs({-1,1}) do
   local n=box(x,h+.19,z+side*d*.25,w+.47,.17,d*.55+.2,roof,true,true,side*12)
   n.angleX=side*12
  end
  box(x,h+.44,z,w+.55,.15,.18,0x445052,true,true)
  if grand then
   for _,side in ipairs({-1,1}) do box(x+side*1.06,h/2,z+d/2+.36,.16,h,.16,0x925c47,true) end
   box(x,.10,z+d/2+.24,3.2,.18,.54,stone)
   box(x,h*.57,z-d*.32,1.8,.22,.6,wood,true)
  end
 end
 s:house(9,-3.7,5.6,2.4,4,true)
 for _,x in ipairs({-10,-4.8,1}) do s:house(x,-2.5,3.7,1.7,2.8,false) end
 for _,x in ipairs({-11,-5,0}) do
  box(x,.49,-.30,1.35,.16,.67,wood);box(x,1.25,-.30,1.65,.12,.86,0xb77b60)
  for _,dx in ipairs({-.61,.61}) do box(x+dx,.62,-.30,.065,1.26,.065,wood) end
 end
 for _,p in ipairs({{-15,1},{-12,9},{2,9},{-1,-7},{12,2},{14,-2}}) do
  box(p[1],.92,p[2],.24,1.85,.24,wood,true)
  box(p[1],2.28,p[2],1.8,1.12,1.6,0x819976,true,true)
  box(p[1]+.2,2.93,p[2],1.2,.54,1.13,0x91a880,true,true)
 end
 -- Off-stage memory set. No fortification is visible in the 1556 village.
 local ruin=assert(D.Model3D("motion/future-gate-set.glb"));s.root:addChild(ruin);ruin.x=90
 s.gate=box(89.25,1.35,-2.08,1.46,2.7,.18,0x36271d)
 for i=1,5 do s:part(s.gate,-.42+.16*i,0,.52,.015,.94,.03,0x241e18) end
 s.fragments={}
 for i=1,8 do
  local n=box(88+i*.47,.10,-.82+i%3*.22,.22,.15,.29,i%2==0 and 0x4c4642 or 0x635044)
  n.angleY=i*17;s.fragments[i]=n
 end
 -- Independent observation field; scale references only.
 box(160,-.20,0,50,.35,38,0x98a884)
 for i=-2,2 do for j=-2,2 do
  box(160+i*3,.36,j*2.1,.48,.72,.45,i<0 and 0x67778b or 0xb88664)
 end end
 for _,side in ipairs({-1,1}) do
  for j=-3,3 do box(160+j*4,.32,side*12,1.6,.64,.48,wood) end
  for j=-1,1 do box(160+side*14,.72,j*5,.25,1.44,.25,wood);box(160+side*14+.44,1.2,j*5,.80,.44,.065,side<0 and roof or clay) end
 end
 box(160,.015,0,38,.05,1.35,0xbfae91)
 for i=-2,2 do box(160+i*4,.09,-9,2.5,.18,2.6,stone) end
 local function actor(id,x,z,c)
  local root=D.Node3D();s.root:addChild(root)
  local a={root=root,x=x,z=z,id=id,h=1,heading=0}
  local function limb(px,py,pz,w,h,d,col)
   local pivot=D.Node3D();root:addChild(pivot);pivot.position=V(px,py,pz)
   s:part(pivot,0,-h/2,0,w,h,d,col);return pivot
  end
  a.legs={limb(-.085,.43,0,.115,.43,.14,0x48525e),limb(.085,.43,0,.115,.43,.14,0x48525e)}
  s:part(root,0,.58,0,.31,.33,.19,c);s:part(root,0,.457,0,.30,.048,.2,wood)
  a.head=limb(0,.97,0,.205,.225,.194,0xd8aa87)
  s:part(a.head,0,-.025,-.012,.216,.11,.201,0x45454a)
  for _,i in ipairs({-1,1}) do s:part(a.head,i*.052,-.105,.100,.033,.019,.013,0x38383b) end
  a.arms={limb(-.186,.725,0,.08,.265,.10,c),limb(.186,.725,0,.08,.265,.10,c)}
  a.jade=s:part(root,0,.65,.105,.052,.071,.024,0x498c74)
  a.sockets={Head=a.head,HandL=a.arms[1],HandR=a.arms[2],FootL=a.legs[1],FootR=a.legs[2],JadePendant=a.jade}
  local grip=D.Node3D();a.arms[2]:addChild(grip);grip.position=V(0,-.265,0);a.sockets.WeaponGrip=grip
  root.position=V(x,.03,z);s.actors[id]=a;return a
 end
 s.hero=actor("hero",-6,2.75,0x475c81)
 actor("boatman",-7.5,3.43,0x866e54);actor("pei",8.2,-3.2,0x765450);actor("de",9.6,-3.6,0x64766c)
 actor("instructor",14,.7,0x665c4b);actor("vendor",-5,-.65,0xa27959)
 actor("smith",2,-.6,0x676661);actor("farmer",-11,.6,0x848b63);actor("resident",2,1.7,0x82768a)
 actor("uncle",10,-2.9,0x72768c)
 local bow=s:part(s.actors.instructor.sockets.WeaponGrip,0,0,0,.035,.76,.04,wood)
 s.trainingProps={bow,s:part(s.actors.instructor.sockets.WeaponGrip,0,.32,0,.045,1.04,.045,wood),s:part(s.actors.instructor.sockets.WeaponGrip,0,-.07,.03,.31,.42,.07,stone)}
 for _,n in ipairs(s.trainingProps) do n.visible=false end
 return s
end
function Stage:walkable(x,z)
 if math.abs(x)>23 or math.abs(z)>16 then return false end
 if z>3.33 and z<7.84 and not (math.abs(x-5)<.91 or (x>=-9 and x<=-4 and z<4.05)) then return false end
 for _,b in ipairs(self.blocks) do
  if b.y-b.h/2<.92 and b.y+b.h/2>.20 and math.abs(x-b.x)<b.w/2+.13 and math.abs(z-b.z)<b.d/2+.13 then return false end
 end
 return true
end
function Stage:tickActor(a,action,t,phase)
 local stride=action=="walk" and math.sin(t*9)*29 or action=="run" and math.sin(t*14)*46 or 0
 local progress=phase or 0
 a.legs[1].angleX=stride;a.legs[2].angleX=-stride
 a.arms[1].angleX=-stride*.65;a.arms[2].angleX=stride*.65
 if action=="rope" or action=="signal" or action=="touch" then a.arms[2].angleX=-55-13*math.sin(t*3) end
 if action=="listen" then a.head.angleY=9*math.sin(t*.9) else a.head.angleY=action=="idle" and 3*math.sin(t*.85) or 0 end
 if action=="jade" or action=="rewind" then a.arms[2].angleX=-42 end
 if action=="breach" then a.arms[1].angleX=-55;a.arms[2].angleX=-36 end
 a.root.angleZ=action=="fall" and -76*progress or action=="wake" and -76*(1-progress) or 0
 local starting=a.startAt and math.max(0,1-(t-a.startAt)/.18) or 0
 local stopping=a.stopAt and math.max(0,1-(t-a.stopAt)/.20) or 0
 a.root.angleX=action=="run" and 7 or action=="walk" and math.min(5,starting*5) or action=="idle" and -math.min(3,stopping*3) or 0
 a.root.angleY=math.deg(a.heading)
 a.root.position=V(a.x,a.floorY or ((a.z>3.25 and math.abs(a.x-5)<1.1) and .24 or .06),a.z)
end
function Stage:close()self.root:removeFromParent();self.world:removeFromParent()end
return Stage
