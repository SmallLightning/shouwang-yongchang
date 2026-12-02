-- A staged future memory. Sampling a single clock lets the entire volley reverse together.
local D=require("Dora")
local V=D.Vec3
local S={}
function S.new(stage)
 local self={root=D.Node3D(),men={},arrows={},clock=0};stage.root:addChild(self.root)
 for pair=1,9 do
  local column=(pair-1)%5;local row=(pair-1)//5
  local x=86.0+column*2.03+row*.44;local z=-2.9+row*3.15+.35*math.sin(pair*1.3)
  for side=1,2 do
   local kind=side==1 and (pair%3==0 and 2 or 3) or 5
   local n=assert(D.Model3D("battle/models/unit"..kind..".glb"));self.root:addChild(n);n.scale=V(.63,.63,.63)
   local hilt
   if kind==3 then
    hilt=D.Node3D();n:addChild(hilt);hilt.position=V(.34,.68,.08)
    local blade=assert(D.Model3D("memory_props/stage-blade.glb"));hilt:addChild(blade)
   end
   self.men[#self.men+1]={n=n,hilt=hilt,kind=kind,x=x+(side-1)*.36,z=z,side=side,phase=pair*.71+side*1.4,pair=pair}
  end
 end
 for i=1,24 do
  local n=assert(D.Model3D("fx/arrow.glb"));self.root:addChild(n);n.scale=V(1.12,1.12,1.38)
  local spark=stage:part(self.root,0,0,0,.066,.071,.066,0xd2ae79)
  self.arrows[i]={n=n,spark=spark}
 end
 return self
end
function S.sample(self,dt,shot,u,sound)
 self.root.visible=shot<=6;if shot>6 then return end
 if shot==5 then
  if not self.reverseStart then self.reverseStart=self.clock end
  self.clock=self.reverseStart-2.25*math.min(1,u/.80)^1.35
 elseif shot~=6 then self.clock=self.clock+dt end
 local t=self.clock
 if sound and shot<4 then
  local volley=math.floor(t/.83)
  if self.volley~=volley then self.volley=volley;sound("SFX_ARROW_RELEASE") end
  local clash=math.floor((t+.38)/1.27)
  if self.clash~=clash then self.clash=clash;sound(clash%2==0 and "SFX_SHIELD_HIT" or "SFX_METAL_CLASH") end
 end
 for _,m in ipairs(self.men) do
  local beat=t*3.5+m.phase;local side=m.side==1 and 1 or -1
  local jab=math.max(0,math.sin(beat))^3
  local fall=m.pair%4==0 and m.side==2 and math.min(1,math.max(0,(t-2.5-m.pair*.24)*2)) or 0
  m.n.position=V(m.x+.12*math.sin(beat*.65),.06+.065*math.abs(math.sin(beat))-.02*fall,m.z+side*(.78-.28*jab+.25*math.cos(.8*t+m.phase)))
  local guard=m.kind==3 and math.max(0,-math.sin(beat)) or 0
  m.n.angleY=(m.side==1 and 180 or 0)+14*math.sin(beat)+26*guard
  m.n.angleX=(m.kind==3 and -9 or -33)*jab+fall*78;m.n.angleZ=6*math.cos(beat)+fall*14
  if m.hilt then m.hilt.angleX=38+88*jab;m.hilt.angleZ=30-76*jab end
 end
 for i,a in ipairs(self.arrows) do
  local band=(i-1)//12;local j=(i-1)%12
  local p=(t+.82*band+.017*(j%4))%1.66
  local u=math.min(1,p/1.14)
  local x=85.5+j*.83+math.sin(j)*.23
  local z=-5.6+u*(7+(j%3)*.8)
  a.n.position=V(x+.58*u,.19+2.8*(1-u)+5.8*u*(1-u),z)
  a.n.angleX=math.deg(-math.atan((-2.8+5.8*(1-2*u))/(7+(j%3)*.8)));a.n.angleY=4
  a.n.visible=p<1.53
  a.spark.visible=p>1.14 and p<1.35
  if a.spark.visible then local v=(p-1.14)/.21;a.spark.position=V(x+.58+v*.23,.12+.88*v*(1-v),z) end
 end
end
return S
