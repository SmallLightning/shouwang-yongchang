local D=require("Dora")
local S={}
local function mesh(parent,name)
 local n=assert(D.Model3D("v3models/"..name..".glb"));parent:addChild(n);return n
end
function S.crew(parent,hostile)
 local body=mesh(parent,hostile and "raider-oarsman" or "boatman")
 local oar=mesh(body,"oar");oar.position=D.Vec3(.32,.72,0);return body,oar
end
function S.update(field,b,part,line,group)
 field.captureRings=field.captureRings or {}
 for z,progress in ipairs(b.capture or {}) do
  local ring=field.captureRings[z]
  if progress>0 and not ring then
   ring=group(field.root);field.captureRings[z]=ring
   local p=field.pads[z];ring.position=D.Vec3(p[1],field.map:elevation(p[1],p[2])+.19,p[2])
   for i=0,15 do
    local a=i*math.pi/8;local c=a+.29
    line(ring,3.2*math.cos(a),3.2*math.sin(a),3.2*math.cos(c),3.2*math.sin(c),.02,.17,i%4==0 and 0xeac27a or 0xce4835)
   end
  end
  if ring then
   ring.visible=progress>0
   if ring.visible then local r=1+.09*math.sin(D.App.totalTime*5);ring.scale=D.Vec3(r,1,r) end
  end
 end
 local route=b.heroRoute
 if route~=field.heroTrail then
  field.heroTrail=route;field.routeParts={};field.trailCursor=1
  if route then
   local x,z=route.x,route.z
   for _,p in ipairs(route.points) do
    local dx,dz=p[1]-x,p[2]-z;local length=math.sqrt(dx*dx+dz*dz)
    for j=0,math.ceil(length/2.3)-1 do
     local t=j*2.3/length;local f=math.min(1,t+1.35/length)
     field.routeParts[#field.routeParts+1]={x+t*dx,z+t*dz,x+f*dx,z+f*dz}
    end
    x,z=p[1],p[2]
   end
  end
  for _,node in ipairs(field.trailPool or {}) do node.visible=false end
 end
 if field.routeParts then
  field.trailPool=field.trailPool or {}
  for j=field.trailCursor,math.min(#field.routeParts,field.trailCursor+2) do
   local p=field.routeParts[j];local dx,dz=p[3]-p[1],p[4]-p[2];local node=field.trailPool[j]
   if not node then node=part(field.root,0,0,0,1,1,1,0x76c1ad);field.trailPool[j]=node end
   node.position=D.Vec3((p[1]+p[3])*.5,.22+field.map:elevation(p[1],p[2]),(p[2]+p[4])*.5)
   node.scale=D.Vec3(.16,.07,math.sqrt(dx*dx+dz*dz));node.angleY=math.deg(math.atan(dx,dz));node.visible=true
   field.trailCursor=j+1
  end
 end
 field.props=field.props or {}
 for _,n in pairs(field.props) do n.visible=false end
 for z,slot in pairs(b.devices or {}) do for kind,prop in pairs(slot) do
  local key=kind..z;local n=field.props[key];if not n then n=mesh(field.root,kind);field.props[key]=n end
  n.position=D.Vec3(prop.mountX or prop.x,(prop.mountY or 0)+.08,prop.mountZ or prop.z);n.visible=not prop.used
 end end
 if b.boss and b.boss.hp>0 then
  if not field.standard then field.standard=mesh(field.root,"boss-standard") end
  local e=b.boss;field.standard.visible=true;field.standard.position=D.Vec3(e.x,(e.floorY or 0)+.9,e.z);field.standard.angleY=math.deg(e.yaw)
 elseif field.standard then field.standard.visible=false end
end
return S