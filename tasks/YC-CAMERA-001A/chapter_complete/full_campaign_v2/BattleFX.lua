local D=require("Dora")
local V=D.Vec3
local lengths={slash=.14,spark=.20,impact=.18,jade=.80}
lengths.heavy=.21;lengths.dodge=.35;lengths.trail=.14
local heights={slash=.70,spark=.69,impact=.68,jade=.12}
heights.heavy=.72;heights.dodge=.2;heights.trail=.08
local FX={};FX.__index=FX
function FX.new(root)return setmetatable({root=root,pool={},serial=0,seen={}},FX)end
function FX:emit(kind,a)
 local pool=self.pool[kind] or {};self.pool[kind]=pool
 local slot
 for _,s in ipairs(pool) do if not s.node.visible then slot=s;break end end
 if not slot then
  if #pool>=8 then return end
  local n=assert(D.Model3D(kind=="trail" and "v2models/step-trail.glb" or "fx/"..(({heavy="slash",dodge="jade"})[kind] or kind)..".glb"));self.root:addChild(n)
  slot={node=n};pool[#pool+1]=slot
 end
 local yaw=a.yaw or 0;local forward=kind=="spark" and .40 or 0
 if kind=="heavy" then slot.node:getMaterial(0).baseColor=D.Color(0xffdc7852) end
 slot.floor=a.footY or a.floorY or 0;slot.x=a.x+math.sin(yaw)*forward;slot.z=a.z+math.cos(yaw)*forward
 slot.yaw=yaw+(kind=="slash" and ((a.chain or 1)%2==0 and -.75 or .7) or 0);slot.t=0;slot.node.visible=true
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
    if kind=="heavy" then k=1.55 elseif kind=="trail" then k=.48 end;n.scale=V(k,k,k);n.angleY=math.deg(s.yaw)+(kind=="slash" and (f-.5)*80 or 0)
    n.position=V(s.x,(s.floor or 0)+heights[kind]+(kind=="jade" and .25 or .12)*f,s.z)
    local mat=n:getMaterial(0);mat.alphaMode=2;mat.baseColor=D.Color((math.floor((1-f*f)*232)<<24)|(kind=="heavy" and 0xff9560 or 0xffffff));n.visible=f<1
   end
  end
 end
end
return FX