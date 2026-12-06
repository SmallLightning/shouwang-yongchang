local D=require("Dora")
local V=D.Vec3
local Stage={};Stage.__index=Stage

-- The V6 campaign draws the map and the future courtyard from their own assets.
-- The camera host only needs pose nodes before the campaign camera attaches
-- to the map's actual collision world.
function Stage.new()
 local s=setmetatable({root=D.Node3D(),blocks={},actors={},fragments={}},Stage)
 D.Director.entry:addChild(s.root)
 local light=D.DirectionalLight3D()
 light.angles=V(-55,-32,0)
 light.intensity=.72
 s.root:addChild(light)
 s.keyLight=light

 local function actor(id,x,z)
  local root=D.Node3D()
  s.root:addChild(root)
  root.visible=false
  root.position=V(x,.03,z)
  local function anchor(parent,px,py,pz)
   local node=D.Node3D()
   parent:addChild(node)
   node.position=V(px,py,pz)
   return node
  end
  local a={root=root,x=x,z=z,id=id,h=1,heading=0}
  a.legs={anchor(root,-.085,.43,0),anchor(root,.085,.43,0)}
  a.head=anchor(root,0,.97,0)
  a.arms={anchor(root,-.186,.725,0),anchor(root,.186,.725,0)}
  a.jade=anchor(root,0,.65,.105)
  a.sockets={Head=a.head,HandL=a.arms[1],HandR=a.arms[2],FootL=a.legs[1],FootR=a.legs[2],
             JadePendant=a.jade,WeaponGrip=anchor(a.arms[2],0,-.265,0)}
  s.actors[id]=a
  return a
 end
 s.hero=actor("hero",-6,2.75)
 actor("boatman",-7.5,3.43);actor("pei",8.2,-3.2);actor("de",9.6,-3.6)
 actor("instructor",14,.7);actor("vendor",-5,-.65)
 actor("smith",2,-.6);actor("farmer",-11,.6);actor("resident",2,1.7)
 actor("uncle",10,-2.9)
 return s
end

-- Geometry for the small training props and the cinematic effect pool.
function Stage:part(parent,x,y,z,w,h,d,color)
 local n=assert(D.Model3D("PLACEHOLDER_unit.glb"))
 parent:addChild(n)
 n.position=V(x,y,z)
 n.scale=V(w,h,d)
 n:getMaterial(0).baseColor=D.Color(0xff000000|color)
 return n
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
function Stage:close()
 self.root:removeFromParent()
end
return Stage
