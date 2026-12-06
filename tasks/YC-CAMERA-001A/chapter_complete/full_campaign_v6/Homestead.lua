local D=require("Dora")
local Startup=require("CampaignStartup")
local E=require("Estate")
local Furniture=require("HomeFurniture")
local Layout=require("HomeLayout")
local A=require("APackActors")
local V=D.Vec3
local H={}
local gardenKinds={"greens","rice","citrus"}
local gardenActions={plant=true,water=true,harvest=true}
local function fade(mat,old,target,k)
 local value=old+(target-old)*k
 if math.abs(value-target)<.003 then value=target end
 if math.abs(value-old)>.0001 then
  mat.alphaMode=value<1 and 2 or 0
  mat.baseColor=D.Color((math.floor(value*255+.5)<<24)|0xffffff)
 end
 return value
end
local function gardenMesh(parent,name,x,z)
 local path="scene_new/garden/"..name..".glb"
 local node=assert(D.Model3D(path),path)
 parent:addChild(node);node.position=V(x,0,z)
 Startup.checkpoint()
 return node
end
local function mesh(parent,name,x,z,y,shared)
 local reuse={["PROP-FOOD-DISH-05"]="v6models/cake.glb",["PROP-FOOD-DISH-06"]="v6models/crab.glb",["furn-palace-lamp"]="v6models/palace-lamp.glb",["furn-table"]="models/north-house-01-table.glb",["furn-stool"]="models/north-house-01-stool-west.glb",["furn-crate"]="models/cargo-crate.glb"}
 local modern=name=="villa-roof" or name=="restaurant-roof" or ({["furn-bonsai"]=true,["furn-lotus"]=true,["garden-grid"]=true})[name]
 local n=assert(D.Model3D(modern and "v3models/"..name..".glb" or reuse[name] or (shared and "stages/" or "v2models/")..name..".glb"));parent:addChild(n);n.position=V(x,y or 0,z)
 Startup.checkpoint()
 return n
end
function H.install(c)
 local g,m=c.g,c.g.map;local root=D.Node3D();g.root:addChild(root);root.visible=false
 local h={root=root,plots={},crops={},cells={},chairs={},rot=0,piece=1,cell=1}
 c.estateScene=h
 local sites=require("EstateSites")
 local x,z=table.unpack(sites.villa);h.x,h.z=x,z
 local rx,rz=table.unpack(sites.restaurant);local sx,sz=table.unpack(sites.shop);h.restaurant={rx,rz+2.15};h.shop={sx,sz+2.1}
 local fixtures={}
 local sceneryParts={}
 local function sceneryBox(x,y,z,w,height,d)
  sceneryParts[#sceneryParts+1]={x=x,y=y,z=z,w=w,h=height,d=d,yaw=0}
 end
 local function furnish(name,px,pz,base)
  base=base or 0
  fixtures[#fixtures+1]={name,px,pz,0,base}
  if name~="stove" then
   for _,part in ipairs(Furniture.cameraParts(name)) do
    sceneryBox(px+part[1],base+part[2],pz+part[3],part[4],part[5],part[6])
   end
  end
  return mesh(root,name=="stove" and name or "furn-"..name,px,pz,base)
 end
 local function awning(ax,az)
  mesh(root,"shop-awning",ax,az)
  for _,dx in ipairs({-1.545,1.545}) do
   for _,p in ipairs({{.110,2.035},{.745,1.845}}) do
    local px,pz=ax+dx,az+p[1]
    fixtures[#fixtures+1]={"awning-foot",px,pz}
    sceneryBox(px,p[2]*.5,pz,.105,p[2],.105)
    sceneryBox(px,.037,pz,.174,.074,.174)
   end
  end
  for _,p in ipairs({{.20,1.978},{.46,1.924},{.72,1.871}}) do
   sceneryBox(ax,p[2],az+p[1],3.358,.080,.262)
  end
  sceneryBox(ax,1.799,az+.858,3.46,.076,.104)
 end
 gardenMesh(root,"estate-enclosure",x,z)
 local villaZ=z+Layout.villa.z
 local porchZ=villaZ+Layout.villa.halfDepth
 h.shell=gardenMesh(root,"estate-villa-shell",x,villaZ)
 h.roof=mesh(root,"villa-roof",x,villaZ)
 h.roofMaterial=h.roof:getMaterial(0)
 h.wallMaterials={};h.wallAlpha={1,1,1,1}
 for i=1,4 do h.wallMaterials[i]=assert(h.shell:getMaterial(i),"villa wall material "..i) end
 for _,parts in ipairs({Layout.courtyardWalls,Layout.galleryPosts}) do
  for _,p in ipairs(parts) do sceneryBox(x+p[1],p[2],z+p[3],p[4],p[5],p[6]) end
 end
 for i,p in ipairs(Layout.courtyardCaps) do
  local px,py,pz,w,height,d=table.unpack(p)
  local startMiter,endMiter=table.unpack(Layout.courtyardCapMiters[i])
  local base=py-height*.5
  local clay=height-.014
  local profile={{.014,.88},{.40*clay,1},{.38*clay,.55},{.22*clay,.14}}
  for _,band in ipairs(profile) do
   local rise,span=band[1],band[2]
   local breadth,depth=w,d
   local cx,cz=x+px,z+pz
   local half=math.min(w,d)*span*.5
   local near=startMiter~=0 and half or 0
   local far=endMiter~=0 and half or 0
   if d>w then
    breadth,depth=w*span,d+near+far
    cz=cz+(far-near)*.5
   else
    breadth,depth=w+near+far,d*span
    cx=cx+(far-near)*.5
   end
   sceneryBox(cx,base+rise*.5,cz,breadth,rise,depth)
   base=base+rise
  end
 end
 h.veranda=gardenMesh(root,"estate-veranda",x,porchZ)
 h.awningMaterial=assert(h.veranda:getMaterial(1),"veranda awning material")
 local function merchantRoom(name,px,pz,site,walls,shellId,roofId)
  local room={x=px,z=pz,site=site,alphas={1,1,1,1},materials={},parts={}}
  room.shell=gardenMesh(root,shellId,px,pz)
  room.roof=mesh(root,roofId,px,pz,site.roofLift)
  room.roofMaterial=room.roof:getMaterial(0)
  if name=="restaurant" then room.upperMaterial=assert(room.shell:getMaterial(5)) end
  for i=1,4 do room.materials[i]=assert(room.shell:getMaterial(i)) end
  for _,p in ipairs(walls) do
   room.parts[#room.parts+1]={x=px+p[1],y=p[2],z=pz+p[3],w=p[4],h=p[5],d=p[6],yaw=0}
  end
  room.parts[#room.parts+1]={x=px,y=(site.doorHead+site.wallTop)*.5,z=pz+site.halfDepth,
   w=site.opening*2,h=site.wallTop-site.doorHead,d=site.thickness,yaw=0}
  return room
 end
 h.merchantRooms={
  restaurant=merchantRoom("restaurant",rx,rz,Layout.restaurant,Layout.restaurantWalls,"estate-riverside-inn","restaurant-roof"),
  shop=merchantRoom("shop",sx,sz,Layout.shop,Layout.shopWalls,"estate-cabinet-shop","BLD-FURNITURE-SHOP-01-roof"),
 }
 local roomBodies={}
 local function inRoom(room)
  return math.abs(m.x-room.x)<room.site.halfWidth and math.abs(m.y-room.z)<room.site.halfDepth
 end
 local previousIgnore=c.h.r.stage.ignoreCameraBody
 c.h.r.stage.ignoreCameraBody=function(body)
  local room=roomBodies[body]
  return room and inRoom(room) or previousIgnore and previousIgnore(body)
 end
 local path=Layout.path
 gardenMesh(root,"estate-path",x+(path.left+path.right)*.5,z+(path.near+path.far)*.5)
 local diningFloor=Layout.restaurant.floor
 for _,off in ipairs({-1.5,1.5}) do
  furnish("table",rx+off,rz-.35,diningFloor);furnish("stool",rx+off,rz+.28,diningFloor)
 end
 awning(rx,rz+2.46);awning(sx,sz+1.79)
 local stoveX,stoveZ=rx-2.10,rz+3.07
 h.stove=furnish("stove",stoveX,stoveZ)
 sceneryBox(stoveX,.040,stoveZ+.015,.76,.080,.64)
 for _,dx in ipairs({-.281,.281}) do
  sceneryBox(stoveX+dx,.306,stoveZ+.006,.181,.457,.60)
 end
 sceneryBox(stoveX,.308,stoveZ-.247,.420,.46,.104)
 sceneryBox(stoveX,.458,stoveZ+.270,.500,.077,.115)
 sceneryBox(stoveX,.570,stoveZ+.015,.752,.159,.624)
 furnish("shelf",sx-.80,sz+2.09);furnish("pot",sx-2.07,sz+2.42)
 h.grid=mesh(root,"garden-grid",x,z);h.grid.visible=false
 local servingX,servingZ=rx+1.1,rz+1.72
 h.dishes={};for i=1,#E.recipes do h.dishes[i]=mesh(root,"PROP-FOOD-DISH-0"..i,servingX,servingZ,diningFloor+.46);h.dishes[i].visible=false end
 furnish("table",servingX,servingZ,diningFloor);furnish("chair",sx+.92,sz+2.16)
 h.guests={};for _,id in ipairs({"boatman","uncle","vendor","smith","resident"}) do local guest=require("QualityVillage").citizen(root,id);guest.root.position=V(rx+.8,0,rz+2.5);h.guests[#h.guests+1]=guest end
 h.memorial={x+1.58,z+2.58}
 local stele=mesh(root,"memory-stele",h.memorial[1],h.memorial[2],0,true)
 stele.angleY=-90
 fixtures[#fixtures+1]={"stele",h.memorial[1],h.memorial[2],3}
 local x0,x1,z0,z1=table.unpack(Layout.garden)
 local pondX,pondZ=x+(x0+x1)*.5,z+(z0+z1)*.5
 gardenMesh(root,"estate-pond",pondX,pondZ)
 fixtures[#fixtures+1]={"garden-pond",pondX,pondZ}
 local rim=Layout.pond
 for _,px in ipairs({x0+rim.endWidth*.5,x1-rim.endWidth*.5}) do
  sceneryBox(x+px,rim.rim*.5,pondZ,rim.endWidth,rim.rim,z1-z0)
 end
 for _,pz in ipairs({z0+rim.sideWidth*.5,z1-rim.sideWidth*.5}) do
  sceneryBox(pondX,rim.rim*.5,z+pz,x1-x0-2*rim.endWidth,rim.rim,rim.sideWidth)
 end
 h.plots=Layout.plots(x,z)
 for i,p in ipairs(h.plots) do
  local px,pz=p[1],p[2]
  fixtures[#fixtures+1]={"crop-bed",px,pz}
  gardenMesh(root,"courtyard-bed",px,pz);h.crops[i]={}
 end
 h.cropHint=assert(D.Model3D("fx/corners.glb"))
 root:addChild(h.cropHint);h.cropHint.visible=false
 h.cropHint.scale=V(.218,.12,.232)
 h.cropHint:getMaterial(0).baseColor=D.Color(0xffbba977)
 h.cells=Layout.cells(x,z)
 h.preview=mesh(root,"furn-table",x,z);h.preview.visible=false
 local post=require("registry_data").targets.de;local pp=post and post.point or {132,55}
 -- Keep the notice and its interaction on the paved side of the instructor.
 h.drill={pp[1]+2.0,pp[2]-.97}
 h.drillPost=mesh(g.root,"MIL-DRILL-POST-01",h.drill[1],h.drill[2])
 local trail=mesh(g.root,"step-trail",x,z);trail.visible=false
 local radius=m.data.actor.radius
 local function estateActive()
  local s=g.story
  return s.day==9 and s.page~="纪事" and not c.tactics.b
 end
 local elevation=m.elevation
 function m:elevation(px,pz)
  local ground=elevation(self,px,pz)
  if not estateActive() then return ground end
  local level=Layout.yardFloor(px-x,pz-z) or Layout.floor(Layout.restaurant,px-rx,pz-rz)
    or Layout.floor(Layout.shop,px-sx,pz-sz)
  return level and math.max(level,ground) or ground
 end
 local function groundAt(p) return m:elevation(p[1],p[2]) end
 local function removeContact(item)
  local body=item.contact
  if not body then return end
  if m.sceneCollision then m.sceneCollision.byBody[body]=nil end
  body:removeFromParent()
  g.native.count=g.native.count-1
  item.contact=nil
 end
 local function setContact(item,p,base,rot)
  local yaw=rot*90
  local sin,cos=math.sin(math.rad(yaw)),math.cos(math.rad(yaw))
  local parts={}
  for _,b in ipairs(Furniture.cameraParts(E.ids[item.id])) do
   parts[#parts+1]={x=p[1]+b[1]*cos+b[3]*sin,y=base+b[2],z=p[2]-b[1]*sin+b[3]*cos,
    w=b[4],h=b[5],d=b[6],yaw=yaw+(b[7] or 0)}
  end
  item.contact=g.native:compound(p[1],base,p[2],yaw,parts)
  if m.sceneCollision then m.sceneCollision.byBody[item.contact]=true end
 end
 function h:canTend(index)
  local point=self.plots[index]
  if not point or not estateActive() or not self.root.visible or g.story.page~="探索"
   or c.h.dir.active or c.airAge or c.calendar.active or g.uiState.roadText then return false end
  local px,pz=m.x,m.y
  if math.abs(px-x)>=8 or math.abs(pz-z)>=7.1 or
   (px-point[1])^2+(pz-point[2])^2>=2.15^2 or
   math.abs(m.z-m:elevation(px,pz))>.36 or not m:clear(px,pz,m.z) then return false end
  return not g.native:hit(px,m.z+.86,pz,point[1],.215,point[2])
 end
 function h:closestPlot()
  local nearest,best=nil,2.15^2
  for j,point in ipairs(self.plots) do
   local distance=(m.x-point[1])^2+(m.y-point[2])^2
   if distance<best and self:canTend(j) then nearest,best=j,distance end
  end
  return nearest
 end
 function h:placementClear(cell,id,rot,state,source)
  local p=self.cells[cell]
  local name=E.ids[id]
  if Furniture.blocks(name,p[1],p[2],rot,m.x,m.y,m.z-groundAt(p),radius) then return false,"请先让开家具位置" end
  for _,f in ipairs(fixtures) do
   if Furniture.overlap(name,p[1],p[2],rot,f[1],f[2],f[3],f[4] or 0) then return false,"家具会占用已有摆件" end
  end
  for i,q in ipairs(self.cells) do
   local other=state["cell"..i]
   if i~=cell and i~=source and other
    and Furniture.overlap(name,p[1],p[2],rot,E.ids[other],q[1],q[2],state["rot"..i] or 0) then
    return false,"家具会与相邻摆件重叠"
   end
  end
  return true
 end
 local original=m.clear
 function m:clear(px,pz,foot,ignoreScene,fromX,fromZ)
  if not original(self,px,pz,foot,ignoreScene,fromX,fromZ) then return false end
  if not estateActive() then return true end
  -- An older save can have the player inside a piece. Keep the saved position
  -- and allow a movement step only if it gets farther out of the overlap.
  if not fromX and (px-self.x)^2+(pz-self.y)^2<=.05^2 then fromX,fromZ=self.x,self.y end
  local a,b=math.abs(px-x),pz-z
  local blocked=Layout.blocked
  if a<8.5 and math.abs(b)<7.6 and blocked(Layout.courtyardWalls,x,z,px,pz,radius,fromX,fromZ) then return false end
  if a<5.3 and math.abs(b+.2)<2.0 and blocked(Layout.galleryPosts,x,z,px,pz,radius,fromX,fromZ) then return false end
  if a<5.3 and math.abs(b-Layout.villa.z)<3.1
   and blocked(Layout.villaWalls,x,z+Layout.villa.z,px,pz,radius,fromX,fromZ) then return false end
  if math.abs(px-rx)<3.25 and math.abs(pz-rz)<2.75
   and blocked(Layout.restaurantWalls,rx,rz,px,pz,radius,fromX,fromZ) then return false end
  if math.abs(px-sx)<2.3 and math.abs(pz-sz)<2.05
   and blocked(Layout.shopWalls,sx,sz,px,pz,radius,fromX,fromZ) then return false end
  if ignoreScene then return true end
  foot=foot or self:elevation(px,pz)
  for _,f in ipairs(fixtures) do
   if Furniture.blocks(f[1],f[2],f[3],f[4] or 0,px,pz,foot-(f[5] or 0),radius,fromX,fromZ) then return false end
  end
  local e=g.story.estate
  if e and a<8 and math.abs(b)<7.4 then
   for i,p in ipairs(h.cells) do
    local id=e["cell"..i]
    if id and Furniture.blocks(E.ids[id],p[1],p[2],e["rot"..i] or 0,px,pz,foot-groundAt(p),radius,fromX,fromZ) then return false end
   end
  end
  return true
 end
 function h:showFurniturePreview(show)
  local e=E.state(g.story)
  local cell,piece=self.cell,self.piece
  local p=self.cells[cell]
  local occupied=e["cell"..cell]
  if not show or not p or occupied and not self.moveFrom then self.preview.visible=false;return end
  if self.previewID~=piece then
   self.preview:removeFromParent()
   self.preview=mesh(root,"furn-"..E.ids[piece],p[1],p[2])
   self.previewID=piece
   self.previewTint=nil
   self.previewBase=self.preview:getLocalBoundsMin().y
  end
  local valid=(not occupied or self.moveFrom==cell) and (self.moveFrom or (e["furn"..piece] or 0)>0)
      and self:placementClear(cell,piece,self.rot,e,self.moveFrom)
  local tint=valid and 0x99c8dfbb or 0x99e29373
  if self.previewTint~=tint then
   local mat=self.preview:getMaterial(0)
   mat.alphaMode=2;mat.baseColor=D.Color(tint);self.previewTint=tint
  end
  self.preview.visible=true;self.preview.angleY=self.rot*90
  self.preview.position=V(p[1],groundAt(p)-(self.previewBase or 0)+.001,p[2])
 end
 function c:openEstate(key,i) self.homeMenu=key;h.message=nil;h.pick=i;g.route=nil;h.cooking=nil;h.moveFrom=nil;h.previewOnCell=nil;self.h.ui:flush() end
 function c:enterEstate(fresh)
  if fresh then
   self:title()
   if g:restore() and g.story.optional.atHome then self.calendarDay=g.story.day;self.calendarStory=g.story;self.calendar.active=false;self.calendar.root.visible=false;return end
   self:title();self.homeOriginal=g.savePath
   g.savePath=D.Path(g.savePath:gsub("[^/\\]+$",""),"homestead-preview.sav")
   if g:restore() and g.story.optional.atHome then self.calendarDay=g.story.day;self.calendarStory=g.story;self.calendar.active=false;self.calendar.root.visible=false;return end
   g.story.name="顾溯川"
  end
  local s=g.story;s.step=31;s.page="探索";s.day=9;s.optional.atHome=true;s.optional.completedFort=true
  self.calendarDay=9;self.calendarStory=s;self.firstDawn=true;self.calendar.active=false;self.calendar.root.visible=false
  E.state(s);m.x,m.y=x,z+4.8;m.z=m:elevation(m.x,m.y);g:save()
 end
 function c:estateAction(k,i,v)
  local checkpoint
  if gardenActions[k] then
   if self.homeMenu~="plot" or h.pick~=i or not h:canTend(i) then
    h.message="请在菜畦旁照料";return false
   end
   if k=="plant" and not E.crops[v] then return false end
   checkpoint={}
   for key,value in pairs(E.state(g.story)) do checkpoint[key]=value end
  end
  if E.act(g.story,k,i,v) then
   if checkpoint then
    local ok,saved=pcall(g.save,g)
    if not ok or not saved then
     g.story.estate=checkpoint
     if not ok then g.log(tostring(saved)) end
     h.message="保存失败，请重试";return false
    end
   else g:save() end
   h.message="已办妥";self:emit("UI_CONFIRM");return true
  end
  h.message="条件尚未满足";return false
 end
 function c:memoryEntry(key)
  self.homeMenu=nil;g:save();local homeSlot=g.savePath;local orig=self.homeOriginal;self.homeOriginal=nil
  self:selectChapter(key=="folk" and "chapter4" or key=="challenge" and "chapter4" or key)
  self.homeOriginal=orig;self.memoryReturn=homeSlot;self.replayEnds=({chapter1=15,chapter2=21,chapter3=27,chapter4=32})[key];g.savePath=D.Path(homeSlot:gsub("[^/\\]+$",""),"memory-replay.sav")
  local s=g.story
  if key=="folk" then s.step=31;s.day=9;s.page="纪事";s.film="folk";self.returnAfterFilm=true
  elseif key=="challenge" then s.step=29;s.day=8;s:act("uncle");s:finishTalk();self.returnAfterBattle=true end
 end
 function c:resumeEstate()
  self.returnAfterFilm=nil;self.returnAfterBattle=nil;self:title();assert(g:restore());self.calendarDay=g.story.day;self.calendarStory=g.story
 end
 function c:updateEstate(dt)
  local s=g.story
  trail.visible=(g.dashTime or 0)>0 and s.page=="探索" and not self.homeMenu
  if trail.visible then trail.angleY=math.deg(math.atan(g.dashX,g.dashZ));trail.position=V(m.x-.28*g.dashX,m:elevation(m.x,m.y),m.y-.28*g.dashZ) end
  root.visible=estateActive()
  for _,room in pairs(h.merchantRooms) do
   if root.visible and not room.body then
    room.body=g.native:compound(room.x,0,room.z,0,room.parts)
    roomBodies[room.body]=room
    if m.sceneCollision then m.sceneCollision.byBody[room.body]=true end
   elseif not root.visible and room.body then
    if m.sceneCollision then m.sceneCollision.byBody[room.body]=nil end
    roomBodies[room.body]=nil
    room.body:removeFromParent();g.native.count=g.native.count-1;room.body=nil
   end
  end
  if root.visible and not h.sceneryBody then
   h.sceneryBody=g.native:compound(rx,0,rz,0,sceneryParts)
   if m.sceneCollision then m.sceneCollision.byBody[h.sceneryBody]=true end
  elseif not root.visible and h.sceneryBody then
   if m.sceneCollision then m.sceneCollision.byBody[h.sceneryBody]=nil end
   h.sceneryBody:removeFromParent();g.native.count=g.native.count-1;h.sceneryBody=nil
  end
  if not root.visible then
   if h.furnitureActive then
    for _,item in pairs(h.chairs) do removeContact(item) end
    h.furnitureActive=nil
   end
   return
  end
  h.furnitureActive=true
  local e=E.state(s)
  for i,guest in ipairs(h.guests) do guest.root.visible=i==e.guest;if i==e.guest then A.play(guest,"Idle") end end
  local villa=Layout.villa
  local inside=math.abs(m.x-x)<villa.halfWidth and math.abs(m.y-villaZ)<villa.halfDepth
  local furnishing=self.homeMenu=="decor" and h.cell<=32
  local cutaway=inside or furnishing
  local amount=1-math.exp(-10*dt)
  h.alpha=fade(h.roofMaterial,h.alpha or 1,cutaway and .09 or 1,amount)
  local pose=self.h.r.pose
  local wallHit,awningHit
  if cutaway and pose then
   local tx,ty,tz=m.x,m.z+.79,m.y
   if furnishing then
    local cell=h.cells[h.cell]
    tx,ty,tz=cell[1],villa.floor+.79,cell[2]
   end
   wallHit=Layout.wallCutaway(villa,pose[1]-x,pose[2],pose[3]-villaZ,tx-x,ty,tz-villaZ)
   awningHit=Layout.verandaOccludes(pose[1]-x,pose[2],pose[3]-porchZ,tx-x,ty,tz-porchZ)
  end
  for i,mat in ipairs(h.wallMaterials) do h.wallAlpha[i]=fade(mat,h.wallAlpha[i],i==wallHit and .18 or 1,amount) end
  h.awningAlpha=fade(h.awningMaterial,h.awningAlpha or 1,awningHit and .15 or 1,amount)
  for _,room in pairs(h.merchantRooms) do
   local roomInside=inRoom(room)
   if roomInside or room.fading then
    local occluder
    if roomInside and pose then
     occluder=Layout.wallCutaway(room.site,pose[1]-room.x,pose[2],pose[3]-room.z,
      m.x-room.x,m.z+.79,m.y-room.z)
    end
    room.roofAlpha=fade(room.roofMaterial,room.roofAlpha or 1,roomInside and .09 or 1,amount)
    if room.upperMaterial then
     room.upperAlpha=fade(room.upperMaterial,room.upperAlpha or 1,roomInside and .09 or 1,amount)
    end
    local fading=roomInside or room.roofAlpha<1 or (room.upperAlpha or 1)<1
    for i,mat in ipairs(room.materials) do
     room.alphas[i]=fade(mat,room.alphas[i],i==occluder and .055 or 1,amount)
     fading=fading or room.alphas[i]<1
    end
    room.fading=fading
   end
  end
  -- Crops also grow during the peaceful day before the epilogue. Raids wait for free play.
  e.clock=e.clock+dt
  if s.optional.atHome then
   if e.raid==2 and e.clock>=e.returnAt then e.raid=nil;e.nextRaid=e.clock+150;g.toastItem={name="乡兵捷报",qty=1};g.itemToast=3;g:save()
   elseif not e.raid and e.clock>=e.nextRaid then e.raid=1;g:save() end
  end
  for i,point in ipairs(h.plots) do
   local kind=gardenKinds[e["plot"..i]]
   local ripe=e["ripe"..i]
   local stage=ripe and (e.clock>=ripe and 3 or 2) or 1
   local plant=h.crops[i]
   if plant.kind~=kind or kind and plant.stage~=stage then
    if plant.node then plant.node:removeFromParent() end
    plant.key=kind and (kind.."-"..stage) or nil
    plant.node=plant.key and gardenMesh(root,plant.key,point[1],point[2]) or nil
    plant.kind,plant.stage=kind,stage
   end
  end
  local selected=not self.homeMenu and h:closestPlot()
  h.cropHint.visible=not not selected
  if selected and selected~=h.hintedPlot then
   local p=h.plots[selected]
   h.cropHint.position=V(p[1],m:elevation(p[1],p[2])+.017,p[2])
   h.hintedPlot=selected
  end
  for i,p in ipairs(h.cells) do
   local id,old=e["cell"..i],h.chairs[i]
   if old and old.id~=id then
    removeContact(old)
    old.node:removeFromParent()
    h.chairs[i],old=nil,nil
   end
   if id then
    local rot=e["rot"..i] or 0
    if not old then
     local node=mesh(root,"furn-"..E.ids[id],p[1],p[2])
     old={node=node,id=id,base=node:getLocalBoundsMin().y}
     h.chairs[i]=old
    end
    if old.rot~=rot or not old.contact then
     removeContact(old)
     local level=groundAt(p)
     old.node.position=V(p[1],level-old.base,p[2])
     old.node.angleY=rot*90;old.rot=rot
     setContact(old,p,level,rot)
    end
   end
  end
  for i,n in ipairs(h.dishes) do n.visible=e.served==i end
  h.grid.visible=self.homeMenu=="decor"
  if self.homeMenu~="decor" and h.decorPose then self.h.r:restore(h.decorPose);h.decorPose=nil end
  if self.homeMenu=="decor" then
   h.decorPose=h.decorPose or self.h.r:snapshot()
   -- Build camera runs after the normal exploration camera tick.
   if h.previewOnCell==nil then h:showFurniturePreview(true) end
  else h.preview.visible=false end
 end
end
function H.offers(c)
 local h=c.estateScene;if not h then return {} end
 local g=c.g;local s=g.story;local out={}
 local function reachable(p,sight)
  local m=g.map
  if (m.x-p[1])^2+(m.y-p[2])^2>=2.15^2 then return false end
  return not sight or not g.native:hit(m.x,m.z+.86,m.y,p[1],m:elevation(p[1],p[2])+.86,p[2])
 end
 local function add(k,name,p,menu,sight)
  if not reachable(p,sight) then return end
  out[#out+1]={key=k,label=name,perform=function()
   if not reachable(p,sight) or (sight and not h.root.visible) then return false end
   c:openEstate(menu);return true
  end}
 end
 add("drill","打开军务 · 编队",h.drill,"formation")
 if not h.root.visible then return out end
 if s.optional.atHome and math.abs(g.map.x-h.x)<8 and math.abs(g.map.y-h.z)<7 then
  out[#out+1]={key="homeSky",label="庭院观景 · 换一时辰",perform=function()
   local e=E.state(s);e.sky=((e.sky or 0)+1)%5;g:save();return true end}
 end
 local nearest=h:closestPlot()
 if nearest then
  local kind=(s.estate or {})["plot"..nearest]
  local label="照料菜畦 "..nearest..(E.crops[kind] and " · "..E.crops[kind] or "")
  out[#out+1]={key="bed"..nearest,label=label,perform=function()
   if g.story~=s or not h:canTend(nearest) then return false end
   c:openEstate("plot",nearest);return true
  end}
 end
 add("stele","翻阅记忆青石碑",h.memorial,"memory")
 add("restaurant","招待小馆客人",h.restaurant,"restaurant",true);add("shop","家私与种子",h.shop,"shop",true)
 if math.abs(g.map.x-h.x)<8 and math.abs(g.map.y-h.z)<7.1 then out[#out+1]={key="decor",label="布置家园 [U]",perform=function()c:openEstate("decor");return true end} end
 return out
end
return H
