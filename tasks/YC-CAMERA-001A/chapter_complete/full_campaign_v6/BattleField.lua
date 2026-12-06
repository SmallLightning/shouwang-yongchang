local Style=require("VoxelStyle")
local D=require("Dora")
local March=require("march")
local People=require("CombatPeople")
local Rigid=require("RigidLocomotion")
local Catalog=require("BattleCatalogModels")
local V=D.Vec3
local Field={};Field.__index=Field
local colors={0x40666d,0x395581,0x746235,0x665372}
local enemy=0x9d483a
local entryPaths={
 "PLACEHOLDER_unit.glb","fx/corners.glb","overview/zone-beacon.glb",
 "motion/npc/hostile-bow.glb","v6models/beat.glb",
 "v2models/MIL-ENEMY-BOAT-01.glb","v2models/MIL-SIEGE-LADDER-01.glb",
 "v3models/water/ferry-oar.glb","v3models/water/ferry-row-seat.glb",
 "motion/ferry/raider.glb","motion/ferry/raider-overview.glb","motion/ferry/pilot-overview.glb",
}
for skin=1,5 do entryPaths[#entryPaths+1]="motion/npc/unit"..skin..".glb" end
for skin=1,4 do
 entryPaths[#entryPaths+1]="battle/models/flag"..skin..".glb"
 entryPaths[#entryPaths+1]="flags/"..require("ArtIcons").units[skin]..".glb"
end
for zone=1,3 do entryPaths[#entryPaths+1]="quality_models/rigid-warnings"..zone..".glb" end

Catalog.preload(entryPaths)

function Field.prepareAssets()
 require("OverviewLOD").prepareAssets(entryPaths)
end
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
 local person=name:match("^unit") or name=="hostile-bow"
 local n
 if person then n=Rigid.model(root,name);n.scale=V(.68,.68,.68)
 else n=assert(D.Model3D("battle/models/"..name..".glb"));root:addChild(n) end
 n.position=V(x or 0,0,z or 0);return n
end
local function pathAt(u)
 local src=March[u.zone][u.zone].points[1]
 if u.eta<=0 then return src[1],src[2],0 end
 local t=(1-u.eta/u.duration)*u.path.length
 for i=2,#u.path.points do
  local a,b=u.path.points[i-1],u.path.points[i];local dx,dz=b[1]-a[1],b[2]-a[2];local len=math.sqrt(dx*dx+dz*dz)
  if len>.00001 and t<=len then return a[1]+dx*t/len,a[2]+dz*t/len,math.deg(math.atan(dx,dz)) end
  t=t-len
 end
 local p=u.path.points[#u.path.points];return p[1],p[2],0
end
local function squad(field,i,skin)
 local self=field
  local n=group(self.root);local men={}

  proxy(n,"flag"..skin)
  local badge=assert(D.Model3D("flags/"..require("ArtIcons").units[skin]..".glb"));n:addChild(badge);badge.position=V(0,2.35,0)
  local sel=assert(D.Model3D("fx/corners.glb"));n:addChild(sel);sel.scale=V(.64,.65,.65)
  local text=label(self.overlay)
  local missile=part(self.root,0,0,0,.045,.045,.68,0xbcb292);missile.visible=false
  self.squads[i]={node=n,men=men,sel=sel,text=text,missile=missile,badge=badge}
end
function Field.new(parent)
 local self=setmetatable({root=group(parent),squads={},zones={},pads={},routes={},time=0},Field)
 self.overlay=D.Node();D.Director.ui:addChild(self.overlay)
 for i=1,4 do
  local p=March[i][i].points[1];self.pads[i]=p
  squad(self,i,i)
 end
 -- Short approach glyphs describe game pressure, without introducing new world routes.
 local bearings=require("CombatPeople").bearing
 for i=1,3 do
  local p=self.pads[i];local n=group(self.root);n.position=V(p[1],.12,p[2])
  local edge=assert(D.Model3D("fx/corners.glb"));n:addChild(edge)
  local dir=bearings[i];local marks=group(n);local wave=group(n);local glyphs={}
  for j=1,3 do
   local z=5.5+2*j;local x0,z0=dir[1]*z,dir[2]*z
   for _,sg in ipairs({-1,1}) do glyphs[#glyphs+1]=line(marks,x0,z0,x0+dir[1]*1.1+sg*dir[2]*.72,z0+dir[2]*1.1-sg*dir[1]*.72,.32,.23,enemy) end
  end
  local hostile={}
  local beacon=assert(D.Model3D("overview/zone-beacon.glb"));n:addChild(beacon)
  local marker=D.Node();self.overlay:addChild(marker)
  local face=D.DrawNode();marker:addChild(face)
  local icons={"unit_shield","unit_spear","unit_archer"}
  local icon=require("ArtIcons").add(marker,icons[i],23)
  local txt=label(self.overlay);txt.outlineWidth=.19
  local bar=part(n,0,4.2,0,3.8,.25,.35,enemy)
  if i==1 then
   local ladder=group(self.root)
   self.ladderMarkers={}
   self.ladderWarning=ladder
  end
  self.zones[i]={node=n,edge=edge,beacon=beacon,marks=marks,glyphs=glyphs,wave=wave,dir=dir,hostile=hostile,enemies={},bar=bar,text=txt,flag=marker,flagFace=face,flagIcon=icon}
 end
 return self
end
function Field:route(i,path)
 local prev=self.routes[i];if prev and prev.path==path then return prev end
 if prev then prev.node:removeFromParent();self.routes[i]=nil end
 if not path then return end
 local root=group(self.root);local route={path=path,node=root,arrows={},segments={}};self.routes[i]=route
 for j=2,#path.points do
  local a,b=path.points[j-1],path.points[j];local dx,dz=b[1]-a[1],b[2]-a[2];local len=(dx*dx+dz*dz)^.5
  if len>.005 then
   local y1=self.map and self.map:elevation(a[1],a[2]) or 0;local y2=self.map and self.map:elevation(b[1],b[2]) or 0
   local border=line(root,a[1],a[2],b[1],b[2],.24+(y1+y2)*.5,.72,0x694b39);border.angleX=-math.deg(math.atan((y2-y1)/len))
   local n=line(root,a[1],a[2],b[1],b[2],.31+(y1+y2)*.5,.39,0xe8ba70);n.angleX=-math.deg(math.atan((y2-y1)/len))
   route.segments[#route.segments+1]={a[1],a[2],dx,dz,len,y1,y2}
  end
 end
 for j=1,4 do local n=group(root);route.arrows[j]=n
  for _,side in ipairs({-1,1}) do line(n,side*.64,-.75,0,.38,.09,.27,0xffe3a2) end
 end
 return route
end
local function hide(node,detail,gaits)
 if node.visible and detail then detail.speed=0 end
 node.visible=false;gaits[node]=nil
end

local function pose(n,detail,a,b,baseX,baseZ,gaits,frameDt,static)
 local clock=b.clock
 if a.escaped or not (a.hp>0 or a.deadAt and clock-a.deadAt<.75) then
  hide(n,detail,gaits);return
 end
 n.visible=true
 local state=gaits[n]
 if not state or state.actor~=a or (state.clock or clock)>clock then
  state={actor=a};gaits[n]=state
 end
 local elapsed=state.clock and clock-state.clock or 0
 state.clock=clock
 local special
 if a.drop or a.hp<=0 then special="Fall"
 elseif a.transit=="ladder" then special="Climb"
 elseif a.transit=="boat" then
  local boat=b.siege and b.siege.boats[a.ship]
  special=boat and clock>boat.depart+4.65+(a.seat or 0)*.12 and "Land" or "Ride"
 elseif clock-(a.hitAt or -1)<.12 then special="Hit"
 elseif b.phase~="交战" then
  Rigid.reset(state)
 end
 local renderDt=elapsed>0 and (frameDt and frameDt>0 and frameDt or elapsed) or 0
 local clockRate=renderDt>0 and elapsed/renderDt or 0
 local dx,dz
 if detail then dx,dz=Catalog.pose(state,detail,renderDt,a.x,a.z,clockRate)
 elseif static then
  dx,dz=a.x-(state.lastX or a.x),a.z-(state.lastZ or a.z)
  state.lastX,state.lastZ=a.x,a.z
 else dx,dz=Rigid.update(state,n,renderDt,a.x,a.z,special,a.boss and .96 or .68,clockRate) end
 n.position=V(a.x-baseX,a.bridgeFootY or a.floorY or 0,a.z-baseZ)
 n.angleY=math.deg(not special and dx*dx+dz*dz>.00015^2 and math.atan(dx,dz) or a.yaw)
 local attack=math.max(0,1-(clock-(a.attackAt or -5))/.22)
 local hit=math.max(0,1-(clock-(a.hitAt or -5))/.19)
 local sway=static and dx*dx+dz*dz>.00015^2 and 2.2*math.sin(clock*17+(a.slot or a.id or 0)) or 0
 n.angleX=a.hp>0 and (15*hit-18*attack+(a.tilt or 0)+sway) or math.min(85,(clock-a.deadAt)*240)
end
-- Conservative margin covers the entire proxy, equipment, and the current frame of camera motion.
local function visibleActors(pose)
 -- Field initialization prepares markers before the tactical camera supplies its pose.
 if not pose then return function()return false end end
 local x,y,z=pose[1],pose[2],pose[3]
 local fx,fy,fz=pose[4]-x,pose[5]-y,pose[6]-z
 local length=math.max(.0001,math.sqrt(fx*fx+fy*fy+fz*fz))
 fx,fy,fz=fx/length,fy/length,fz/length
 local horizontal=math.max(.0001,math.sqrt(fx*fx+fz*fz))
 local rx,rz=-fz/horizontal,fx/horizontal
 local ux,uz=-fy*fx/horizontal,-fy*fz/horizontal
 local half=math.tan(math.rad(D.View.fieldOfView)*.5)
 local size=D.View.size;local wide=half*size.width/size.height
 return function(a)
  local dx,dy,dz=a.x-x,(a.bridgeFootY or a.floorY or 0)+.7-y,a.z-z
  local depth=dx*fx+dy*fy+dz*fz
  return depth> -2 and math.abs(dx*rx+dz*rz)<depth*wide+3 and math.abs(dx*ux+dy*horizontal+dz*uz)<depth*half+3
 end
end
local function detailAt(field,a,key,previous)
 if not field.drawPose or not key then return false end
 if key~="commander" and (field.detailUsed or 0)>=28 then return false end
 local max=key=="commander" and 30 or 22
 if key==previous then max=max+2 end
 local eye=field.drawPose
 local dx,dy,dz=a.x-eye[1],(a.bridgeFootY or a.floorY or 0)-eye[2],a.z-eye[3]
 if dx*dx+dy*dy+dz*dz<=max*max then
  if key~="commander" then field.detailUsed=(field.detailUsed or 0)+1 end
  return key
 end
 return false
end

local function placeSquad(field,u,i)
 if not field.squads[i] then squad(field,i,u.skin or u.kind) end
 local s=field.squads[i]
 local x,z=pathAt(u)
 local bearing=require("CombatPeople").bearing[u.zone] or {0,1}
 local lane=u.lane or 0
 s.x,s.z=x+lane*bearing[2],z-lane*bearing[1]
 return s
end

local function bindEffects(field,b)
 if field.effects then return end
 field.effects=require("BattleFX").new(field.root)
 b.visualHit=function(kind,a)field.effects:emit(kind,a)end
end

function Field:prepareInput(b)
 bindEffects(self,b)
 if b.phase~="交战" then require("CombatPeople").ground(b) end
 for i,u in ipairs(b.units) do placeSquad(self,u,i) end
end

function Field:update(b,selectedZone,dt,wallDt)
 self.gaits=self.gaits or {}
 self.detailUsed=0
 Catalog.dress(self,b.fortStage,March,People.bearing)
 if b.phase~="交战" then require("CombatPeople").ground(b) end
 if self.glyphStage~=b.fortStage and b.surfaceMap then
  self.glyphStage=b.fortStage
  for zi,zone in ipairs(self.zones) do
   local flat=true
   for _,glyph in ipairs(zone.glyphs) do
    glyph.y=b.surfaceMap:elevation(zone.node.x+glyph.x,zone.node.z+glyph.z)+.05-zone.node.y
    flat=flat and math.abs(glyph.y+.07)<.0001
   end
   if flat and not zone.flatGlyphs then
    zone.flatGlyphs=assert(D.Model3D("quality_models/rigid-warnings"..zi..".glb"))
    zone.marks:addChild(zone.flatGlyphs)
   end
   if zone.flatGlyphs then zone.flatGlyphs.visible=flat end
   for _,glyph in ipairs(zone.glyphs) do glyph.visible=not flat end
  end
 end
 local inView=visibleActors(self.drawPose)
 self.time=self.time+dt
 if self.ladderWarning then
  self.ladderWarning.visible=(b.fortHeight or 0)>0 and (b.phase=="部署" or b.phase=="间歇")
  if self.ladderWarning.visible and self.warningStage~=b.fortStage then
   self.warningStage=b.fortStage
   for _,n in ipairs(self.ladderMarkers) do n:removeFromParent() end;self.ladderMarkers={}
   for _,v in ipairs(require("FortSurface").ladderCells(b.fortStage)) do
    local n=group(self.ladderWarning);self.ladderMarkers[#self.ladderMarkers+1]=n
    n.position=V(v[1],require("FortSurface").height(v,b.fortStage)+.025,v[2]);n.angleY=v[3]
    for _,side in ipairs({-1,1}) do line(n,.53,0,-.45,side*.4,0,.075,enemy) end
   end
  end
  self.ladderWarning.opacity=.78+.2*math.sin(self.time*3)
 end
 bindEffects(self,b)
 require("FieldSignals").update(self,b,part,line,group);self.effects:update(dt);require("SiegePlay").draw(self,b)
 for i,u in ipairs(b.units) do
  local s=placeSquad(self,u,i)
  local x,z=s.x,s.z
  s.node.visible=true;s.inRoster=true;s.node.position=V(x,0,z);s.sel.visible=not b.heroSelected and i==b.selected
  local caption=(u.name or (u.militia and "乡勇" or u.detachment and "分队" or i==4 and "预备" or b.types[u.kind])).." · "..u.count..(u.intercepting and u.eta>0 and "　接敌" or u.eta>0 and ("　ETA %.1fs"):format(u.eta) or "")
  if s.caption~=caption then s.text.text=caption;s.caption=caption end
  local preview=b.phase~="结束" and b.selected==i and b.previewZone and March[u.zone][b.previewZone]
  local route=self:route(i,not b.heroSelected and b.selected==i and (u.eta>0 and u.path or preview and preview.length>.01 and preview) or nil)
  if route then
   for j,n in ipairs(route.arrows) do local at=((self.time*.12+j*.25)%1)*route.path.length
    for _,seg in ipairs(route.segments) do
     if at<=seg[5] then local f=at/seg[5];n.position=V(seg[1]+seg[3]*f,.40+seg[6]+(seg[7]-seg[6])*f,seg[2]+seg[4]*f);n.angleY=math.deg(math.atan(seg[3],seg[4]));break end
     at=at-seg[5]
    end
   end
  end
  s.models=s.models or {};s.catalog=s.catalog or {};s.details=s.details or {};s.statics=s.statics or {}
  if s.renderedRoster~=u.roster then
   for j,n in pairs(s.men) do if j>u.roster then hide(n,s.details[j],self.gaits) end end
   s.renderedRoster=u.roster
  end
  if self.remote then
   if s.hiddenRoster~=u.roster then
    for j=1,u.roster do
     local n=s.men[j]
     if n then hide(n,s.details[j],self.gaits) end
    end
    s.hiddenRoster=u.roster
   end
  else
   s.hiddenRoster=nil
   for j=1,u.roster do
    local n=s.men[j];local actor=b.allies[u.first+j-1]
    if actor.farProxy or not inView(actor) then
     if n then hide(n,s.details[j],self.gaits) end
    else
     local skin=actor.skin or u.skin or u.kind
     local desired=detailAt(self,actor,Catalog.allies[skin],s.catalog[j])
     if not n or s.models[j]~=skin or s.catalog[j]~=desired then
      if n then self.gaits[n]=nil;n:removeFromParent() end
      local detail
      n=nil
      if desired then n,detail=Catalog.actor(s.node,desired) end
      local static=not n and Catalog.staticActor(s.node,Catalog.allies[skin])
      n=n or static or proxy(s.node,"unit"..skin)
      s.men[j],s.models[j],s.catalog[j],s.details[j],s.statics[j]=n,skin,desired,detail,not not static
     end
     pose(n,s.details[j],actor,b,x,z,self.gaits,wallDt or dt,s.statics[j])
    end
   end
  end
 end
 for i=#b.units+1,#self.squads do self.squads[i].inRoster=false;self.squads[i].inFront=false;self.squads[i].node.visible=false;self.squads[i].text.visible=false end
 for _,zone in ipairs(self.zones) do
  for index=#zone.enemies,1,-1 do zone.enemies[index]=nil end
 end
 for _,e in ipairs(b.enemies) do
  local zone=self.zones[e.zone]
  if zone then zone.enemies[#zone.enemies+1]=e end
 end
 local pulseWave=math.sin(self.time*3)
 for z,s in ipairs(self.zones) do
  local gate=b.gates and b.gates[z]
  if gate then
   if not s.gateBar then
    local frame=group(self.root);frame.position=V(gate.x,3.72,gate.z);frame.angleY=math.deg(math.atan(gate.nx,gate.nz))
    part(frame,0,0,0,2.6,.16,.14,0x382b22)
    local fill=part(frame,0,.02,.025,2.5,.18,.14,0xe7a862)
    s.gateBar={root=frame,fill=fill}
   end
   local bar=s.gateBar;local fraction=gate.hp/gate.maxhp
   bar.root.visible=gate.hp>0
   if bar.root.visible then bar.fill.scale=V(2.5*fraction,.18,.14);bar.fill.x=-1.25*(1-fraction) end
  end
  local p=self.pads[z];local pressure=b.pressure[z];s.wave.visible=b.phase=="交战" or b.phase=="结束"
  s.marks.visible=b.phase~="结束" and (b.phase~="交战" or pressure>0);local pulse=1+.10*pulseWave;s.marks.opacity=.84+.16*pulseWave;s.edge.scale=V(pulse,1,pulse);s.edge.visible=b.heroSelected or b.unitChosen or z==selectedZone
  s.beacon.visible=(b.heroSelected or b.unitChosen) and (b.phase=="部署" or b.phase=="间歇")
  if s.beacon.visible then local size=(self.remote and 1.65 or 1)*pulse;s.beacon.scale=V(size,pulse,size);s.beacon.y=.09 end
  s.bar.visible=pressure>0;s.bar.scale=V(math.max(.05,pressure*.55),.26,.3)
  local caption=(z==selectedZone and "◇" or "")..b.zones[z]..(pressure>0 and (" %.1f"):format(pressure) or "")
  if b.phase~="交战" then
   local garrison={}
   for _,u in ipairs(b.units) do if u.zone==z and u.eta==0 and u.count>0 then garrison[#garrison+1]=(u.name or "乡勇").." · "..u.count end end
   if #garrison>0 then caption=caption.."\n"..table.concat(garrison,"\n") end
  end
  local flags=b.phase=="交战"
  if flags then caption=b.zones[z] end
  if s.caption~=caption or s.flagLive~=flags then
   s.text.text=caption;s.caption=caption;s.flagLive=flags
   if flags then
    local w=s.text.width+43
    s.flagWidth=w
    s.flagFace:clear()
    Style.plate(s.flagFace,-w*.5,-15,w,30,0xf3402f24,0xffae8655)
    s.flagIcon.position=D.Vec2(-w*.5+14,0)
   end
  end
  for index,e in ipairs(s.enemies) do
   if e.farProxy or (self.remote and not e.boss and not e.transit) or (not e.boss and not e.transit and not inView(e)) then
    if s.hostile[index] then hide(s.hostile[index],s.details and s.details[index],self.gaits) end
    if s.health and s.health[index] then s.health[index].visible=false end
   else
   s.kinds=s.kinds or {};s.catalog=s.catalog or {};s.details=s.details or {};s.statics=s.statics or {}
   local key=e.boss and "commander" or e.kind==1 and "raiderBow" or "raider"
   local desired=not e.transit and detailAt(self,e,key,s.catalog[index]) or false
   if s.kinds[index]~=key or s.catalog[index]~=desired then
    if s.hostile[index] then self.gaits[s.hostile[index]]=nil;s.hostile[index]:removeFromParent() end
    local node,detail
    if desired then node,detail=Catalog.actor(s.wave,desired) end
    local static=not node and Catalog.staticActor(s.wave,key)
    s.hostile[index]=node or static or proxy(s.wave,e.kind==1 and "hostile-bow" or "unit5")
    s.kinds[index],s.catalog[index],s.details[index],s.statics[index]=key,desired,detail,not not static
    if s.flashes then s.flashes[index],s.flash[index]=nil,nil end
   end
   local body,detail=s.hostile[index],s.details[index]
   if not detail and not s.statics[index] then local scale=e.boss and .96 or .68;body.scale=V(scale,scale,scale) end
   pose(body,detail,e,b,p[1],p[2],self.gaits,wallDt or dt,s.statics[index]);if e.transit=="boat" and b.siege and not b.siege.boats[e.ship].active then body.visible=false end
   s.health=s.health or {}
   local health=s.health[index]
   if not health and e.hp>0 and e.hp<e.maxhp then
    health=part(s.wave,0,1.32,0,.55,.052,.11,0xb85a42);s.health[index]=health
   end
   if health then
    health.visible=body.visible and e.hp>0 and e.hp<e.maxhp and b.phase=="交战"
    if health.visible then health.position=V(body.x,body.y+1.3,body.z);health.scale=V(.66*e.hp/e.maxhp,.055,.105) end
   end
   local tell=e.boss and e.tellUntil and b.clock<e.tellUntil
   local flash=tell and "tell" or e.flashUntil and b.clock<e.flashUntil and "hit" or false
   s.flash=s.flash or {}
   s.flashes=s.flashes or {};if flash~=s.flashes[index] then
    s.flashes[index]=flash
    local material=(detail or body):getMaterial(0)
    if flash then s.flash[index]=s.flash[index] or material.emissive;material.emissive=D.Color3(tell and (e.tellSerial%2==0 and 0xd68333 or 0xbe3324) or 0xfff1d9)
    elseif s.flash[index] then material.emissive=s.flash[index];s.flash[index]=nil end
   end
  end end
  for j,n in pairs(s.hostile) do if j>#s.enemies then
   hide(n,s.details and s.details[j],self.gaits)
   if s.health and s.health[j] then s.health[j].visible=false end
  end end
 end
 self.shotPool=self.shotPool or {};self.shotMeshes=self.shotMeshes or {}
 for j,a in ipairs(b.arrows) do
  local m=self.shotPool[j]
  if not m then
   local mesh
   m,mesh=Catalog.arrow(self.root)
   if not m then m=assert(D.Model3D("fx/arrow.glb"));self.root:addChild(m);mesh=m end
   self.shotPool[j],self.shotMeshes[j]=m,mesh
  end
  local t=math.min(1,a.t/a.duration)
  self.shotFire=self.shotFire or {};local fire=a.fire==true
  if self.shotFire[j]~=fire then
   self.shotMeshes[j]:getMaterial(0).emissive=D.Color3(fire and 0xff782a or 0x000000)
   m.scale=V(1,1,fire and 1.9 or 1.4)
   self.shotFire[j]=fire
  end
  local takeoff=a.source.bridgeFootY or a.source.floorY or 0
  local landing=a.target.bridgeFootY or a.target.floorY or 0
  m.position=V(a.x+(a.tx-a.x)*t,1.04+3.3*t*(1-t)+takeoff*(1-t)+landing*t,a.z+(a.tz-a.z)*t)
  m.angleY=math.deg(math.atan(a.tx-a.x,a.tz-a.z))
  m.angleX=-math.deg(math.atan(3.3*(1-2*t)+landing-takeoff,math.max(.05,((a.tx-a.x)^2+(a.tz-a.z)^2)^.5)))
  m.visible=not a.oil
 end
 for j=#b.arrows+1,#self.shotPool do self.shotPool[j].visible=false end
 self.lastBattle=b
end
function Field:labels(pose)
 local x,y,z=pose[1],pose[2],pose[3]
 local fx,fy,fz=pose[4]-x,pose[5]-y,pose[6]-z
 local length=math.sqrt(fx*fx+fy*fy+fz*fz);fx,fy,fz=fx/length,fy/length,fz/length
 local horiz=math.sqrt(fx*fx+fz*fz);local rx,rz=-fz/horiz,fx/horiz
 local ux,uy,uz=-fy*fx/horiz,horiz,-fy*fz/horiz
 local face=math.deg(math.atan(-rz,rx))
 for _,zone in ipairs(self.zones) do for _,bar in pairs(zone.health or {}) do if bar.visible then bar.angleY=face end end end
 local size=D.View.size;local scale=size.height*.5/math.tan(math.rad(D.View.fieldOfView)*.5)
 local function place(item,px,pz,height,offset,zone)
  local ax,ay,az=px-x,height-y,pz-z;local depth=ax*fx+ay*fy+az*fz
  item.inFront=depth>.1;item.text.visible=item.inFront
  if depth>.1 then
   local sx=(ax*rx+az*rz)*scale/depth;local sy=(ax*ux+ay*uy+az*uz)*scale/depth+offset
   if not zone then item.text.position=D.Vec2(sx,sy) end
   item.screenX,item.screenY=size.width*.5+sx,size.height*.5-sy
  end
 end
 for _,s in ipairs(self.squads) do if s.inRoster~=false then place(s,s.x,s.z,1.4,-14);s.selected=s.sel.visible
  s.badge.angleY=math.deg(math.atan(x-s.x,z-s.z));local dist=((x-s.x)^2+y^2+(z-s.z)^2)^.5
  local k=math.max(.64,math.min(4.6,dist*.042));s.badge.scale=V(k,k,k) end end
 for i,s in ipairs(self.zones) do
  local p=self.pads[i];local uiScale=size.height/1080;local factor=1.36*uiScale
  place(s,p[1],p[2],4.15,34*uiScale,true)
  local showFlag=s.inFront and s.flagLive==true and s.screenX~=nil
  if s.inFront then
   local edgeX,edgeY=size.width*.5,size.height*.5
   local sx,sy=s.screenX-edgeX,edgeY-s.screenY
   if showFlag then
    local halfW,halfH=s.flagWidth*.5*factor,15*factor
    showFlag=math.abs(sx)<=edgeX+halfW and math.abs(sy)<=edgeY+halfH
    if showFlag then
     local limitX,limitY=edgeX-halfW-10*factor,edgeY-halfH-8*factor
     sx,sy=math.max(-limitX,math.min(limitX,sx)),math.max(-limitY,math.min(limitY,sy))
     s.screenX,s.screenY=edgeX+sx,edgeY-sy
     if sx~=s.flagX or sy~=s.flagY then s.flag.position=D.Vec2(sx,sy);s.flagX,s.flagY=sx,sy end
    else s.text.visible=false end
   end
   if factor~=s.flagScale then
    s.flag.scaleX,s.flag.scaleY=factor,factor
    s.text.scaleX,s.text.scaleY=factor,factor
    s.flagScale=factor
   end
   local textX=sx+(showFlag and 11*factor or 0)
   if textX~=s.labelX or sy~=s.labelY then
    s.text.position=D.Vec2(textX,sy);s.labelX,s.labelY=textX,sy
   end
  end
  if s.flag.visible~=showFlag then s.flag.visible=showFlag end
  local ax,ay,az=p[1]-x,.28-y,p[2]-z
  local depth=ax*fx+ay*fy+az*fz
  if depth>.1 then
   s.groundX=size.width*.5+(ax*rx+az*rz)*scale/depth
   s.groundY=size.height*.5-(ax*ux+ay*uy+az*uz)*scale/depth
   s.radius=math.max(12,math.min(85,2.1*scale/depth))
  else s.groundX=nil end
 end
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
 -- Zone rosters must remain visible even when a squad anchor projects nearby.
 local b=self.lastBattle
 self.popupLabels=self.popupLabels or {}
 local activePop=0
 if b and b.popups then
  for i=#b.popups,1,-1 do
   local pop=b.popups[i];local age=b.clock-(pop.born or b.clock)
   if age>=.75 or age<0 then table.remove(b.popups,i)
   elseif activePop<16 then
    activePop=activePop+1
    local lbl=self.popupLabels[activePop]
    if not lbl then
     lbl=D.Label("sarasa-mono-sc-regular",36)
     D.Director.ui:addChild(lbl,16);self.popupLabels[activePop]=lbl
    end
    local ax,ay,az=pop.x-x,pop.y+age*1.35-y,pop.z-z;local depth=ax*fx+ay*fy+az*fz
    if depth>.1 then
     local sx=(ax*rx+az*rz)*scale/depth;local sy=(ax*ux+ay*uy+az*uz)*scale/depth
     local popScale=(pop.crit and .76 or .60)*(size.height/1080)*(age<.10 and (1.18-age*1.8) or 1)
     lbl.visible=true;lbl.text=pop.text;lbl.position=D.Vec2(sx,sy)
     lbl.scaleX=popScale;lbl.scaleY=popScale
     lbl.color3=D.Color3(pop.crit and 0xffffff or 0xe8eae6)
     lbl.opacity=math.max(0,math.min(.92,(1-(age-.38)/.34)*.92))
    else lbl.visible=false end
   end
  end
 end
 for i=activePop+1,#self.popupLabels do self.popupLabels[i].visible=false end
end
function Field:pick(mx,my,requested)
 local v,win=D.View.size,D.App.visualSize;local x,y=mx*v.width/win.width,my*v.height/win.height
 local best,kind,id=math.huge
 for _,list in ipairs({{self.squads,"squad"},{self.zones,"zone"}}) do
  for i,s in ipairs(list[1]) do if (not requested or requested==list[2]) and s.inFront and s.screenX then
   local dx,dy=x-s.screenX,y-s.screenY;local d=(dx/40)^2+(dy/18)^2
   if list[2]=="zone" and s.groundX then
    local ground=((x-s.groundX)^2+(y-s.groundY)^2)/(s.radius^2)
    d=math.min(d,ground)
   end
   if d<1 and d<best then best,kind,id=d,list[2],i end
  end end
 end
 return kind,id
end
function Field:close()
 if self.popupLabels then for _,l in ipairs(self.popupLabels) do l:removeFromParent() end;self.popupLabels=nil end
 self.root:removeFromParent();self.overlay:removeFromParent()
end
return Field
