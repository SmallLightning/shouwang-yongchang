-- V6 future siege. The defenders hold the courtyard and the attackers stay outside.
-- One clock drives both the forward action and the visible rewind.
local D=require("Dora")
local V=D.Vec3
local arrowMotion=require("SiegeArrows")
local dressing=require("SiegeDressing")
local Rigid=require("RigidLocomotion")
local BootContact=require("SiegeOuterContact")
local guardSoles=require("SiegeGuardSoleData")
local S={}
local strikeArrow=42
-- Keep the defending line clear of the fallen hero and the stonework.
local meleeMarks={
 {86.00,.70},{87.95,.68},{90.06,4.40},{92.09,.70},{94.12,.72},
 {85.42,3.28},{87.72,3.22},{92.38,3.25},{94.58,3.30},
}
-- The courtyard and the earth outside the wall use different ground planes.
local outsideGround=-.013
local outsideClearance=.015
local guardGround=.008
local fallen={}
for _,extent in ipairs({{.26,1.12,.155},{.413,.91,.119},{.201,1.585,.176}}) do
 local x,y,z=table.unpack(extent)
 for _,sx in ipairs({-x,x}) do
  for _,sz in ipairs({-z,z}) do fallen[#fallen+1]=V(sx,y,sz) end
 end
end
local function settle(m,fall)
 local n=m.n
 -- Imported bone children do not expose their animated world transform to Lua.
 local low=BootContact.sampleFeet(n,m.rigidClip,guardSoles,m.footContacts)
 if fall>0 then
  for _,point in ipairs(fallen) do low=math.min(low,n:convertToWorldSpace(point).y) end
 end
 local lift=guardGround-low
 n.y=n.y+lift
 for i,shade in ipairs(m.footShadows) do
  local point=m.footContacts[i]
  point.y=point.y+lift
  dressing.placeContact(shade,point,math.max(0,point.y-guardGround))
 end
 local chest=n:convertToWorldSpace(V(0,.84,.02))
 dressing.placeContact(m.bodyShadow,chest,fall>.5 and math.max(0,chest.y-.06) or .16)
end
local function settleOutside(actor)
 local minimum=BootContact.height(actor.n,actor.rigidClip)
 actor.n.y=actor.n.y+outsideGround+outsideClearance-minimum
 dressing.placeContact(actor.outsideShadow,actor.n.position,outsideClearance,outsideGround+.006)
end

function S.new(stage)
 local self={root=D.Node3D(),men={},arrows={},clock=0}
 stage.root:addChild(self.root)
 for pair,mark in ipairs(meleeMarks) do
  local x=mark[1]
  for side=1,2 do
   local z=side==1 and mark[2] or (pair<=5 and -6.90 or -8.80)
   local kind=side==1 and (pair%3==0 and 2 or 3) or 5
   local dressed=side==1 and stage.siegeDressing~=nil
   local n=Rigid.model(self.root,dressed and "siege-guard-"..kind or "unit"..kind)
   n.scale=V(.63,.63,.63)
   local hilt
   if kind==3 then
    hilt=D.Node3D();n:addChild(hilt);hilt.position=V(.34,.68,.08)
    local blade=assert(D.Model3D("memory_props/stage-blade.glb"));hilt:addChild(blade)
   end
   local actor={n=n,hilt=hilt,kind=kind,x=x+(side-1)*.36,z=z,side=side,phase=pair*.71+side*1.4,pair=pair}
   if dressed then
    actor.footContacts={{},{}}
    actor.footShadows={dressing.contact(self.root,.23,.29),dressing.contact(self.root,.23,.29)}
    actor.bodyShadow=dressing.contact(self.root,.39,.48)
   elseif stage.siegeDressing and side==2 then
    actor.outsideShadow=dressing.contact(self.root,.41,.30)
   end
   self.men[#self.men+1]=actor
  end
 end
 -- Four volleys aimed from outside toward the fortified entrance and its courtyard.
 local heroX,heroZ=89.8,0.18
 for i=1,64 do
  local n=assert(D.Model3D("fx/arrow.glb"))
  local yawPivot
  if i==strikeArrow then
   -- Dora's combined Euler rotation does not preserve pitch along the yawed shaft.
   yawPivot=D.Node3D();self.root:addChild(yawPivot)
  end
  local parent=yawPivot or self.root
  parent:addChild(n);n.visible=false;n.scale=arrowMotion.scale
  local isFire=(i%4==0)
  local spark=stage:part(self.root,0,0,0,isFire and .075 or .055,isFire and .075 or .055,isFire and .15 or .055,isFire and 0xd85a32 or 0xc9b084)
  spark.visible=false
  local band=(i-1)//16;local j=(i-1)%16
  local fan=(j-7.5)/7.5
  local x0=heroX+fan*7.8+math.sin(i*1.9)*.65
  local z0=-13.8-(band%2)*1.8-(j%3)*.85
  local tight=(i%5~=0)
  local spreadX=tight and (fan*1.85+math.cos(i*2.3)*.42) or (fan*4.2+math.sin(i*1.7)*.55)
  local spreadZ=tight and ((j%4-1.5)*.62+band*.18) or ((j%4-1.2)*1.15+band*.35)
  local x1=heroX+spreadX
  local z1=heroZ+spreadZ
  local peak=tight and (3.9+(j%4)*.45) or (4.8+(j%5)*.52)
  local delay=.39*band+.021*(j%6)+.012*(i%3)
  self.arrows[i]={
   n=n,yawPivot=yawPivot,spark=spark,isFire=isFire,
   x0=x0,z0=z0,x1=x1,z1=z1,peak=peak,delay=delay
  }
 end
 arrowMotion.prepare(self.arrows,heroX,heroZ)
 return self
end
function S.place(self,shot,duration,hero)
 if shot==1 then
  self.strike=nil
  for _,m in ipairs(self.men) do Rigid.reset(m) end
 end
 if hero and (shot==2 or shot==3 and not self.strike) then
  local hitAt=self.clock+(shot==2 and duration or 0)+.4
  local contact,direction=hero:prologueStrikeMark()
  local spear=self.arrows[strikeArrow]
  self.strike=arrowMotion.armStrike(spear,contact,direction,hitAt)
  spear.n.visible=false
 end
 self.hero=hero
end
function S.sample(self,dt,shot,u,sound)
 self.root.visible=shot<=6;if shot>6 then return end
 if shot==5 then
  if not self.reverseStart then self.reverseStart=self.clock end
  self.clock=self.reverseStart-2.35*math.min(1,u/.80)^1.35
 elseif shot~=6 then self.clock=self.clock+dt end
 local t=self.clock
 if sound and shot<4 then
  local volley=math.floor(t/.64)
  if self.volley~=volley then self.volley=volley;sound("SFX_ARROW_RELEASE") end
  local clash=math.floor((t+.32)/1.18)
  if self.clash~=clash then self.clash=clash;sound(clash%2==0 and "SFX_SHIELD_HIT" or "SFX_METAL_CLASH") end
 end
 for _,m in ipairs(self.men) do
  local beat=t*3.5+m.phase;local side=m.side==1 and 1 or -1
  local jab=math.max(0,math.sin(beat))^3
  local fall=m.pair%4==0 and m.side==1 and math.min(1,math.max(0,(t-2.4-m.pair*.22)*2)) or 0
  local rootY=(m.footShadows or m.outsideShadow) and 0 or .06+.065*math.abs(math.sin(beat))-.02*fall
  local x,z=m.x+.12*math.sin(beat*.65),m.z+side*(.78-.28*jab+.25*math.cos(.8*t+m.phase))
  Rigid.update(m,m.n,dt,x,z,fall>0 and "Fall" or nil,.63)
  m.n.position=V(x,rootY,z)
  local guard=m.kind==3 and math.max(0,-math.sin(beat)) or 0
  m.n.angleY=(m.side==1 and 180 or 0)+14*math.sin(beat)+26*guard
  m.n.angleX=(m.kind==3 and -9 or -33)*jab+fall*78;m.n.angleZ=6*math.cos(beat)+fall*14
  if m.footShadows then settle(m,fall)
  elseif m.outsideShadow then settleOutside(m) end
  if m.hilt then m.hilt.angleX=38+88*jab;m.hilt.angleZ=30-76*jab end
 end
 for id,a in ipairs(self.arrows) do
  if id==strikeArrow and self.strike then
   local cue=arrowMotion.sampleStrike(a,self.strike,t,shot,self.hero)
   if cue and sound then sound(cue) end
  else
   arrowMotion.sample(a,t)
  end
 end
end
return S
