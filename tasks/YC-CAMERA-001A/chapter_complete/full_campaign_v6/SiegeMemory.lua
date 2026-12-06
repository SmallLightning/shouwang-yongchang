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
local heroHitSpecs={
 -- {hitDelay, x0Off, y0, z0, peak, standOff{x,y,z}, fallOff{x,y,z}}
 {.56, -2.10, 2.7, -13.2, 1.95, { .11, .62, -.07}, { .14, .21, .26}},
 {.73,  1.85, 3.0, -13.8, 2.15, {-.10, .57, -.08}, {-.12, .19, .18}},
 {.90, -0.75, 2.6, -12.8, 1.85, { .04, .48, -.07}, { .06, .17, .08}},
 {1.07,  2.45, 3.2, -14.2, 2.25, {-.14, .64, -.05}, {-.16, .22, .32}},
 {1.24, -2.55, 2.8, -13.5, 2.05, { .15, .52, -.06}, { .16, .18, .12}},
 {1.41, 0.95, 3.1, -14.0, 2.20, {-.05, .42, -.04}, {-.07, .14, -.04}},
}
local heroArrowFlight=.68
local deathAt,deathSpeed=1.69,1.65
local beats={{.78,1.79},{.48,1.42},{.19,.41}}
local function ease(x)
 x=math.max(0,math.min(1,x));return x*x*(3-2*x)
end

function S.action(shot,elapsed)
 if shot==3 then
  if elapsed>=deathAt then return "Death",nil,deathSpeed end
  for i=#heroHitSpecs,1,-1 do
   if elapsed>=heroHitSpecs[i][1] then return "Hit",i,2.8 end
  end
  return "Block"
 end
 for i,beat in ipairs(beats[shot]) do
  if elapsed>=beat-.22 and elapsed<beat+.25 then
   return "Attack01",nil,2.8,i==1 and "slash_1" or "slash_2"
  end
 end
 return "Block",nil,nil,"idle_sword"
end

function S.recoil(elapsed)
 local x,z,pitch,roll=0,0,0,0
 for i,spec in ipairs(heroHitSpecs) do
  local age=elapsed-spec[1]
  if age>=0 and age<.26 then
   local w=(1-ease(age/.26))*math.min(1,age/.034)
   local side=i%2==0 and 1 or -1
   x=x+side*.033*w;z=z+.103*w;pitch=pitch+16*w;roll=roll+side*7*w
  end
 end
 return x,z,pitch,roll
end

local function flight(a,f,x,y,z)
 local dx,dy,dz=x-a.x0,y-a.y0,z-a.z0
 return a.x0+f*dx,a.y0+f*dy+a.peak*4*f*(1-f),a.z0+f*dz,dx,dy+a.peak*4*(1-2*f),dz
end
local function aimPivot(a,x,y,z,dx,dy,dz)
 a.yawPivot.position=V(x,y,z)
 a.yawPivot.angleY=math.deg(math.atan(dx,dz))
 a.n.angleX=math.deg(-math.atan(dy,math.sqrt(dx*dx+dz*dz)))
end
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
   local cat=require("BattleCatalogModels")
   local catKey=side==1 and (kind==2 and "spear" or "shield") or "raider"
   local n,catBody=cat.actor(self.root,catKey)
   local hilt
   if n and catBody then
    catBody:play("Idle",true)
   else
    n=Rigid.model(self.root,dressed and "siege-guard-"..kind or "unit"..kind)
    n.scale=V(.63,.63,.63)
    if kind==3 then
     hilt=D.Node3D();n:addChild(hilt);hilt.position=V(.34,.68,.08)
     local blade=assert(D.Model3D("memory_props/stage-blade.glb"));hilt:addChild(blade)
    end
   end
   local actor={n=n,catalogBody=catBody,hilt=hilt,kind=kind,x=x+(side-1)*.36,z=z,side=side,phase=pair*.71+side*1.4,pair=pair}
   if dressed and not catBody then
    actor.footContacts={{},{}}
    actor.footShadows={dressing.contact(self.root,.23,.29),dressing.contact(self.root,.23,.29)}
    actor.bodyShadow=dressing.contact(self.root,.39,.48)
   elseif stage.siegeDressing and side==2 and not catBody then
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
 -- Dedicated multi-arrow volley that flies directly into Gu Suchuan and stays embedded in his body.
 self.heroArrows={}
 for idx,spec in ipairs(heroHitSpecs) do
  local yawPivot=D.Node3D();self.root:addChild(yawPivot)
  local n=assert(D.Model3D("fx/arrow.glb"))
  yawPivot:addChild(n);n.visible=false;n.scale=V(.42,.42,.50)
  local spark=stage:part(self.root,0,0,0,.075,.075,.075,idx%2==0 and 0xd85a32 or 0xdfbc8b)
  spark.visible=false
  self.heroArrows[idx]={
   n=n,yawPivot=yawPivot,spark=spark,
   delay=spec[1],x0=heroX+spec[2],y0=spec[3],z0=spec[4],peak=spec[5],
   sx=heroX+spec[6][1],sy=spec[6][2],sz=heroZ+spec[6][3],
   fx=heroX+spec[7][1],fy=spec[7][2],fz=heroZ+spec[7][3],
   sounded=false,
  }
 end
 self.parries={}
 for i=1,2 do
  local pivot=D.Node3D();self.root:addChild(pivot)
  local n=assert(D.Model3D("fx/arrow.glb"));pivot:addChild(n)
  n.visible=false;n.scale=V(.42,.42,.50)
  local spark=stage:part(self.root,0,0,0,.10,.10,.12,0xeed390);spark.visible=false
  self.parries[i]={n=n,yawPivot=pivot,spark=spark,x0=heroX+(i==1 and -1.6 or 1.1),
   y0=2.4,z0=-10.1,peak=1.24,x=heroX+(i==1 and .27 or -.22),y=.83,z=heroZ-.35}
 end
 return self
end
function S.place(self,shot,duration,hero)
 if shot==1 then
  self.strike=nil
  self.heroShot3At=nil
  self.reverseStart=nil;self.hitCount=0;self.parryCount=0
  for _,ha in ipairs(self.heroArrows) do ha.sounded=false;ha.n.visible=false;ha.spark.visible=false end
  for _,m in ipairs(self.men) do Rigid.reset(m) end
 end
 for _,a in ipairs(self.parries) do a.sounded=false;a.n.visible=false;a.spark.visible=false end
 if shot==6 then
  for _,arrows in ipairs({self.arrows,self.heroArrows}) do
   for _,a in ipairs(arrows) do a.n.visible=false;a.spark.visible=false end
  end
 end
 self.shotStart=self.clock
 if hero and (shot==2 or shot==3) then
  self.heroShot3At=self.clock+(shot==2 and duration or 0)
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
 if beats[shot] then
  for i,a in ipairs(self.parries) do
   local age=t-self.shotStart-beats[shot][i]
   a.n.visible=age>=-.40 and age<.32
   a.spark.visible=age>=0 and age<.14
   if age<0 and a.n.visible then
    aimPivot(a,flight(a,1+age/.40,a.x,a.y,a.z))
   elseif a.n.visible then
    local side=i==1 and 1 or -1
    aimPivot(a,a.x+side*age*4.1,a.y+1.7*age-3.4*age^2,a.z-age*4.8,side*4.1,1.7-6.8*age,-4.8)
   end
   if a.spark.visible then a.spark.position=V(a.x,a.y,a.z);a.spark.angleZ=age*360 end
   if age>=0 and not a.sounded then
    a.sounded=true;self.parryCount=self.parryCount+1
    if sound then sound("SFX_SWORD_PARRY") end
   end
  end
 end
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
  local rootY=m.catalogBody and (m.side==1 and guardGround or outsideGround) or (m.footShadows or m.outsideShadow) and 0 or .06+.065*math.abs(math.sin(beat))-.02*fall
  local x,z=m.x+.12*math.sin(beat*.65),m.z+side*(.78-.28*jab+.25*math.cos(.8*t+m.phase))
  if not m.catalogBody then Rigid.update(m,m.n,dt,x,z,fall>0 and "Fall" or nil,.63) end
  m.n.position=V(x,rootY,z)
  local guard=m.kind==3 and math.max(0,-math.sin(beat)) or 0
  m.n.angleY=(m.side==1 and 180 or 0)+14*math.sin(beat)+26*guard
  m.n.angleX=(m.kind==3 and -9 or -33)*jab+fall*78;m.n.angleZ=6*math.cos(beat)+fall*14
  if m.footShadows then settle(m,fall)
  elseif m.outsideShadow then settleOutside(m) end
  if m.hilt then m.hilt.angleX=38+88*jab;m.hilt.angleZ=30-76*jab end
 end
 for _,a in ipairs(self.arrows) do
  if shot==6 then a.n.visible=false;a.spark.visible=false
  else arrowMotion.sample(a,t) end
 end
 if self.heroShot3At then
  local age=t-self.heroShot3At
  local fallU=ease((age-deathAt)*deathSpeed/(43/30))
  local impactX,impactZ,pitch,roll=S.recoil(age)
  local totalArrows=#self.heroArrows
  for idx,ha in ipairs(self.heroArrows) do
   if shot==6 then
    ha.n.visible=false;ha.spark.visible=false
   elseif shot==5 then
    ha.spark.visible=false
    local revIdx=totalArrows-idx
    local startU=.04+revIdx*.055
    local durU=.40
    if u>=startU+durU then
     ha.n.visible=false
    elseif u<=startU then
     local dx,dz=ha.fx-ha.x0,ha.fz-ha.z0
     local impDy=(ha.fy-ha.y0)-ha.peak*4
     local len=math.sqrt(dx*dx+impDy*impDy+dz*dz)
     local nx,ny,nz=dx/len,impDy/len,dz/len
     ha.n.visible=true
     aimPivot(ha,ha.fx+nx*.04,ha.fy+ny*.04,ha.fz+nz*.04,nx,ny-.42,nz)
    else
     local phase=(u-startU)/durU
     ha.n.visible=true
     if phase<.22 then
      local f=ease(phase/.22)
      local dx,dz=ha.sx-ha.x0,ha.sz-ha.z0
      local dy=ha.sy-ha.y0-ha.peak*4
      local len=math.sqrt(dx*dx+dy*dy+dz*dz)
      local inset=.04*(1-f)
      aimPivot(ha,ha.fx+(ha.sx-ha.fx)*f+dx/len*inset,
       ha.fy+(ha.sy-ha.fy)*f+dy/len*inset,ha.fz+(ha.sz-ha.fz)*f+dz/len*inset,
       dx,dy-(1-f)*.42*len,dz)
     else
      aimPivot(ha,flight(ha,1-(phase-.22)/.78,ha.sx,ha.sy,ha.sz))
     end
    end
   else
    local hitAt=self.heroShot3At+ha.delay
    local launch=hitAt-heroArrowFlight
    if t<launch then
     ha.n.visible=false;ha.spark.visible=false
    elseif t<hitAt then
     ha.n.visible=true;ha.spark.visible=false
     aimPivot(ha,flight(ha,(t-launch)/heroArrowFlight,ha.sx,ha.sy,ha.sz))
    else
     if not ha.sounded then
      ha.sounded=true;self.hitCount=self.hitCount+1
      if sound then sound("SFX_ARROW_TARGET") end
     end
     local dx,dz=ha.sx-ha.x0,ha.sz-ha.z0
     local impDy=(ha.sy-ha.y0)-ha.peak*4
     local len=math.sqrt(dx*dx+impDy*impDy+dz*dz)
     local nx,ny,nz=dx/len,impDy/len,dz/len
     -- Interpolate embedded arrow anchor smoothly from standing torso down to fallen body pose.
     local lift=ha.sy*.74*(1-fallU)
     local px=ha.sx+(ha.fx-ha.sx)*fallU+nx*.04+impactX-lift*math.sin(math.rad(roll))
     local py=ha.sy+(ha.fy-ha.sy)*fallU+ny*.04
     local pz=ha.sz+(ha.fz-ha.sz)*fallU+nz*.04+impactZ+lift*math.sin(math.rad(pitch))
     -- Slightly steepen pitch as Gu Suchuan falls onto the ground so shafts bristle clearly upward.
     local pdy=ny-.42*fallU
     ha.n.visible=true
     aimPivot(ha,px,py,pz,nx,pdy,nz)
     local hitAge=t-hitAt
     if hitAge>=0 and hitAge<.14 then
      ha.spark.visible=true
      ha.spark.position=V(px-nx*.08,py-ny*.08,pz-nz*.08)
     else
      ha.spark.visible=false
     end
    end
   end
  end
 end
end
return S
