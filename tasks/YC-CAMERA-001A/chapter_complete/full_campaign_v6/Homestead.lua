local D=require("Dora")
local E=require("Estate")
local A=require("APackActors")
local V=D.Vec3
local H={}
local function mesh(parent,name,x,z,y,shared)
 local reuse={["PROP-FOOD-DISH-05"]="v6models/cake.glb",["PROP-FOOD-DISH-06"]="v6models/crab.glb",["furn-palace-lamp"]="v6models/palace-lamp.glb",["furn-table"]="models/north-house-01-table.glb",["furn-stool"]="models/north-house-01-stool-west.glb",["furn-crate"]="models/cargo-crate.glb",["furn-lamp"]="stages/lantern.glb"}
 local modern=name:match("^villa") or name:match("^restaurant") or ({["furn-bonsai"]=true,["furn-lotus"]=true,["garden-grid"]=true,courtyard=true,garden=true,["carved-gallery"]=true,["dining-loft"]=true})[name]
 local n=assert(D.Model3D(modern and "v3models/"..name..".glb" or reuse[name] or (shared and "stages/" or "v2models/")..name..".glb"));parent:addChild(n);n.position=V(x,y or 0,z);return n
end
function H.install(c)
 local g,m=c.g,c.g.map;local root=D.Node3D();g.root:addChild(root);root.visible=false
 local h={root=root,plots={},crops={},cells={},chairs={},rot=0,piece=1,cell=1}
 c.estateScene=h
 local sites=require("EstateSites")
 local x,z=table.unpack(sites.villa);h.x,h.z=x,z
 local rx,rz=table.unpack(sites.restaurant);local sx,sz=table.unpack(sites.shop);h.restaurant={rx,rz+2.15};h.shop={sx,sz+2.1}
 mesh(root,"courtyard",x,z);mesh(root,"villa",x,z-2.45);h.roof=mesh(root,"villa-roof",x,z-2.45)
 h.walls={};for j,key in ipairs({"front","left","right"}) do h.walls[j]=mesh(root,"villa-"..key,x,z-2.45) end
 mesh(root,"restaurant",rx,rz);mesh(root,"restaurant-roof",rx,rz);mesh(root,"BLD-FURNITURE-SHOP-01",sx,sz);mesh(root,"BLD-FURNITURE-SHOP-01-roof",sx,sz)
 mesh(root,"carved-gallery",x,z+.15);mesh(root,"garden",x,z);mesh(root,"dining-loft",rx,rz);for _,name in ipairs({"front","left","right"}) do mesh(root,"restaurant-"..name,rx,rz) end;for _,off in ipairs({-1.5,1.5}) do mesh(root,"furn-table",rx+off,rz-.35);mesh(root,"furn-stool",rx+off,rz+.28) end;mesh(root,"shop-awning",rx,rz+1.64);mesh(root,"shop-awning",sx,sz+1.59)
 mesh(root,"stove",rx-1.35,rz+1.85);mesh(root,"furn-shelf",sx-1.4,sz+1.92);mesh(root,"furn-pot",sx-1.1,sz+2)
 h.grid=mesh(root,"garden-grid",x,z,.03);h.grid.visible=false
 h.dishes={};for i=1,#E.recipes do h.dishes[i]=mesh(root,"PROP-FOOD-DISH-0"..i,rx+1.1,rz+2,.46);h.dishes[i].visible=false end
 mesh(root,"furn-table",rx+1.1,rz+2);mesh(root,"furn-chair",sx+1.3,sz+1.85)
 h.guests={};for _,id in ipairs({"boatman","uncle","vendor","smith","resident"}) do local guest=require("QualityVillage").citizen(root,id);guest.root.position=V(rx+.8,0,rz+2.5);h.guests[#h.guests+1]=guest end
 mesh(root,"stele",x+3.7,z+1.8,0,true)
 for i=1,12 do local px=x-6.7+((i-1)%4)*1.42;local pz=z+1.72+math.floor((i-1)/4)*1.38
  h.plots[i]={px,pz};mesh(root,"ENV-FARM-PLOT-01",px,pz);h.crops[i]={}
  for j=1,3 do local n=mesh(root,"ENV-CROP-STAGE-0"..j,px,pz);n.visible=false;h.crops[i][j]=n end
 end
 for i=1,56 do local j=i-1;h.cells[i]={x-3.94+(j%8)*1.12,z+(i<=32 and -4.43+math.floor(j/8)*1.03 or 4.65+math.floor((j-32)/8)*.91)} end
 for j=#h.cells,33,-1 do local p=h.cells[j];if math.abs(p[1]-x)<.85 then table.remove(h.cells,j) end end
 h.preview=mesh(root,"furn-table",x,z);h.preview.visible=false
 local post=require("registry_data").targets.de;local pp=post and post.point or {132,55};h.drill={pp[1]+1.1,pp[2]};mesh(g.root,"MIL-DRILL-POST-01",h.drill[1],h.drill[2])
 local trail=mesh(g.root,"step-trail",x,z);trail.visible=false
 local original=m.clear
 function m:clear(px,pz,...)
  if not original(self,px,pz,...) then return false end
  if not root.visible then return true end
  local a,b=math.abs(px-x),pz-z;local wall=.23
  if math.abs(a-8)<wall and math.abs(b)<7.27 or math.abs(b+7.1)<wall and a<8.17 or math.abs(b-7.1)<wall and a>1.2 and a<8.17 then return false end
  for _,p in ipairs({{x,z-2.45,4.8,2.6},{rx,rz,2.75,2.25},{sx,sz,1.8,1.55}}) do
   local u,v=math.abs(px-p[1]),pz-p[2];if math.abs(u-p[3])<wall and math.abs(v)<p[4]+wall or math.abs(v+p[4])<wall and u<p[3]+wall or math.abs(v-p[4])<wall and u>1.0 and u<p[3]+wall then return false end
  end
  return true
 end
 function c:openEstate(key,i) self.homeMenu=key;h.message=nil;h.pick=i;g.route=nil;h.cooking=nil;h.moveFrom=nil;self.h.ui:flush() end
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
  if E.act(g.story,k,i,v) then g:save();h.message="已办妥";self:emit("UI_CONFIRM");return true end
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
  root.visible=s.day==9 and s.page~="纪事" and not self.tactics.b
  if not root.visible then return end
  local e=E.state(s);for i,guest in ipairs(h.guests) do guest.root.visible=i==e.guest;if i==e.guest then A.play(guest,"Idle") end end;local inside=math.abs(m.x-x)<4.8 and math.abs(m.y-z+2.45)<2.6
  local alpha=(h.alpha or 1)+((inside and .09 or 1)-(h.alpha or 1))*(1-math.exp(-10*dt));if math.abs(alpha-(h.alpha or 2))>.0001 then h.alpha=alpha;local mat=h.roof:getMaterial(0);mat.alphaMode=alpha<.999 and 2 or 0;mat.baseColor=D.Color((math.floor(alpha*255)<<24)|0xffffff) end
  local pose=self.h.r.pose
  if pose then for j,n in ipairs(h.walls) do
   local near=j==1 and pose[3]>m.y or j==2 and pose[1]<m.x or j==3 and pose[1]>m.x
   h.wallAlpha=h.wallAlpha or {1,1,1};local old=h.wallAlpha[j];local goal=(inside or self.homeMenu=="decor" and h.cell<=32) and near and .18 or 1
   local value=old+(goal-old)*(1-math.exp(-10*dt))
   if math.abs(value-old)>.0001 then local mat=n:getMaterial(0);mat.alphaMode=value<.999 and 2 or 0;mat.baseColor=D.Color((math.floor(value*255)<<24)|0xffffff);h.wallAlpha[j]=value end
  end end
  -- Crops also grow during the peaceful day before the epilogue. Raids wait for free play.
  e.clock=e.clock+dt
  if s.optional.atHome then
   if e.raid==2 and e.clock>=e.returnAt then e.raid=nil;e.nextRaid=e.clock+150;g.toastItem={name="乡兵捷报",qty=1};g.itemToast=3;g:save()
   elseif not e.raid and e.clock>=e.nextRaid then e.raid=1;g:save() end
  end
  for i=1,12 do local crop=e["plot"..i];local ripe=e["ripe"..i];local stage=crop and (ripe and (e.clock>=ripe and 3 or 2) or 1)
   for j,n in ipairs(h.crops[i]) do n.visible=stage==j;if crop then n.scale=V(.77+crop*.11,.64+crop*.23,.83+crop*.06) end end
  end
  for i,p in ipairs(h.cells) do local id=e["cell"..i];local old=h.chairs[i]
   if old and id==old.id then old.node.angleY=90*(e["rot"..i] or 0) end
   if old and old.id~=id then old.node:removeFromParent();h.chairs[i]=nil end
   if id and not h.chairs[i] then local n=mesh(root,"furn-"..E.ids[id],p[1],p[2]);n.angleY=90*(e["rot"..i] or 0);h.chairs[i]={node=n,id=id} end
  end
  for i,n in ipairs(h.dishes) do n.visible=e.served==i end
  h.grid.visible=self.homeMenu=="decor"
  if self.homeMenu~="decor" and h.decorPose then self.h.r:restore(h.decorPose);h.decorPose=nil end
  if self.homeMenu=="decor" then local p=h.cells[h.cell]
   h.decorPose=h.decorPose or self.h.r:snapshot()
   -- Build camera runs after the normal exploration camera tick.
   if h.cell<=32 then h.roof:getMaterial(0).alphaMode=2;h.roof:getMaterial(0).baseColor=D.Color(0x16ffffff);h.alpha=.086 end
   if h.previewID~=h.piece then h.preview:removeFromParent();h.preview=mesh(root,"furn-"..E.ids[h.piece],p[1],p[2]);h.previewID=h.piece end
   h.preview.visible=true;h.preview:getMaterial(0).alphaMode=2;h.preview:getMaterial(0).baseColor=D.Color(0x99c8dfbb);h.preview.angleY=h.rot*90;h.preview.position=V(p[1],.1,p[2])
  else h.preview.visible=false end
 end
end
function H.offers(c)
 local h=c.estateScene;if not h then return {} end
 local g=c.g;local s=g.story;local out={}
 local function add(k,name,p,menu,index)
  if (g.map.x-p[1])^2+(g.map.y-p[2])^2<2.15^2 then out[#out+1]={key=k,label=name,perform=function()c:openEstate(menu,index);return true end} end
 end
 add("drill","校场练兵扩编",h.drill,"drill")
 if not h.root.visible then return out end
 if s.optional.atHome and math.abs(g.map.x-h.x)<8 and math.abs(g.map.y-h.z)<7 then
  out[#out+1]={key="homeSky",label="庭院观景 · 换一时辰",perform=function()
   local e=E.state(s);e.sky=((e.sky or 0)+1)%5;g:save();return true end}
 end
 for j,p in ipairs(h.plots) do add("bed"..j,"照料菜畦 "..j,p,"plot",j) end
 add("stele","翻阅记忆青石碑",{h.x+3.7,h.z+1.8},"memory")
 add("restaurant","招待小馆客人",h.restaurant,"restaurant");add("shop","家私与种子",h.shop,"shop")
 if math.abs(g.map.x-h.x)<8 and math.abs(g.map.y-h.z)<7.1 then out[#out+1]={key="decor",label="布置家园 [U]",perform=function()c:openEstate("decor");return true end} end
 return out
end
return H