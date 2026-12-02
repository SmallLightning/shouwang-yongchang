local D=require("Dora")
local M={};M.__index=M
local pixels=384
local clear=D.Color(0)
local scales={combo_heavy=1.48,boss_break=1.72,rally_horn=1.60,perfect_dodge=1.30,oil_fire=1.38}
function M.new()
 local self=setmetatable({slots={},counts={},live=0,ended=0,dropped=0,clock=D.Scheduler()},M)
 self.vfx3d=require("Vfx3D").new()
 self.driver=D.Node();D.Director.ui:addChild(self.driver,-1000)
 self.pool=D.Node();self.driver:addChild(self.pool);self.pool:removeFromParent(false)
 self.driver:schedule(function(dt)
  if self.vfx3d then self.vfx3d:update(dt) end
  if self.live>0 then
   -- A running EffekNode enables Dora's full-world post-process path. Advance its
   -- end notifications here, then take it off the scene before the world is drawn.
   self.driver:addChild(self.pool);self.clock:update(dt);self.pool:removeFromParent(false)
   for _,slot in ipairs(self.slots) do
    if slot.handle then
     slot.target:renderWithClear(slot.node,clear)
     if slot.screen and slot.screen.visible then
      local view=D.View.size
      for i,sprite in ipairs(slot.edges) do
       sprite.position=D.Vec2((i%2==0 and .49 or -.49)*view.width,(i<=2 and -.48 or .48)*view.height)
       local size=math.min(view.height,900)*.21
       sprite.scaleX=(i%2==0 and -1 or 1)*size/pixels
       sprite.scaleY=(i<=2 and 1 or -1)*size/pixels
      end
     end
    end
   end
  end
  return false
 end)
 return self
end
local PURE_3D={slash=true,whirlwind=true,hit_slash=true,hit_heavy=true,combo_heavy=true,boss_break=true,perfect_dodge=true,rally_horn=true,rally_flame=true}
function M:play(id,x,y,z,minor,yaw,chain)
 if self.vfx3d then self.vfx3d:play(id,x,y,z,minor,yaw,chain) end
 if PURE_3D[id] or minor=="prologue_jade" or minor=="prologue_rewind" then
  self.counts[id]=(self.counts[id] or 0)+1
  return 0
 end
 if self.live>=(minor and 5 or 10) then self.dropped=self.dropped+1;return end
 local slot
 for _,s in ipairs(self.slots) do if not s.handle then slot=s;break end end
 if not slot then
  local node=D.EffekNode();node.scheduler=self.clock;self.pool:addChild(node)
  node.position=D.Vec2(pixels*.5,pixels*.5);node.scaleX=pixels*.25;node.scaleY=pixels*.25
  local target=D.RenderTarget(pixels,pixels);local sprite=D.Sprite(target.texture)
  local surface=D.Surface3D(sprite,D.Size(4,4),D.Size(pixels,pixels));surface.billboard="Screen"
  D.Director.entry:addChild(surface);slot={node=node,surface=surface,target=target};self.slots[#self.slots+1]=slot
  node:onEffekEnd(function(h)
   if slot.handle==h then
    slot.handle=nil;slot.surface.visible=false
    if slot.screen then slot.screen.visible=false end
    self.live=self.live-1;self.ended=self.ended+1
   end
  end)
 end
 slot.surface.visible=true;slot.surface.position=D.Vec3(x,y,z)
 local fire=id=="rally_flame"
 local sc=scales[id] or (fire and 1.18 or 1)
 slot.surface.scale=D.Vec3(sc,sc,sc)
 local effect=(id=="jade_converge" or fire) and ("effects/"..id..".efk") or ("effects/fx_"..id..".efk")
 local h=slot.node:play(effect,D.Vec2.zero,0)
 if h>=0 and fire then
  if not slot.screen then
   slot.screen=D.Node();self.driver:addChild(slot.screen)
   slot.edges={}
   for j=1,4 do
    local sprite=D.Sprite(slot.target.texture);slot.screen:addChild(sprite)
    sprite.opacity=.61;slot.edges[j]=sprite
   end
  end
  slot.screen.visible=true
 end
 if h<0 then slot.surface.visible=false;return nil end
 slot.handle=h;self.live=self.live+1;self.counts[id]=(self.counts[id] or 0)+1;return h
end
function M:move3D(id,x,y,z)
 if self.vfx3d then self.vfx3d:moveActive(id,x,y,z) end
end
function M:clear()
 if self.vfx3d then self.vfx3d:clear() end
 for _,slot in ipairs(self.slots) do if slot.handle then slot.node:stop(slot.handle) end end
end
function M:close()
 self:clear();if self.vfx3d then self.vfx3d:close();self.vfx3d=nil end;self.driver:removeFromParent()
 for _,slot in ipairs(self.slots) do slot.surface:removeFromParent();slot.node:removeFromParent() end
 self.slots={};self.live=0
end
return M