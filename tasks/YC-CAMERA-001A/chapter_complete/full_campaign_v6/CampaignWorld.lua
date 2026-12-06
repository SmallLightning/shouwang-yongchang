local UIStyle=require("VoxelStyle")
local D=require("Dora")
local Startup=require("CampaignStartup")
local Book=require("CampaignBook")
local A=require("APackActors")
local Rigid=require("RigidLocomotion")
local BattleModels=require("BattleCatalogModels")
local FolkProcession=require("FolkProcession")
local Dialogue=require("DialogueActors")
local DialogueUI=require("voxel_ui_layer")
local Story=require("story")
local audio=require("ChapterAudioRouter")
local arch=require("StoneArch")
local Cart=require("WorksiteCart")
local V=D.Vec3
local W={}
local function group(parent)
 local n=D.Node3D();parent:addChild(n);return n
end
local function mesh(parent,name,x,y,z)
 local n=assert(D.Model3D("stages/"..name..".glb"),name);parent:addChild(n);n.position=V(x or 0,y or 0,z or 0)
 Startup.checkpoint()
 return n
end
local function person(parent,id,x,z)
 local a=require("QualityVillage").citizen(parent,id);a.root.position=V(x,0,z);return a
end
local captions={
 sacrifice={{0,"嘉靖三十七年（1558）\n王沛留守渡口，掩护乡亲撤离。"},
  {3.8,"王德回身接应。两人先后力战殉国。"},
  {7.1,"残时玉救下了眼前的人，却带不回他们。","hero"},
  {11.3,"铭记二人，把活着的人护住。","王叔杲"},
  {13.65,"集族人之力，石筑永昌，长护乡邻。","王叔果"}},
 survey={{0,"王叔果沿地基展线；王叔杲逐一核对道路与水口。"},{4,"石料从水边进场，人还要沿旧路回家。"}},
 closure={{0,"架上最后一块条石落定。"},{4,"水门合拢，熟悉的河道仍流过堡内。"}},
 patrol={{0,"嘉靖三十八年　·　百年守望"},{4,"从城门望向内河，街市和祠堂依旧在原处。"}},
 folk={{0,"宁村来客的回忆　·　巡游仪仗"},{7,"拼字龙灯　·　灯节随人步起伏，龙身盘成一折长笔。"},{15,"拦街福与百家宴　·　各家的碗筷摆上了同一张长桌。"}},
 modern={{0,"现代　·　河埠边的石阶仍在。"},{3,"石桥之上，河水穿过旧时的街巷。"},{6,"祠堂里保存着姓名，石墙上还留着修补的痕迹。"},{9,"让一座城成为家园的，是生活在其中的人。"}}
}
local durations={sacrifice=16,survey=7,closure=8,patrol=8,folk=23,modern=13}
local folkLoading={0,"正在准备民俗回忆"}
function W.install(c)
 local g=c.g;local root=group(g.root);local stageRoots={}
 for _,id in ipairs({"alert","works","raised","fort","modern"}) do stageRoots[id]=group(root);stageRoots[id].visible=false end
 for _,id in ipairs({"works","raised"}) do mesh(stageRoots[id],id) end
 local fortDetail=mesh(stageRoots.fort,"fort")
 local okOv,fortOverview=pcall(D.Model3D,"scene_new/fort-overview.glb")
 if okOv and fortOverview then
  stageRoots.fort:addChild(fortOverview)
  fortOverview.visible=false
 else
  fortOverview=nil
 end
 Startup.checkpoint()
 local fortParts={}
 for _,spec in ipairs(require("LandGateFrames")) do
  local frame=assert(D.Model3D("scene_new/land_gates/"..spec.id..".glb"),spec.id)
  stageRoots.fort:addChild(frame)
  frame.position=V(spec.x,0,spec.z);frame.angleY=spec.yaw
  fortParts[#fortParts+1]=frame
  Startup.checkpoint()
 end
 for _,spec in ipairs(require("WaterGateJunctions")) do
  local cap=assert(D.Model3D("scene_new/props_r04/water-gate-coping.glb"))
  stageRoots.fort:addChild(cap)
  cap.position=V(spec.x,3.08,spec.z);cap.angleY=spec.yaw;cap.scale=V(1,1,(spec.opening+2.25)/17.13215)
  Startup.checkpoint()
  local arch=assert(D.Model3D("scene_new/props_r04/water-gate-arch.glb"))
  stageRoots.fort:addChild(arch)
  arch.position=V(spec.x,0,spec.z);arch.angleY=spec.yaw;arch.scale=V(1,1,(spec.opening+.30)/15.18215)
  Startup.checkpoint()
  local junction=assert(D.Model3D("scene_new/props_r04/"..spec.id..".glb"),spec.id)
  stageRoots.fort:addChild(junction)
  junction.position=V(spec.x,0,spec.z);junction.angleY=spec.yaw
  fortParts[#fortParts+1]=cap
  fortParts[#fortParts+1]=arch
  fortParts[#fortParts+1]=junction
  Startup.checkpoint()
 end
 local usingOverview=false
 local patrols={}
 for j=1,3 do patrols[j]=person(stageRoots.alert,"instructor",88,52) end
 local workers={}
 local worksiteLanes={works={},raised={}}
 for _,id in ipairs({"works","raised"}) do for j=1,5 do
  local lanes={{27.5,84},{29,85.3},{29,90.9},{31,92.2},{38,89.15}}
  local x,z=table.unpack(lanes[j])
  local a=Cart.worker(stageRoots[id],j%2==0 and "smith" or "resident",x,z)
  local nextToBarricade=id=="raised" and j==3
  local body=mesh(stageRoots[id],"stonecart",x,0,z+.7)
  body.angleY=90
  local worker={a=a,x=x,z=z,stage=id,profile=Cart.profile(nextToBarricade),cart=Cart.fit(body)}
  workers[#workers+1]=worker
  worksiteLanes[id][#worksiteLanes[id]+1]=worker
 end end
 local kin=A.new(root,"shuguo")
 local guest=A.new(root,"visitor")
 local guard=person(root,"instructor",0,0);guard.root.visible=false;c.worksiteGuard=guard
 c.worldPeople={kin,guest};c.templeKin=kin;c.dialogueGuest=guest
 for _,a in ipairs(patrols) do c.worldPeople[#c.worldPeople+1]=a end
 for _,w in ipairs(workers) do c.worldPeople[#c.worldPeople+1]=w.a end
 local memory=group(root);memory.visible=false
 -- The hidden set can wait for each GLB without stalling exploration or its dialogue.
 local folk,folkBuild,folkAsset
 local function prepareFolk(incremental)
  if folk then return true end
  if not folkBuild then
   if not incremental then folk=FolkProcession.new(memory,g.map);return true end
   FolkProcession.prepareAssets()
   folkBuild=coroutine.create(function()
    return FolkProcession.new(memory,g.map,coroutine.yield)
   end)
  end
  repeat
   if incremental and folkAsset and FolkProcession.modelPending(folkAsset) then return false end
   local ok,result=coroutine.resume(folkBuild)
   assert(ok,result)
   if coroutine.status(folkBuild)=="dead" then
    folk,folkBuild,folkAsset=result,nil,nil
    return true
   end
   folkAsset=result
  until incremental
  return false
 end
 local mourn=group(root);mourn.visible=false
 local lost={A.new(mourn,"pei"),A.new(mourn,"de")}
 c.wangMemorial=mourn
 local halo=mesh(mourn,"resonance",84,1,61)
 local refugees={};for j=1,6 do refugees[j]=person(mourn,j%2==0 and "resident" or "farmer",84,61) end
 local captionsRoot=D.Node();D.Director.ui:addChild(captionsRoot);captionsRoot.order=160;captionsRoot.visible=false
 local label=D.Label("sarasa-mono-sc-regular",29);captionsRoot:addChild(label);label.color=D.Color(0xfff1eee4)
 local plate=D.DrawNode();captionsRoot:addChild(plate);plate.order=-1
 local dialogueRoot=D.Node();D.Director.ui:addChild(dialogueRoot);dialogueRoot.order=160;dialogueRoot.visible=false
 local lastCaption,lastSubtitle
 local function drawCaption(line,story)
  if line[3] then
   captionsRoot.visible=false;dialogueRoot.visible=true
   local size=D.View.size;local scale=math.min(size.width/1920,size.height/1080)
   dialogueRoot.scaleX,dialogueRoot.scaleY=scale,scale
   dialogueRoot.position=D.Vec2(-960*scale,-540*scale)
   if lastCaption~=line then
    lastCaption=line;dialogueRoot:removeAllChildren()
    local ink=D.DrawNode();dialogueRoot:addChild(ink)
    DialogueUI.drawDialogue(dialogueRoot,ink,Dialogue.named(story,line[3]),line[2],Book.years[story.day])
   end
  else
   dialogueRoot.visible=false;captionsRoot.visible=true
   if lastSubtitle~=line then
    lastSubtitle=line
    local lines=UIStyle.lines(line[2],29,980)
    label.text=table.concat(lines,"\n")
    label.anchor=D.Vec2(.5,.5);label.alignment="Center"
    local width,height=math.max(300,label.width+48),math.max(56,label.height+28)
    plate:clear();UIStyle.plate(plate,-width/2,-height/2,width,height,0xe83b2d22,0xffa58355)
   end
   local scale=math.min(D.View.size.width/1440,D.View.size.height/810)
   captionsRoot.scaleX,captionsRoot.scaleY=scale,scale
   captionsRoot.y=-D.View.size.height*.5+(label.height*.5+31)*scale
  end
 end
 local oldClear=g.map.clear
 local wall=require("FortWallPhysics")
 local function deck(x,z,stage,padding) return wall.deck(stage,x,z,padding) end
 local readingSave=false
 function g.map:stageForWalls()
  if readingSave then return Book.stage(g.story) end
  return c.worldStage or Book.stage(g.story)
 end
 function g.map:fortDeck(x,z,padding) return deck(x,z,self:stageForWalls(),padding) end
 local baseHeight=g.map.elevation
 function g.map:elevation(x,z) return self:fortDeck(x,z) or baseHeight(self,x,z) end
 local function clearAt(self,x,z,foot,ignoreScene,fromX,fromZ,worker)
  local scene=self.sceneCollision
  local actor=self.data.actor
  if not ignoreScene then
   local floor=foot or self:elevation(x,z)
   if c.road and c.road:blocks(x,z,floor,actor.radius,actor.height,fromX,fromZ)
    or scene and scene:blocker(x,z,floor,actor.radius,actor.height,nil,fromX,fromZ) then return false end
   local active=not readingSave and worksiteLanes[c.worldStage]
   if active and not worker then
    for _,w in ipairs(active) do
     if w.cart.collider and w.cart:blocks(x,z,floor,actor.radius,actor.height,fromX,fromZ) then return false end
    end
   end
  end
  local id=self:stageForWalls()
  local h=deck(x,z,id)
  local obstacle=wall.solid(id,x,z)
  if h or obstacle then
   local actor=c.tactics.b and c.tactics.b.hero
   local ax,az=self.x,self.y
   if actor then ax,az=actor.x,actor.z end
   local from=(deck(ax,az,id) or baseHeight(self,ax,az))+(c.air or 0)
   local footprint=wall.solid(id,ax,az)
   -- The crown is a walkable surface. Its brick lip must permit outward travel.
   if obstacle and obstacle>math.max(h or 0,from,c.launchFloor or 0)+.38 and footprint~=obstacle then return false end
   if h then return h-from<=.38 end
  end
  return oldClear(self,x,z)
 end
 function g.map:clear(x,z,foot,ignoreScene,fromX,fromZ)
  return clearAt(self,x,z,foot,ignoreScene,fromX,fromZ)
 end
 for _,w in ipairs(workers) do
  -- Follow the existing lane and grip pose. The worker shares the cart's
  -- transform and pauses before the next step would sweep through the player.
  w.lane={clear=function(_,x,z)
   return clearAt(g.map,x,z,nil,false,nil,nil,w)
    and w.cart:clearsPlayer(x+w.profile.lead,g.map,c.air or 0)
  end}
 end
 local groundMove=g.map.move
 function g.map:move(dx,dz,dt)
  if c.wallAscent then return end
  if not c.airAge and not self:fortDeck(self.x,self.y) then return groundMove(self,dx,dz,dt) end
  local len=(dx*dx+dz*dz)^.5;if len==0 then return end
  local distance=self.data.actor.speed*math.min(.15,dt);local steps=math.max(1,math.ceil(distance/.035))
  local function advance(x,z)
   local y=self:elevation(x,z)
   local footY=self.z+(c.air or 0)
   if not self:clear(x,z,c.airAge and footY or y,false,self.x,self.y) then return end
   if y-footY>self.data.actor.stepHeight+.000001 then return end
   self.x,self.y,self.z=x,z,y
  end
  for _=1,steps do advance(self.x+dx*distance/(steps*len),self.y);advance(self.x,self.y+dz*distance/(steps*len)) end
 end
 local march=require("march");local oldMarch={table.unpack(march)};local fortMarch=require("FortMarch")
 local function routes(id)
  local fortified=id=="works" or id=="raised" or id=="fort" or id=="modern"
  require("CombatPeople").bearing=fortified and {{.32,-.948},{-.83,.55},{.77,-.64}} or {{.88,-.47},{-.64,.77},{-.30,-.954}}
  for j=1,4 do march[j]=fortified and fortMarch[j] or oldMarch[j] end
 end
 local function stage(id)
  local map=g.map
  local previousFloor=map:elevation(map.x,map.y)
  local previous=worksiteLanes[c.worldStage]
  if previous then
   for _,w in ipairs(previous) do w.cart:disableCollision(g.native,map.sceneCollision) end
  end
  for k,n in pairs(stageRoots) do n.visible=k==id or k=="fort" and id=="modern" end
  routes(id)
  if g.daylight then g.daylight.angles=V(id=="alert" and -32 or -55,id=="alert" and 24 or -32,0);g.daylight.intensity=id=="alert" and 1.22 or 1.6 end
  c.worldStage=id
  if c.v6Scene then c.v6Scene.syncStage() end
  local floor=map:elevation(map.x,map.y)
  if floor~=previousFloor then map.z=floor end
  -- The stage changes under the fully covered view. Start the next shot
  -- using this stage's clearance instead of recovering from the old geometry.
  c.h.r.safeDist,c.h.r.foliageDist=nil,nil
  c.log("world stage "..id)
 end
 function c:prepareBattleRoutes()
  local id=Book.stage(g.story)
  if self.worldStage~=id then
   -- The battle uses this surface for its first placements and gate checks.
   -- Apply it before deployment even if the chapter fade is still running.
   stage(id)
   self.stagePending=nil
  else
   routes(id)
  end
  return id
 end
 local restore=g.restore
 function g:restore()
  -- Validate the checkpoint against its own stage before touching live scene state.
  readingSave=true
  local ok,loaded=pcall(restore,self)
  readingSave=false
  if not ok then error(loaded,0) end
  if loaded then
   c.stagePending,c.stageFade=nil,0
   local id=Book.stage(self.story)
   if c.worldStage~=id then stage(id) end
  end
  return loaded
 end
 local function position()
  local t=c.tactics
  local overview=fortOverview~=nil and t.b~=nil and t.lod~=nil and t.lod.active==true
  if overview~=usingOverview then
   usingOverview=overview;fortOverview.visible=overview;fortDetail.visible=not overview
   for _,cap in ipairs(fortParts) do cap.visible=not overview end
  end
  local s=g.story
  local wanted=s.film=="closure" and (c.filmTime or 0)>3 and "fort" or Book.stage(s)
  if wanted~=c.worldStage then
   if not c.worldStage then stage(wanted)
   elseif c.stagePending~=wanted then c.stagePending=wanted;c.stageFade=.5 end
  end
  if c.stagePending and c.stagePending~=wanted then c.stagePending=nil end
  if c.stagePending and (c.stageFade or 0)<=.25 then stage(c.stagePending);c.stagePending=nil end
  local id=c.worldStage
  for j,a in ipairs(patrols) do
   if id=="alert" then
    local t=c.h.t
    if t~=a.patrolTime then
     local elapsed=a.patrolTime and t-a.patrolTime or 0
     local f=(math.sin(t*.45-j*.19)+1)*.5
     local x,z=91.05+f*4.4-.35*j,52.13-f*3.38-.24*j
     a.root.position=V(x,g.map:elevation(x,z),z);a.root.angleY=math.cos(t*.45-j*.19)>0 and 128 or -52
     if a.catalogSoldier then
      BattleModels.pose(a,a.model,elapsed,x,z,1)
     else
      Rigid.update(a,a.body,elapsed,x,z)
      a.right.angleX=17*math.sin(t*4-j)
     end
     a.patrolTime=t
    end
   elseif a.patrolTime then
    a.patrolTime,a.catalogX,a.catalogZ=nil,nil,nil
    Rigid.reset(a)
   end
  end
  for _,w in ipairs(workers) do
   if w.stage==id then
    local t=c.h.t
    if t~=w.lastTime then
     local elapsed=w.lastTime and t-w.lastTime or 0
     local x=A.pace(w.a,w.lane,w.x,w.z,1.4,.72,elapsed,true,nil,t*.72+w.x)
     w.a.root.position=V(x,g.map:elevation(x,w.z),w.z)
     Cart.poseWorker(w.a,w.profile,elapsed)
     local cartX,cartZ=x+w.profile.lead,w.z+w.profile.side
     w.cart:move(cartX,g.map:elevation(cartX+.208,cartZ),cartZ,elapsed>0)
     w.cart:enableCollision(g.native,g.map.sceneCollision)
     w.lastTime=t
    end
   else
    w.lastTime,w.a.pacePhase=nil,nil
    A.reset(w.a)
   end
  end
  local remembering=s.page=="纪事" and s.film=="sacrifice"
  if not remembering then mourn.visible=false end
  local fallen=Book.wangFallen(s)
  if fallen or remembering then
   for _,k in ipairs({"pei","de"}) do
    c.dressing.actors[k].root.visible=false
    c.h.s.actors[k].root.visible=false
    g.registry.items[k].node.visible=false
   end
  end
  local u=g:target("uncle").point
  local x,z=u[1]+1.95,u[2]+.52
  kin.root.visible=(s.step>=20 and s.day<=9) or (remembering and (c.filmTime or 0)>=11.3)
  kin.root.position=V(x,g.map:elevation(x,z),z);kin.root.angleY=-30
  local role=Dialogue.resolve(g);local speaking=role and role.key
  guard.root.visible=s.page=="交谈" and s.step==25
  if guard.root.visible then
   local gx,gz=u[1]+.38,u[2]-1.48
   guard.root.position=V(gx,g.map:elevation(gx,gz),gz)
   guard.root.angleY=math.deg(math.atan(g.map.x-gx,g.map.y-gz))
   if not guard.catalogSoldier then
    local t=c.h.t;guard.head.angleX=3*math.sin(t*4);guard.right.angleX=-10+5*math.sin(t*3)
   end
  end
  local surveying=s.page=="纪事" and s.film=="survey"
  A.use(kin,surveying and "shuguo_map" or "shuguo")
  if surveying then
   local held=kin.clip=="MapHeld" or (kin.clip=="MapReview" and not kin.model.playing)
   A.play(kin,held and "MapHeld" or "MapReview")
  else
   if speaking=="shuguo" then kin.root.angleY=math.deg(math.atan(g.map.x-x,g.map.y-z)) end
   A.play(kin,speaking=="shuguo" and "Talk" or "Idle")
  end
  local m=g:target("merchant").point
  guest.root.visible=s.step==31;guest.root.position=V(m[1]+1.55,0,m[2])
  if speaking=="visitor" then guest.root.angleY=math.deg(math.atan(g.map.x-guest.root.x,g.map.y-guest.root.z)) end
  A.play(guest,speaking=="visitor" and "Talk" or "Idle")
 end
 local function clearFilmPresentation()
  c.filmTime=nil;memory.visible=false;mourn.visible=false
  captionsRoot.visible=false;dialogueRoot.visible=false;lastCaption=nil
  if g.campaignInk then g.campaignInk.visible=true end
 end
 local function finish()
  local s=g.story;local kind=s.film
  if kind=="folk" then s.optional.folk=true;c:emit("UI_QUEST_COMPLETE") end
  if kind=="closure" then s.optional.completedFort=true end
  if kind=="sacrifice" then s.optional.remembrance=true end
  s.film=nil;clearFilmPresentation()
  c.h.r:restore(c.filmPose);c.h.ui:flush();s:advance();g:save();position();c.log("film finish "..kind.." -> "..s.step);if c.returnAfterFilm then c:resumeEstate() end
 end
 function c:selectChapter(key)
  if key=="homestead" then self:enterEstate(true);return end
  if key=="battle" then self:practice();return end
  local step=assert(Book.entries[key]);self:title()
  local s=g.story;s.step=step;s.day=Story.nodes[step][1]
  if key=="chapter1" then g.uiState.titleConfirm="intro";return end
  s.name="顾溯川";s.page="探索";s.optional.directEntry=true
  if s.day>=7 then s.materials=2 end
  if s.day>=8 then s.optional.completedFort=true end
  local p=g:target(Story.nodes[step][2]).point;g.map.x,g.map.y=p[1],p[2];g.map.z=g.map:elevation(p[1],p[2])
  c.calendar:start(s.day);c.calendarDay=s.day;c.calendarStory=s;c.firstDawn=true;position()
 end
 local tick=c.tick
 function c:tick(dt,i,draw)
  if self.memoryReturn and (i.memoryExit or self.replayEnds and g.story.step>=self.replayEnds) then
   if self.filmTime or g.story.film=="folk" then clearFilmPresentation() end
   self:resumeEstate();return
  end
  self.stageFade=math.max(0,(self.stageFade or 0)-dt)
  local s=g.story;position();self:updateEstate(dt)
  if draw and not folk and not self.tactics.b and (s.page=="探索" or s.page=="交谈") then
   local soon=s.optional.atHome and s.optional.folk or not s.optional.atHome and s.step>=Book.entries.chapter4 and s.step<=31
   if soon then prepareFolk(true) end
  end
  if self.tactics.orderPrompt and i.back then self.tactics:command("cancel");i.back=false;i.interact=false end
  if self.homeMenu and i.back then self.homeMenu=nil;i.back=false;i.interact=false end
  if i.decor and s.optional.atHome and self.estateScene.root.visible and math.abs(g.map.x-self.estateScene.x)<8 and math.abs(g.map.y-self.estateScene.z)<7.1 then self:openEstate("decor") end
  if s.page=="结尾" and g.uiState.credits then
   self.creditTime=(self.creditTime or 0)+dt
   if self.creditTime>=6.0 then self.creditTime=nil;g.uiState.credits=nil;self:enterEstate(false);return end
  else self.creditTime=nil end
  if s.step==32 and s.page=="探索" and not self.calendar.active and self.calendarDay==s.day then s.page="纪事";s.film="modern" end
  if s.page~="纪事" then tick(self,dt,i,draw);position();return end
  local k=s.film
  if k=="folk" and not folk then
   if i.skip then
    self.filmPose=self.h.r:snapshot();finish();return
   end
   if not prepareFolk(draw) then
    if g.campaignInk then g.campaignInk.visible=false end
    self.h.caption.node.visible=false
    drawCaption(folkLoading,s)
    return
   end
  end
  -- The modern establishing shots render the heritage sites without the gameplay avatar.
  if k=="modern" and self.avatar then self.avatar.anchor.visible=false end
  if not self.filmTime then
   if g.campaignInk then g.campaignInk.visible=false end
   self.filmTime=0;self.filmPose=self.h.r:snapshot();self.filmCue=0;self.h.caption.node.visible=false
   memory.visible=k=="folk";mourn.visible=k=="sacrifice";captionsRoot.visible=true
   for _,a in ipairs(refugees) do A.reset(a) end
   if k=="folk" then folk:reset() end
   audio.dispatch(self,k=="sacrifice" and "MUS_THEME_WATCH" or k=="folk" and "MUS_THEME_WATER_TOWN" or "MUS_THEME_WATCH_SIMPLE")
   self.log("film start "..k)
  end
  self.filmTime=self.filmTime+dt;local t=self.filmTime
  if i.skip or t>=durations[k] then finish();return end
  local current=1;for j,v in ipairs(captions[k]) do if t>=v[1] then current=j end end
  drawCaption(captions[k][current],s)
  local shot
  if k=="folk" then
   shot=folk:update(t,current,dt)
  elseif k=="sacrifice" then
   mourn.visible=current<4
   for j,a in ipairs(lost) do
    local u=math.max(0,math.min(1,(t-(j-1)*3.55-1.75)/1.65));u=u*u*(3-2*u)
    local x,z=arch.world(6.5+(j-1)*.61,j==1 and -.82 or .84)
    a.root.angleZ=(j==1 and -85 or 83)*u;a.root.position=V(x,g.map:elevation(x,z)+.11*u,z)
    A.play(a,u>0 and "BendKnee" or "Gesture");a.root.angleY=math.deg(math.atan(-arch.ux,-arch.uz))
   end
   for j,a in ipairs(refugees) do
    local p=math.min(1,(t+j*.62)/12)
    local x,z=arch.world(2.2+9.9*p,(j%2==0 and .48 or -.36))
    a.root.position=V(x,g.map:elevation(x,z),z);a.root.angleY=math.deg(math.atan(arch.ux,arch.uz));A.locomotion(a,dt,p>=1 and "Idle" or nil)
    a.root.visible=p<1
   end
   local hx,hz=arch.world(6.5,.1)
   halo.visible=current==3;halo.position=V(hx,g.map:elevation(hx,hz)+.28,hz)
   local h=.45+1.5*((t*1.3)%1);halo.scale=V(h,h,h)
   if current==3 and self.filmCue~=3 then audio.dispatch(self,"MUS_THEME_JADE_RELEASE");self:emit("REWIND_START") end
   if current<4 then
    local ex,ez=arch.world(10.0-t*.12,5.5)
    shot={ex,4.7,ez,hx,g.map:elevation(hx,hz)+.48,hz}
   else
    if self.filmCue~=4 then audio.dispatch(self,"MUS_THEME_WATCH_MOTIF") end
    local u=g:target("uncle").point
    local live=c.dressing.actors.uncle
    local x,z=u[1]+1.95,u[2]+.52
    live.root.position=V(u[1],g.map:elevation(u[1],u[2]),u[2]);live.root.angleY=49
    kin.root.position=V(x,g.map:elevation(x,z),z);kin.root.angleY=-29
    kin.root.visible=true
    c.h.s.actors.uncle.root.visible=false
    g.registry.items.uncle.node.visible=false
    local speaker=current==4 and live or kin
    A.play(live,speaker==live and "Talk" or "Idle")
    A.play(kin,speaker==kin and "Talk" or "Idle")
    shot={u[1]-1.9,1.79,u[2]+5.05,u[1]+.94,.76,u[2]+.24}
   end
  elseif k=="modern" then
   local p=({{50,65},{84,61},{111,38},{148,25}})[current];shot={p[1]+7-t*.085,4.1,p[2]+8,p[1],.85,p[2]}
  else
   local p=k=="closure" and {162,53} or k=="survey" and {26.8,88} or {148,25}
   if k=="survey" then
    local x,z=p[1],p[2];local y=g.map:elevation(x,z)
    kin.root.position=V(x,y,z);kin.root.angleY=39
    local uncle=c.dressing.actors.uncle
    uncle.root.position=V(x+1.18,g.map:elevation(x+1.18,z+.22),z+.22);uncle.root.angleY=-62
    A.play(uncle,"Idle")
    shot={x+2.1+t*.12,y+2.0,z+3.3,x+.39,y+.73,z}
   elseif k=="patrol" and t<3.5 then
    shot={94+t,81,118,86,.8,60}
   else shot={p[1]+9+t*.8,5+t*.47,p[2]+12,p[1],1,p[2]} end
  end
  if k=="modern" and current==4 and self.filmCue~=4 then audio.dispatch(self,"MUS_THEME_WATCH_CODA") end
  self.filmCue=current;self.h.r:look(shot);audio.update(self,dt,"MARKET")
 end
 local close=c.close
 function c:close() require("CombatPeople").bearing={{.88,-.47},{-.64,.77},{-.30,-.954}};for j=1,4 do march[j]=oldMarch[j] end;captionsRoot:removeFromParent();dialogueRoot:removeFromParent();root:removeFromParent();close(self) end
 position()
end
return W
