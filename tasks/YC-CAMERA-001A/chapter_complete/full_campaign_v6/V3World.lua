local D=require("Dora")
local Startup=require("CampaignStartup")
local E=require("Estate")
local S=require("VillageStories")
local Signals=require("FieldSignals")
local W={}
local function model(root,id)
 local n=assert(D.Model3D("v3models/"..id..".glb"));root:addChild(n)
 Startup.checkpoint()
 return n
end
function W.install(c)
 local g=c.g;local legacy=c.dressing.nodes["distant-hills"];if legacy then legacy.visible=false end
 g.root:addChild(assert(D.Model3D("landscape.glb")))
 Startup.checkpoint()
 g.root:addChild(assert(D.Model3D("overview/field-margin.glb")))
 local board=model(g.root,"board")
 board.position=D.Vec3(69.80,g.map:elevation(69.80,67.00),67.00)
 local lo,hi=board:getLocalBoundsMin(),board:getLocalBoundsMax()
 c.dialogueBoard={node=board,radius=.5*math.sqrt((hi.x-lo.x)^2+(hi.z-lo.z)^2)+.07};board.angleY=35
 local familyKeeper=c.dressing.citizen(g.root,"resident")
 local familyPoint=g:target("pei").point;familyKeeper.root.position=D.Vec3(familyPoint[1]-1.85,g.map:elevation(familyPoint[1]-1.85,familyPoint[2]+.75),familyPoint[2]+.75)
 c.genealogyKeeper=familyKeeper
 c.worldPeople[#c.worldPeople+1]=familyKeeper
 local letter=model(g.root,"folded-letter")
 local lx,lz=table.unpack(S.sources[1])
 letter.position=D.Vec3(lx,g.map:elevation(lx,lz)+.002,lz)
 letter.angleY=19
 letter.visible=false
 -- The shore fisherman mans the moored boat; retain a separate pilot on the moving vessel.
 local trader=assert(D.Model3D("v2models/MIL-ENEMY-BOAT-01.glb"));g.root:addChild(trader)
 Startup.checkpoint()
 local crew=Signals.crew(trader,false)
 local river=require("RiverFerry");c.crew={crew};c.trader=trader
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
  if (self.echoTime or 0)>0 then self.echoTime=math.max(0,self.echoTime-dt) end
  local x,z,bearing,phase=river.pose(time)
  local yaw=Signals.turn(phase,math.pi/2-.17,.34)+Signals.turn(phase,3*math.pi/2-.17,.34)
  trader.position=D.Vec3(x,-.13,z)
  trader.angleY=bearing+yaw
  local overview=self.tactics.lod
  Signals.row(crew,.52+.54*math.abs(math.cos(phase)),overview and overview.active)
 end
end
return W
