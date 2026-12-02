local D=require("Dora")
local M={};M.__index=M
local pixels=256
local clear=D.Color(0)
function M.new()
 local self=setmetatable({slots={},counts={},live=0,ended=0,dropped=0,clock=D.Scheduler()},M)
 self.driver=D.Node();D.Director.ui:addChild(self.driver,-1000)
 self.pool=D.Node();self.driver:addChild(self.pool);self.pool:removeFromParent(false)
 self.driver:schedule(function(dt)
  if self.live>0 then
   -- A running EffekNode enables Dora's full-world post-process path. Advance its
   -- end notifications here, then take it off the scene before the world is drawn.
   self.driver:addChild(self.pool);self.clock:update(dt);self.pool:removeFromParent(false)
   for _,slot in ipairs(self.slots) do
    if slot.handle then slot.target:renderWithClear(slot.node,clear) end
   end
  end
  return false
 end)
 return self
end
function M:play(id,x,y,z,minor)
 if self.live>=(minor and 5 or 10) then self.dropped=self.dropped+1;return end
 local slot
 for _,s in ipairs(self.slots) do if not s.handle then slot=s;break end end
 if not slot then
  local node=D.EffekNode();node.scheduler=self.clock;self.pool:addChild(node)
  node.position=D.Vec2(128,128);node.scaleX=64;node.scaleY=64
  local target=D.RenderTarget(pixels,pixels);local sprite=D.Sprite(target.texture)
  local surface=D.Surface3D(sprite,D.Size(4,4),D.Size(pixels,pixels));surface.billboard="Screen"
  D.Director.entry:addChild(surface);slot={node=node,surface=surface,target=target};self.slots[#self.slots+1]=slot
  node:onEffekEnd(function(h)
   if slot.handle==h then slot.handle=nil;slot.surface.visible=false;self.live=self.live-1;self.ended=self.ended+1 end
  end)
 end
 slot.surface.visible=true;slot.surface.position=D.Vec3(x,y,z)
 local h=slot.node:play(id=="jade_converge" and "effects/jade_converge.efk" or ("effects/fx_"..id..".efk"),D.Vec2.zero,0)
 if h<0 then slot.surface.visible=false;return nil end
 slot.handle=h;self.live=self.live+1;self.counts[id]=(self.counts[id] or 0)+1;return h
end
function M:clear()
 for _,slot in ipairs(self.slots) do if slot.handle then slot.node:stop(slot.handle) end end
end
function M:close()
 self:clear();self.driver:removeFromParent()
 for _,slot in ipairs(self.slots) do slot.surface:removeFromParent();slot.node:removeFromParent() end
 self.slots={};self.live=0
end
return M