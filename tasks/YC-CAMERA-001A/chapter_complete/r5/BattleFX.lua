local D=require("Dora")
local V=D.Vec3
local lengths={slash=.14,spark=.20,impact=.18,jade=.80}
local heights={slash=.70,spark=.69,impact=.68,jade=.12}
local FX={};FX.__index=FX
function FX.new(root)return setmetatable({root=root,pool={},serial=0,seen={}},FX)end
function FX:emit(kind,a)
 local pool=self.pool[kind] or {};self.pool[kind]=pool
 local slot
 for _,s in ipairs(pool) do if not s.node.visible then slot=s;break end end
 if not slot then
  if #pool>=8 then return end
  local n=assert(D.Model3D("fx/"..kind..".glb"));self.root:addChild(n)
  slot={node=n};pool[#pool+1]=slot
 end
 local yaw=a.yaw or 0;local forward=kind=="spark" and .40 or 0
 slot.x=a.x+math.sin(yaw)*forward;slot.z=a.z+math.cos(yaw)*forward
 slot.yaw=yaw;slot.t=0;slot.node.visible=true
 self.serial=self.serial+1;self.seen[kind]=self.serial
 if kind=="jade" then self.jadeTime=lengths.jade end
end
function FX:update(dt)
 self.jadeTime=math.max(0,(self.jadeTime or 0)-dt)
 for kind,pool in pairs(self.pool) do
  for _,s in ipairs(pool) do
   local n=s.node
   if n.visible then
    s.t=s.t+dt;local f=math.min(1,s.t/lengths[kind]);local k=.55+.65*f
    if kind=="jade" then k=.36+1.42*f elseif kind=="slash" then k=.96 end
    n.scale=V(k,k,k);n.angleY=math.deg(s.yaw)+(kind=="slash" and (f-.5)*80 or 0)
    n.position=V(s.x,heights[kind]+(kind=="jade" and .25 or .12)*f,s.z)
    n.opacity=1-f*f;n.visible=f<1
   end
  end
 end
end
return FX