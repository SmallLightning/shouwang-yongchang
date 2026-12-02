local D=require("Dora")
local March=require("march")
local V=D.Vec3
local Field={};Field.__index=Field
local colors={0x40666d,0x395581,0x746235,0x665372}
local enemy=0x9d483a
local function group(parent)
 local n=D.Node3D();parent:addChild(n);return n
end
local function part(parent,x,y,z,w,h,d,rgb)
 local m=assert(D.Model3D("PLACEHOLDER_unit.glb"));parent:addChild(m)
 m.position=V(x,y,z);m.scale=V(w,h,d);m:getMaterial(0).baseColor=D.Color(0xff000000|rgb);return m
end
local function line(root,x,z,ex,ez,y,w,color)
 local dx,dz=ex-x,ez-z
 local n=part(root,(x+ex)/2,y,(z+ez)/2,w,.09,math.max(.01,math.sqrt(dx*dx+dz*dz)),color)
 n.angleY=math.deg(math.atan(dx,dz));return n
end
local function label(root)
 local t=D.Label("sarasa-mono-sc-regular",17);t.color3=D.Color3(0xfff3d8)
 t.outlineWidth=.16;t.outlineColor=D.Color(0xff312f2a);root:addChild(t);return t
end
local function proxy(root,name,x,z)
 local n=assert(D.Model3D((name=="hostile-bow" and "quality_models/" or "battle/models/")..name..".glb"));root:addChild(n)
 n.position=V(x or 0,0,z or 0);return n
end
local function pathAt(u)
 local src=March[u.zone][u.zone].points[1]
 if u.eta<=0 then return src[1],src[2],0 end
 local t=(u.duration-u.eta)*2.45
 for i=2,#u.path.points do
  local a,b=u.path.points[i-1],u.path.points[i];local dx,dz=b[1]-a[1],b[2]-a[2];local len=math.sqrt(dx*dx+dz*dz)
  if len>.00001 and t<=len then return a[1]+dx*t/len,a[2]+dz*t/len,math.deg(math.atan(dx,dz)) end
  t=t-len
 end
 local p=u.path.points[#u.path.points];return p[1],p[2],0
end
function Field.new(parent)
 local self=setmetatable({root=group(parent),squads={},zones={},pads={},routes={},time=0},Field)
 self.overlay=D.Node();D.Director.ui:addChild(self.overlay)
 for i=1,4 do
  local p=March[i][i].points[1];self.pads[i]=p
  local n=group(self.root);local men={}
  for j=1,6 do men[j]=proxy(n,"unit"..i,((j-1)%3-1)*1.12,j>3 and 1.0 or -.4) end
  proxy(n,"flag"..i)
  local sel=proxy(n,"selection")
  local text=label(self.overlay)
  local missile=part(self.root,0,0,0,.045,.045,.68,0xbcb292);missile.visible=false
  self.squads[i]={node=n,men=men,sel=sel,text=text,missile=missile}
 end
 -- Short approach glyphs describe game pressure, without introducing new world routes.
 local bearings={{.88,-.47},{-.64,.77},{-.30,-.954}}
 for i=1,3 do
  local p=self.pads[i];local n=group(self.root);n.position=V(p[1],.12,p[2])
  proxy(n,"zone"..i)
  local dir=bearings[i];local marks=group(n);local wave=group(n)
  for j=1,3 do
   local z=5.5+2*j;local x0,z0=dir[1]*z,dir[2]*z
   for _,sg in ipairs({-1,1}) do line(marks,x0,z0,x0+dir[1]*1.1+sg*dir[2]*.72,z0+dir[2]*1.1-sg*dir[1]*.72,.32,.23,enemy) end
  end
  local hostile={};for j=1,4 do hostile[j]=proxy(wave,j==4 and "hostile-bow" or "unit5",(j-2.5)*.78,j%2*.67) end
  local txt=label(self.overlay)
  local bar=part(n,0,4.2,0,3.8,.25,.35,enemy)
  self.zones[i]={node=n,marks=marks,wave=wave,dir=dir,hostile=hostile,bar=bar,text=txt}
 end
 return self
end
function Field:route(i,path)
 local prev=self.routes[i];if prev and prev.path==path then return end
 if prev then prev.node:removeFromParent();self.routes[i]=nil end
 if not path then return end
 local root=group(self.root);self.routes[i]={path=path,node=root}
 for j=2,#path.points do local a,b=path.points[j-1],path.points[j];line(root,a[1],a[2],b[1],b[2],.48,.36,colors[i]) end
end
function Field:update(b,selectedZone,dt)
 self.time=self.time+dt
 local slots={};for i,u in ipairs(b.units) do
  local s=self.squads[i];local x,z,yaw=pathAt(u)
  if u.eta==0 then slots[u.zone]=(slots[u.zone] or 0)+1;x=x+(slots[u.zone]-1)*3.5 end
  local engaged=b.phase=="交战" and u.eta==0 and u.zone<=3 and b.pressure[u.zone]>0
  local direction=self.zones[u.zone] and self.zones[u.zone].dir
  if direction and u.eta==0 then yaw=math.deg(math.atan(direction[1],direction[2])) end
  local contact=b.lastContact and b.lastContact[i]
  if contact and engaged and (s.hitClock~=contact.time or s.hitWave~=b.wave) then
   s.hitClock,s.hitWave,s.hitSlot,s.pulse=contact.time,b.wave,contact.slot,self.time
  end
  local age=self.time-(s.pulse or -10)
  local progress=math.min(1,age/.34)
  s.missile.visible=engaged and u.kind==1 and progress<1
  if s.missile.visible then
   local zone=self.zones[u.zone];local target=self.pads[u.zone]
   local tx=target[1]+zone.dir[1]*math.max(2.1,9-b.clock*1.55)
   local tz=target[2]+zone.dir[2]*math.max(2.1,9-b.clock*1.55)
   s.missile.position=V(x+(tx-x)*progress,1.25+.95*math.sin(progress*math.pi),z+(tz-z)*progress)
   s.missile.angleY=math.deg(math.atan(tx-x,tz-z))
  end
  s.x,s.z=x,z;s.node.position=V(x,.23,z);s.node.angleY=yaw;s.sel.visible=i==b.selected
  for j,n in ipairs(s.men) do
   n.visible=j<=u.count
   local moving=u.eta>0 and b.phase=="交战"
   local pulse=engaged and age<.38 and (j==s.hitSlot or j==(s.hitSlot or 0)%6+1) and math.sin(math.pi*math.min(1,age/.38)) or 0
   n.y=moving and .075*math.abs(math.sin(self.time*9+j)) or 0
   n.angleX=u.kind==2 and -21*pulse or u.kind==3 and 10*pulse or -9*pulse
   n.z=(j>3 and 1 or -.4)+(u.kind==2 and .34*pulse or 0)
  end
  s.text.text=(i==4 and "预备" or b.types[u.kind]).." · "..u.count
  self:route(i,u.eta>0 and u.path or nil)
 end
 for i,s in ipairs(self.zones) do
  local p=b.pressure[i];local live=b.phase=="交战" and p>0;local ratio=math.min(1,p/12)
  s.wave.visible=live;s.marks.visible=live or b.phase~="交战" and i==(4-b.wave)%3+1
  s.bar.visible=live;s.bar.scale=V(math.max(.05,ratio*4.8),.36,.42)
  local dist=math.max(2.1,9-b.clock*1.55)
  s.wave.position=V(s.dir[1]*dist,.12,s.dir[2]*dist);s.wave.angleY=math.deg(math.atan(-s.dir[1],-s.dir[2]))
  for j,n in ipairs(s.hostile) do n.visible=j<=math.ceil(ratio*4);n.y=live and dist>2.2 and .08*math.abs(math.sin(self.time*8+j)) or 0
   local hit=0;for k,u in ipairs(b.units) do local sq=self.squads[k];if live and u.zone==i and sq.hitWave==b.wave and sq.pulse and self.time-sq.pulse<.34 and j==(sq.hitSlot or 0)%4+1 then hit=1 end end
   n.angleX=hit*14;n.z=(j==4 and -1.55 or j%2*.67)+hit*.13 end
  s.text.text=(i==selectedZone and "◇" or "")..b.zones[i]..(live and (" %.0f"):format(p) or "")
 end
end
function Field:labels(pose)
 local x,y,z=pose[1],pose[2],pose[3]
 local fx,fy,fz=pose[4]-x,pose[5]-y,pose[6]-z
 local length=math.sqrt(fx*fx+fy*fy+fz*fz);fx,fy,fz=fx/length,fy/length,fz/length
 local horiz=math.sqrt(fx*fx+fz*fz);local rx,rz=-fz/horiz,fx/horiz
 local ux,uy,uz=-fy*fx/horiz,horiz,-fy*fz/horiz
 local size=D.View.size;local scale=size.height*.5/math.tan(math.rad(D.View.fieldOfView)*.5)
 local function place(item,px,pz,height,offset)
  local ax,ay,az=px-x,height-y,pz-z;local depth=ax*fx+ay*fy+az*fz
  item.inFront=depth>.1;item.text.visible=item.inFront
  if depth>.1 then
   local sx=(ax*rx+az*rz)*scale/depth;local sy=(ax*ux+ay*uy+az*uz)*scale/depth+offset
   item.text.position=D.Vec2(sx,sy)
   item.screenX,item.screenY=size.width*.5+sx,size.height*.5-sy
  end
 end
 for _,s in ipairs(self.squads) do place(s,s.x,s.z,1.4,-14);s.selected=s.sel.visible end
 for i,s in ipairs(self.zones) do local p=self.pads[i];place(s,p[1],p[2],3.4,14) end
 -- Prefer the selected squad label where two projections overlap. Hit targets retain world anchors.
 local occupied={}
 local function declutter(s)
  if not s.text.visible then return end
  for _,o in ipairs(occupied) do
   if math.abs(o[1]-s.screenX)<73 and math.abs(o[2]-s.screenY)<20 then s.text.visible=false;return end
  end
  occupied[#occupied+1]={s.screenX,s.screenY}
 end
 for _,s in ipairs(self.squads) do if s.selected then declutter(s) end end
 for _,s in ipairs(self.squads) do if not s.selected then declutter(s) end end
 for _,s in ipairs(self.zones) do declutter(s) end
end
function Field:pick(mx,my)
 local v,win=D.View.size,D.App.visualSize;local x,y=mx*v.width/win.width,my*v.height/win.height
 local best,kind,id=math.huge
 for _,list in ipairs({{self.squads,"squad"},{self.zones,"zone"}}) do
  for i,s in ipairs(list[1]) do if s.inFront and s.screenX then
   local dx,dy=x-s.screenX,y-s.screenY;local d=(dx/40)^2+(dy/18)^2
   if d<1 and d<best then best,kind,id=d,list[2],i end
  end end
 end
 return kind,id
end
function Field:close()self.root:removeFromParent();self.overlay:removeFromParent()end
return Field
