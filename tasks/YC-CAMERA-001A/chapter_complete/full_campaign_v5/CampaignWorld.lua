local D=require("Dora")
local Book=require("CampaignBook")
local Story=require("story")
local audio=require("ChapterAudioRouter")
local cells=require("WallCells")
local V=D.Vec3
local W={}
local function group(parent)
 local n=D.Node3D();parent:addChild(n);return n
end
local function mesh(parent,name,x,y,z)
 local n=assert(D.Model3D("stages/"..name..".glb"),name);parent:addChild(n);n.position=V(x or 0,y or 0,z or 0);return n
end
local function person(parent,id,x,z)
 local a=require("QualityVillage").citizen(parent,id);a.root.position=V(x,0,z);return a
end
local captions={
 sacrifice={{0,"王沛留在渡口，护送最后一批乡亲登船。"},{3,"王德回身接应，身影终于消失在烟尘里。"},{6,"玉光再度亮起。渡船回到岸边，那两个人却没有回来。"},{9,"宗祠留下两个空位。能带走的人，都要带走。"}},
 survey={{0,"王叔果沿地基展线；王叔杲逐一核对道路与水口。"},{4,"石料从水边进场，人还要沿旧路回家。"}},
 closure={{0,"架上最后一块条石落定。"},{4,"水门合拢，熟悉的河道仍流过堡内。"}},
 patrol={{0,"嘉靖三十八年　·　百年守望"},{4,"从城门望向内河，街市和祠堂依旧在原处。"}},
 folk={{0,"宁村来客的回忆　·　巡游仪仗"},{7,"拼字龙灯　·　灯节随人步起伏，龙身盘成一折长笔。"},{15,"拦街福与百家宴　·　各家的碗筷摆上了同一张长桌。"}},
 modern={{0,"现代　·　河埠边的石阶仍在。"},{3,"石桥之上，河水穿过旧时的街巷。"},{6,"祠堂里保存着姓名，石墙上还留着修补的痕迹。"},{9,"让一座城成为家园的，是生活在其中的人。"}}
}
local durations={sacrifice=12,survey=7,closure=8,patrol=8,folk=23,modern=13}
function W.install(c)
 local g=c.g;local root=group(g.root);local stageRoots={}
 for _,id in ipairs({"alert","works","raised","fort","modern"}) do stageRoots[id]=group(root);stageRoots[id].visible=false end
 for _,id in ipairs({"works","raised","fort"}) do mesh(stageRoots[id],id) end
 for _,p in ipairs({{77,72},{89,51},{93,53}}) do mesh(stageRoots.alert,"bales",p[1],0,p[2]);mesh(stageRoots.alert,"standard",p[1]+1,0,p[2]) end
 local patrols={}
 for j=1,3 do patrols[j]=person(stageRoots.alert,j==1 and "de" or "instructor",88,52) end
 local workers={}
 for _,id in ipairs({"works","raised"}) do for j=1,5 do
  local lanes={{27.5,84},{29,85.3},{29,90.9},{31,92.2},{38,89.15}}
  local x,z=table.unpack(lanes[j])
  local a=person(stageRoots[id],j%2==0 and "smith" or "resident",x,z)
  workers[#workers+1]={a=a,x=x,z=z,stage=id,cart=mesh(stageRoots[id],"stonecart",x,0,z+.7)}
 end end
 for _,p in ipairs({{49,64},{78,70},{111,38},{148,27}}) do mesh(stageRoots.modern,"stele",p[1],0,p[2]);mesh(stageRoots.modern,"exhibit",p[1]+1.4,0,p[2]+.2) end
 local kin=person(root,"uncle",0,0);local guest=person(root,"vendor",0,0)
 local memory=group(root);memory.visible=false
 local cast,lights={},{};local px,pz=69,71
 for j=1,12 do
  local a=person(memory,j%2==0 and "vendor" or "resident",px,pz)
  cast[j]=a
  lights[j]=mesh(memory,j<=4 and "standard" or j==5 and "dragonhead" or "dragon",px,0,pz)
 end
 local feastX,feastZ=73,78.5
 for j=1,6 do mesh(memory,"lantern",feastX+(j-3.5)*1.13,0,feastZ+2.34) end
 for _,offset in ipairs({-1.68,1.68}) do
  local tableModel=mesh(memory,"table",feastX+offset,0,feastZ);tableModel.angleY=90
 end
 local mourn=group(root);mourn.visible=false
 local lost={person(mourn,"pei",51,67),person(mourn,"de",52,68)}
 local halo=mesh(mourn,"resonance",84,1,61)
 local refugees={};for j=1,6 do refugees[j]=person(mourn,j%2==0 and "resident" or "farmer",84,61) end
 local captionsRoot=D.Node();D.Director.ui:addChild(captionsRoot);captionsRoot.order=160;captionsRoot.visible=false
 local label=D.Label("sarasa-mono-sc-regular",27);captionsRoot:addChild(label);label.color=D.Color(0xfff1eee4)
 local plate=D.DrawNode();captionsRoot:addChild(plate);plate.order=-1
 plate:drawPolygon({D.Vec2(-510,-24),D.Vec2(510,-24),D.Vec2(510,24),D.Vec2(-510,24)},D.Color(0xdd2e2924))
 local oldClear=g.map.clear
 local index={}
 for _,a in ipairs(cells) do
  local k=math.floor(a[1]/4)..":"..math.floor(a[2]/4);index[k]=index[k] or {};table.insert(index[k],a)
 end
 local function deck(x,z,id)
  local heights={works=.65,raised=1.55,fort=2.25,modern=2.25}
  local height=heights[id];if not height then return end
  if math.abs(x-145.4)<=1.35 and z>=25.39 and z<=32.345 then return height*math.max(1,math.min(12,1+math.floor((32.345-z)/.38)))/12 end
  for ix=math.floor((x-2)/4),math.floor((x+2)/4) do for iz=math.floor((z-2)/4),math.floor((z+2)/4) do
   for _,a in ipairs(index[ix..":"..iz] or {}) do if id~="works" or a[5]%3~=1 then
    local dx,dz=x-a[1],z-a[2];local r=math.rad(a[3]);local offset=math.abs(dx*math.cos(r)-dz*math.sin(r))
    if offset<=1.35 and math.abs(dx*math.sin(r)+dz*math.cos(r))<=a[4]/2+.10 then
     return id=="works" and (a[5]%2==0 and .65 or .32) or id=="raised" and (a[5]%3==0 and 1.55 or .90) or 2.25
    end
   end end
  end end
 end
 local baseHeight=g.map.elevation
 function g.map:elevation(x,z) return deck(x,z,Book.stage(g.story)) or baseHeight(self,x,z) end
 function g.map:clear(x,z)
  local id=Book.stage(g.story);local h=deck(x,z,id)
  if h then
   local actor=c.tactics.b and c.tactics.b.hero;local ax,az=self.x,self.y;if actor then ax,az=actor.x,actor.z end
   local from=deck(ax,az,id) or baseHeight(self,ax,az)
   if math.abs(from-h)>.38 then return false end
   return true
  end
  local actor=c.tactics.b and c.tactics.b.hero
  local ax,az=self.x,self.y;if actor then ax,az=actor.x,actor.z end
  if (x-ax)^2+(z-az)^2<.9 then
   local from=deck(ax,az,id);if from and from-baseHeight(self,x,z)>.38 then return false end
  end
  return oldClear(self,x,z)
 end
 local march=require("march");local oldMarch={table.unpack(march)};local fortMarch=require("FortMarch")
 local function routes(id)
  local fortified=id=="works" or id=="raised" or id=="fort" or id=="modern"
  require("CombatPeople").bearing=fortified and {{.32,-.948},{-.83,.55},{.77,-.64}} or {{.88,-.47},{-.64,.77},{-.30,-.954}}
  for j=1,4 do march[j]=fortified and fortMarch[j] or oldMarch[j] end
 end
 function c:prepareBattleRoutes()
  local id=Book.stage(g.story);routes(id);return id
 end
 local function stage(id)
  for k,n in pairs(stageRoots) do n.visible=k==id or k=="fort" and id=="modern" end
  routes(id)
  if g.daylight then g.daylight.angles=V(id=="alert" and -32 or -55,id=="alert" and 24 or -32,0);g.daylight.intensity=id=="alert" and 1.22 or 1.6 end
  c.worldStage=id;c.log("world stage "..id)
 end
 local function position()
  local s=g.story;local id=s.film=="closure" and (c.filmTime or 0)>3 and "fort" or Book.stage(s);if id~=c.worldStage then
   if not c.worldStage then stage(id)
   elseif c.stagePending~=id then c.stagePending=id;c.stageFade=.5 end
  end
  if c.stagePending and c.stagePending~=id then c.stagePending=nil end
  if c.stagePending and (c.stageFade or 0)<=.25 then stage(c.stagePending);c.stagePending=nil end
  if id=="alert" then for j,a in ipairs(patrols) do
   local f=(math.sin(c.h.t*.45-j*.19)+1)*.5
   local x,z=91.05+f*4.4-.35*j,52.13-f*3.38-.24*j
   a.root.position=V(x,g.map:elevation(x,z),z);a.root.angleY=math.cos(c.h.t*.45-j*.19)>0 and 128 or -52
   a.right.angleX=17*math.sin(c.h.t*4-j)
  end end
  for _,w in ipairs(workers) do if w.stage==id then
   local phase=c.h.t*.72+w.x;local x=w.x+math.sin(phase)*1.4;w.a.root.position=V(x,0,w.z)
   w.a.root.angleY=90;w.a.right.angleX=20+28*math.sin(phase*3)
   w.cart.position=V(x+1.58,0,w.z);w.cart.angleY=90
  end end
  for _,k in ipairs({"pei","de"}) do if s.step>=20 then c.dressing.actors[k].root.visible=false end end
  local u=g:target("uncle").point;kin.root.visible=s.step>=20 and s.day<=9;kin.root.position=V(u[1]+.75,0,u[2]+.65)
  local m=g:target("merchant").point;guest.root.visible=s.step==31;guest.root.position=V(m[1]+.7,0,m[2])
 end
 local function finish()
  local s=g.story;local kind=s.film
  if kind=="folk" then s.optional.folk=true;c:emit("UI_QUEST_COMPLETE") end
  if kind=="closure" then s.optional.completedFort=true end
  if kind=="sacrifice" then s.optional.remembrance=true end
  s.film=nil;c.filmTime=nil;memory.visible=false;mourn.visible=false;captionsRoot.visible=false;if g.campaignInk then g.campaignInk.visible=true end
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
  if self.memoryReturn and (i.memoryExit or self.replayEnds and g.story.step>=self.replayEnds) then self:resumeEstate();return end
  self.stageFade=math.max(0,(self.stageFade or 0)-dt)
  local s=g.story;position();self:updateEstate(dt)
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
  if not self.filmTime then
   if g.campaignInk then g.campaignInk.visible=false end
   self.filmTime=0;self.filmPose=self.h.r:snapshot();self.filmCue=0;self.h.caption.node.visible=false
   memory.visible=k=="folk";mourn.visible=k=="sacrifice";captionsRoot.visible=true
   audio.dispatch(self,k=="sacrifice" and "MUS_THEME_WATCH" or k=="folk" and "MUS_THEME_WATER_TOWN" or "MUS_THEME_WATCH_SIMPLE")
   self.log("film start "..k)
  end
  self.filmTime=self.filmTime+dt;local t=self.filmTime
  if i.skip or t>=durations[k] then finish();return end
  local current=1;for j,v in ipairs(captions[k]) do if t>=v[1] then current=j end end
  label.text=captions[k][current][2];local scale=math.min(D.View.size.width/1440,D.View.size.height/810)
  captionsRoot.scaleX=scale;captionsRoot.scaleY=scale;captionsRoot.y=-D.View.size.height*.37
  local shot
  if k=="folk" then
   for j,a in ipairs(cast) do
    local p=t*.62-j*.32;local x=px+math.sin(p)*2.55;local z=pz+math.cos(p)*1.28
    if current==2 and j>=5 then
     local strokes={{0,-1.65},{-.22,-.63},{0,.15},{0,1.0},{-1.15,.05},{-1.86,.94},{1.02,-.22},{1.75,1.02}}
     local to=strokes[j-4];local f=math.max(0,math.min(1,(t-10)/2.3))
     x=(px-2.2+(j-5)*.67)*(1-f)+(px+to[1])*f
     z=(pz+.65*math.sin(t*1.3-j*.75))*(1-f)+(pz+to[2])*f
    end
    if current==3 then x=feastX+((j-1)%6-2.5)*1.04;z=feastZ+(j>6 and 1.20 or -1.20) end
    a.root.position=V(x,0,z);a.root.angleY=current==3 and (j>6 and 180 or 0) or math.deg(math.atan(math.cos(p)*2.8,-math.sin(p)*1.45))
    lights[j].position=V(x,.16*math.sin(p*2),z);lights[j].angleY=current==2 and -90 or a.root.angleY;lights[j].visible=current<3
   end
   local focusX=current==3 and feastX or px;local z=current==3 and feastZ or pz;shot=current==2 and t>10 and {px+1,7.4,z+4,px,.9,z} or (current==3 and {focusX+.8,7.4,z+3.15,focusX,.65,z} or {focusX+6-.1*t,3.3,z+6.4,focusX,.9,z})
  elseif k=="sacrifice" then
   for j,a in ipairs(lost) do
    local u=math.max(0,math.min(1,(t-(j-1)*3-.9)/1.5));local x,z=83.8+j*.44,61+j*.67
    a.root.angleZ=-80*u;a.root.position=V(x,g.map:elevation(x,z)+.13*u,z)
    a.right.angleX=-45*math.sin(math.min(t,3*j)*5);a.root.angleY=42
   end
   for j,a in ipairs(refugees) do
    local p=math.min(1,(t+j*.7)/12);local x,z=83.1+6*p+(j%2)*.4,62.4-7.8*p
    a.root.position=V(x,g.map:elevation(x,z),z);a.root.angleY=143;a.left.angleX=18*math.sin(t*5+j)
   end
   halo.visible=current==3;halo.position=V(84.4,g.map:elevation(84.4,62)+.18,62)
   local h=.45+1.5*((t*1.3)%1);halo.scale=V(h,h,h)
   if current==3 and self.filmCue~=3 then audio.dispatch(self,"MUS_THEME_JADE_RELEASE");self:emit("REWIND_START") end
   shot=current<4 and {88.3-t*.11,4.0,65.4,84.6,1.35,62.1} or {119,8,45,111,1,38}
  elseif k=="modern" then
   local p=({{50,65},{84,61},{111,38},{148,25}})[current];shot={p[1]+7-t*.085,4.1,p[2]+8,p[1],.85,p[2]}
  else
   local p=k=="closure" and {162,53} or k=="survey" and {26.8,88} or {148,25}
   if k=="patrol" and t<3.5 then
    shot={94+t,81,118,86,.8,60}
   else shot={p[1]+9+t*.8,5+t*.47,p[2]+12,p[1],1,p[2]} end
  end
  if k=="modern" and current==4 and self.filmCue~=4 then audio.dispatch(self,"MUS_THEME_WATCH_CODA") end
  self.filmCue=current;self.h.r:look(shot);audio.update(self,dt,"MARKET")
 end
 local close=c.close
 function c:close() require("CombatPeople").bearing={{.88,-.47},{-.64,.77},{-.30,-.954}};for j=1,4 do march[j]=oldMarch[j] end;captionsRoot:removeFromParent();root:removeFromParent();close(self) end
 position()
end
return W
