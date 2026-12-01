local D=require("Dora")
local E=require("Estate")
local S=require("VillageStories")
local W={}
local function model(root,id)
 local n=assert(D.Model3D("v3models/"..id..".glb"));root:addChild(n);return n
end
function W.install(c)
 local g=c.g;local legacy=c.dressing.nodes["distant-hills"];if legacy then legacy.visible=false end;g.root:addChild(assert(D.Model3D("landscape.glb")));g.root:addChild(assert(D.Model3D("overview/field-margin.glb")))
 local board=model(g.root,"board");board.position=D.Vec3(68.30,.01,69.15)
 local lo,hi=board:getLocalBoundsMin(),board:getLocalBoundsMax()
 c.dialogueBoard={node=board,radius=.5*math.sqrt((hi.x-lo.x)^2+(hi.z-lo.z)^2)+.07};board.angleY=35
 local echoes={};c.echoProps=echoes
 for j,echo in ipairs(S.echoes) do
  local p=S.point(c,echo[2]);local pedestal=D.Node3D();g.root:addChild(pedestal)
  pedestal.position=D.Vec3(p[1]+.35,g.map:elevation(p[1],p[2]),p[2])
  pedestal:addChild(assert(D.Model3D("overview/echo-lotus.glb")))
  local bi=assert(D.Model3D("overview/echo-jade-bi.glb"));pedestal:addChild(bi);bi.y=.77
  local motes={}
  for k=1,4 do local n=assert(D.Model3D("PLACEHOLDER_unit.glb"));pedestal:addChild(n)
   n:getMaterial(0).baseColor=D.Color(0xffc1e7bf);motes[k]=n
  end
  echoes[j]={root=pedestal,bi=bi,motes=motes}
 end
 local familyKeeper=c.dressing.citizen(g.root,"resident")
 local familyPoint=g:target("pei").point;familyKeeper.root.position=D.Vec3(familyPoint[1]-1.85,g.map:elevation(familyPoint[1]-1.85,familyPoint[2]+.75),familyPoint[2]+.75)
 c.worldPeople[#c.worldPeople+1]=familyKeeper
 local letter=model(g.root,"folded-letter");letter.position=D.Vec3(50.81284,.12,66.96721)
 local boats={};local function seat(parent,moored)
  local body,oar=require("FieldSignals").crew(parent,false);body.position=moored and D.Vec3(-1.08,.22,0) or D.Vec3(0,.32,-.89);if moored then body.angleY=90 end;boats[#boats+1]={body=body,oar=oar}
 end
 -- The shore fisherman mans the moored boat; retain a separate pilot on the moving vessel.
 local trader=assert(D.Model3D("v2models/MIL-ENEMY-BOAT-01.glb"));g.root:addChild(trader);seat(trader,false)
 local river=require("RiverTrack");c.crew=boats;c.trader=trader
 local tick=c.tick;local time=0
 function c:tick(dt,input,draw)
  time=time+dt
  local state=g.story.estate or {}
  familyKeeper.root.visible=state.job3==1;letter.visible=state.job1==1 and not state.taskproof1
  if familyKeeper.root.visible then familyKeeper.root.angleY=math.deg(math.atan(g.map.x-familyPoint[1],g.map.y-familyPoint[2]));require("APackActors").play(familyKeeper,"Idle") end
  local i=input or {};local active=self.homeMenu;local studio=active=="decor" or active=="restaurant"
  local worldInput=i
  if active then worldInput={right=0,forward=0,dx=0,dy=0,wheel=0,back=i.back};if active=="paper" and (i.interact or i.skip) then worldInput.back=true end end
  if g.story.optional.atHome and not g.uiState.nav then worldInput.guide=false end
  
  tick(self,dt,worldInput,draw)
  if self.homeMenu and studio then require("HomeStudio").tick(self,dt,i) end
  if self.homeMenu~="decor" then self.estateScene.studio=nil end
  if S.letters[g.story.step] and g.story.page=="探索" and not self.calendar.active and not self.homeMenu and self.h.ui.page=="hud" and not g.story.optional.atHome then
   local e=E.state(g.story);local key="paper"..g.story.step
   if not e[key] then e[key]=1;self:openEstate("paper",g.story.step);self:emit("SFX_PAPER_FLIP");g:save() end
  end
  local talking=g.story.page=="交谈" or g.uiState.roadText
  for j,n in ipairs(echoes) do
   n.root.visible=not talking and (j~=3 or g.story.day>=6) and not ((g.story.estate or {})["echo"..j])
   if n.root.visible then n.bi.angleY=time*22+j*32;n.bi.y=.77+.035*math.sin(time*1.65+j)
    for k,m in ipairs(n.motes) do local f=(time*.42+k*.25)%1;local a=time*.75+k*1.57
     m.position=D.Vec3(.30*math.cos(a),.26+.68*f,.30*math.sin(a));local r=.024*math.sin(f*math.pi);m.scale=D.Vec3(r,r*1.4,r)
    end
   end
  end
  if (self.echoTime or 0)>0 then
   self.echoTime=math.max(0,self.echoTime-dt);local u=math.sin(math.pi*self.echoTime/1.45)*.18;local p=self.echoPose
   if p and not self.tactics.b then self.h.r:look({p[1]+(p[4]-p[1])*u,p[2]+(p[5]-p[2])*u,p[3]+(p[6]-p[3])*u,p[4],p[5],p[6]}) end
  end
  local phase=time*.048-.34;local at=1+(#river-2)*(.5+.42*math.sin(phase));local j=math.floor(at);local a,b=river[j],river[j+1];local f=at-j
  trader.position=D.Vec3(a[1]+(b[1]-a[1])*f,-.13,b[2]*f+a[2]*(1-f));trader.angleY=math.deg(math.atan(b[1]-a[1],b[2]-a[2]))+(math.cos(phase)<0 and 180 or 0)
  for j,v in ipairs(boats) do v.oar.angleX=20*math.sin(time*2.8+j);v.body.angleX=3*math.sin(time*2.8+j) end
 end
end
return W