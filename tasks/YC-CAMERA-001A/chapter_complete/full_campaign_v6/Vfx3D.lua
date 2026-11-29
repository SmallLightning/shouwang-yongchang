-- True 3D Volumetric Water-Ink VFX Manager (Pure Black-and-White 水墨留白 + Prologue Jade)
local D=require("Dora")
local V=D.Vec3
local M={};M.__index=M

local MODELS={
 slash="v6models/vfx3d_slash_arc.glb",
 combo_heavy="v6models/vfx3d_slash_arc.glb",
 perfect_dodge="v6models/vfx3d_slash_arc.glb",
 boss_break="v6models/vfx3d_whirlwind.glb",
 whirlwind="v6models/vfx3d_whirlwind.glb",
 hit_slash="v6models/vfx3d_hit_slash.glb",
 hit_heavy="v6models/vfx3d_hit_heavy.glb",
 jade_converge="v6models/vfx3d_jade_vortex.glb",
 rally_horn="v6models/vfx3d_rally_pillar.glb",
 rally_flame="v6models/vfx3d_rally_pillar.glb",
}

local TILT_BY_CHAIN={-22,25,-9,4}

function M.new()
 local self=setmetatable({pools={},active={}},M)
 self.root=D.Node3D()
 D.Director.entry:addChild(self.root)
 return self
end

function M:_acquire(modelPath)
 local pool=self.pools[modelPath]
 if not pool then pool={};self.pools[modelPath]=pool end
 for _,node in ipairs(pool) do
  if not node.visible then
   node.visible=true
   return node
  end
 end
 if #pool>=12 then return nil end
 if not D.Content:exist(modelPath) then return nil end
 local ok,node=pcall(D.Model3D,modelPath)
 if not ok or not node then return nil end
 self.root:addChild(node)
 pool[#pool+1]=node
 return node
end

function M:play(id,x,y,z,minor,yaw,chain)
 local path=MODELS[id]
 if not path then return end
 local node=self:_acquire(path)
 if not node then return end
 local yawDeg=yaw and math.deg(yaw) or 0
 local c=chain or 1
 local inst={node=node,id=id,x=x,y=y,z=z,age=0,yawDeg=yawDeg,chain=c,minor=minor}

 if id=="slash" or id=="combo_heavy" then
  local heavy=(id=="combo_heavy") or (c==4)
  inst.dur=heavy and .32 or .22
  inst.baseScale=heavy and 1.24 or .96
  inst.yOff=heavy and .22 or .18
  inst.tiltZ=TILT_BY_CHAIN[((c-1)%4)+1] or -22
  inst.tiltX=heavy and 6 or -5
  inst.sweep=(c%2==0) and -165 or 165
  inst.startYaw=yawDeg-(inst.sweep*.52)
 elseif id=="perfect_dodge" then
  inst.dur=.26
  inst.baseScale=.95
  inst.yOff=.16
  inst.tiltZ=14
  inst.tiltX=-6
  inst.sweep=210
  inst.startYaw=yawDeg-75
 elseif id=="hit_slash" then
  -- Minimalist 留白 razor-white flash line (0.16s, snappy & airy)
  inst.dur=.16
  inst.baseScale=.88
  inst.yOff=.15
  inst.tiltZ=((c%2==0) and 34 or -34)+((math.floor((x+z)*13)%19)-9)
  inst.tiltX=8
 elseif id=="hit_heavy" then
  -- Minimalist 留白 white water-ripple ring + diagonal ink cut
  inst.dur=.34
  inst.baseScale=1.02
  inst.yOff=.10
  inst.tiltZ=(c%2==0) and 22 or -22
  inst.spinSpeed=120
 elseif id=="boss_break" or id=="whirlwind" then
  inst.dur=.62
  inst.baseScale=1.18
  inst.yOff=-.55
  inst.spinSpeed=760
 elseif id=="jade_converge" then
  if minor=="prologue_jade" then
   -- Locked directly onto the jade pendant bone (worldAnchor "Jade")
   inst.dur=1.60
   inst.baseScale=.22
   inst.yOff=0
   inst.spinSpeed=180
  elseif minor=="prologue_rewind" then
   inst.dur=3.10
   inst.baseScale=.85
   inst.yOff=0
   inst.spinSpeed=230
  else
   inst.dur=1.40
   inst.baseScale=1.15
   inst.yOff=.10
   inst.spinSpeed=240
  end
 elseif id=="rally_horn" or id=="rally_flame" then
  inst.dur=.88
  inst.baseScale=1.18
  inst.yOff=-.55
  inst.spinSpeed=290
 end

 self.active[#self.active+1]=inst
 self:_apply(inst,0)
end

function M:moveActive(id,x,y,z)
 for _,inst in ipairs(self.active) do
  if inst.id==id then
   inst.x,inst.y,inst.z=x,y,z
  end
 end
end

function M:_apply(inst,u)
 local n=inst.node
 local id=inst.id
 if id=="slash" or id=="combo_heavy" or id=="perfect_dodge" then
  local easeOut=1-(1-u)^3
  local pop=u<.12 and (u/.12) or math.max(0,1-((u-.12)/.88)^1.85)
  local sc=inst.baseScale*(.62+.58*easeOut)*(.15+.85*pop)
  n.position=V(inst.x,inst.y+inst.yOff,inst.z)
  n.angleY=inst.startYaw+inst.sweep*easeOut
  n.angleZ=inst.tiltZ
  n.angleX=inst.tiltX
  n.scale=V(sc,sc*(.75+.35*pop),sc)
 elseif id=="hit_slash" then
  local easeOut=1-(1-u)^3
  local thin=math.max(0,1-u^1.6)
  local sx=inst.baseScale*(.35+1.15*easeOut)
  local syz=inst.baseScale*(.25+.95*thin)
  n.position=V(inst.x,inst.y+inst.yOff,inst.z)
  n.angleY=inst.yawDeg
  n.angleZ=inst.tiltZ
  n.angleX=inst.tiltX
  n.scale=V(sx,syz,syz)
 elseif id=="hit_heavy" then
  local easeOut=1-(1-u)^2.4
  local fade=u>.55 and math.max(0,1-(u-.55)/.45) or 1
  local sc=inst.baseScale*(.32+1.05*easeOut)*(.20+.80*fade)
  n.position=V(inst.x,inst.y+inst.yOff,inst.z)
  n.angleY=inst.yawDeg+inst.spinSpeed*inst.age
  n.angleZ=inst.tiltZ
  n.angleX=0
  n.scale=V(sc,sc*fade,sc)
 elseif id=="boss_break" or id=="whirlwind" then
  local grow=u<.22 and (u/.22)^.6 or 1
  local fade=u>.70 and math.max(0,1-(u-.70)/.30) or 1
  local sxz=inst.baseScale*(.38+.92*grow)*(.25+.75*fade)
  local sy=inst.baseScale*(.45+.75*grow)*fade
  n.position=V(inst.x,inst.y+inst.yOff+.22*u,inst.z)
  n.angleY=inst.yawDeg+inst.spinSpeed*inst.age
  n.angleX=0;n.angleZ=0
  n.scale=V(sxz,sy,sxz)
 elseif id=="jade_converge" then
  local fadeIn=math.min(1,u/.14)
  local fadeOut=u>.85 and math.max(0,1-(u-.85)/.15) or 1
  local contract=1.16-.70*(u^.85)
  local sc=inst.baseScale*contract*fadeIn*fadeOut
  n.position=V(inst.x,inst.y+inst.yOff,inst.z)
  n.angleY=inst.spinSpeed*inst.age
  n.angleX=18*math.sin(inst.age*3.1)
  n.angleZ=24*math.cos(inst.age*2.4)
  n.scale=V(sc,sc,sc)
 elseif id=="rally_horn" or id=="rally_flame" then
  local grow=math.min(1,u/.20)
  local fade=u>.70 and math.max(0,1-(u-.70)/.30) or 1
  local sxz=inst.baseScale*(.40+.85*grow)*(.40+.60*fade)
  local sy=inst.baseScale*(.35+1.00*grow)*fade
  n.position=V(inst.x,inst.y+inst.yOff+.30*u,inst.z)
  n.angleY=inst.spinSpeed*inst.age
  n.angleX=0;n.angleZ=0
  n.scale=V(sxz,sy,sxz)
 end
end

function M:update(dt)
 local i=1
 while i<=#self.active do
  local inst=self.active[i]
  inst.age=inst.age+dt
  local u=inst.age/inst.dur
  if u>=1 then
   inst.node.visible=false
   table.remove(self.active,i)
  else
   self:_apply(inst,u)
   i=i+1
  end
 end
end

function M:clear()
 for _,inst in ipairs(self.active) do inst.node.visible=false end
 self.active={}
end

function M:close()
 self:clear()
 if self.root then self.root:removeFromParent();self.root=nil end
 self.pools={}
end

return M
