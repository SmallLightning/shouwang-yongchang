-- V6 Prologue Siege Memory:
-- Enemy Wokou breach the fort gate (z=-2) and unleash a dense "万箭齐发" barrage
-- from outside the breached wall (z=-15..-10) converging directly onto the
-- protagonist (89.8, 0, 0.18) and the defenders holding the breach.
-- Driven by a single clock so shot 05 time-rewind reverses the entire storm cleanly.
local D=require("Dora")
local V=D.Vec3
local S={}
function S.new(stage)
 local self={root=D.Node3D(),men={},arrows={},clock=0}
 stage.root:addChild(self.root)
 -- 9 melee pairs fighting inside and through the breached gate
 for pair=1,9 do
  local column=(pair-1)%5;local row=(pair-1)//5
  local x=86.0+column*2.03+row*.44;local z=-2.6+row*3.05+.35*math.sin(pair*1.3)
  for side=1,2 do
   local kind=side==1 and (pair%3==0 and 2 or 3) or 5
   local n=assert(D.Model3D("battle/models/unit"..kind..".glb"))
   self.root:addChild(n);n.scale=V(.63,.63,.63)
   local hilt
   if kind==3 then
    hilt=D.Node3D();n:addChild(hilt);hilt.position=V(.34,.68,.08)
    local blade=assert(D.Model3D("memory_props/stage-blade.glb"));hilt:addChild(blade)
   end
   self.men[#self.men+1]={n=n,hilt=hilt,kind=kind,x=x+(side-1)*.36,z=z,side=side,phase=pair*.71+side*1.4,pair=pair}
  end
 end
 -- 64 enemy arrows in 4 dense volleys converging directly toward the protagonist (89.8, 0.18)
 local heroX,heroZ=89.8,0.18
 for i=1,64 do
  local n=assert(D.Model3D("fx/arrow.glb"))
  self.root:addChild(n);n.scale=V(1.16,1.16,1.50)
  local isFire=(i%4==0)
  local spark=stage:part(self.root,0,0,0,isFire and .075 or .055,isFire and .075 or .055,isFire and .15 or .055,isFire and 0xd85a32 or 0xc9b084)
  local band=(i-1)//16;local j=(i-1)%16
  -- Wide enemy archer fan outside the breached wall (z = -15.5 .. -10.5)
  local fan=(j-7.5)/7.5
  local x0=heroX+fan*7.8+math.sin(i*1.9)*.65
  local z0=-13.8-(band%2)*1.8-(j%3)*.85
  -- Tight deadly convergence directly onto & around the protagonist (89.8, 0.18)!
  -- First 60% tightly bracket the protagonist; outer 40% blanket the immediate breach around him
  local tight=(i%5~=0)
  local spreadX=tight and (fan*1.85+math.cos(i*2.3)*.42) or (fan*4.2+math.sin(i*1.7)*.55)
  local spreadZ=tight and ((j%4-1.5)*.62+band*.18) or ((j%4-1.2)*1.15+band*.35)
  local x1=heroX+spreadX
  local z1=heroZ+spreadZ
  -- High enough to clear the breached wall (y=3.6 at z=-2) yet diving steeply right at the hero
  local peak=tight and (3.9+(j%4)*.45) or (4.8+(j%5)*.52)
  local delay=.39*band+.021*(j%6)+.012*(i%3)
  self.arrows[i]={
   n=n,spark=spark,isFire=isFire,
   x0=x0,z0=z0,x1=x1,z1=z1,peak=peak,delay=delay
  }
 end
 return self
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
  m.n.position=V(m.x+.12*math.sin(beat*.65),.06+.065*math.abs(math.sin(beat))-.02*fall,m.z+side*(.78-.28*jab+.25*math.cos(.8*t+m.phase)))
  local guard=m.kind==3 and math.max(0,-math.sin(beat)) or 0
  m.n.angleY=(m.side==1 and 180 or 0)+14*math.sin(beat)+26*guard
  m.n.angleX=(m.kind==3 and -9 or -33)*jab+fall*78;m.n.angleZ=6*math.cos(beat)+fall*14
  if m.hilt then m.hilt.angleX=38+88*jab;m.hilt.angleZ=30-76*jab end
 end
 local cycle=1.60
 local flight=1.08
 for _,a in ipairs(self.arrows) do
  local p=(t+a.delay)%cycle
  if p<0 then p=p+cycle end
  local prog=math.min(1,p/flight)
  local dx=a.x1-a.x0;local dz=a.z1-a.z0
  local x=a.x0+dx*prog
  local z=a.z0+dz*prog
  local y=1.05*(1-prog)+0.12*prog+a.peak*4*prog*(1-prog)
  local dy=(-0.93)+a.peak*4*(1-2*prog)
  a.n.position=V(x,y,z)
  local horiz=math.max(.001,math.sqrt(dx*dx+dz*dz))
  a.n.angleX=math.deg(-math.atan(dy/horiz))
  a.n.angleY=math.deg(math.atan(dx,dz))
  a.n.visible=p<1.52
  if p<=flight and a.isFire then
   a.spark.visible=true
   a.spark.position=V(x,y,z)
  elseif p>flight and p<1.34 then
   a.spark.visible=true
   local v=(p-flight)/.26
   a.spark.position=V(a.x1+v*.16,.12+.68*v*(1-v),a.z1+v*.22)
  else
   a.spark.visible=false
  end
 end
end
return S
