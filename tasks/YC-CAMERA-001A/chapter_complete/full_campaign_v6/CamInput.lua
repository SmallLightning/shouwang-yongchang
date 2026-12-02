local I={};I.__index=I
function I.new(rig)
 return setmetatable({rig=rig,page="hud",focused=true,discard=false,awaitUp=false},I)
end
function I:setPage(page)
 if self.page~=page then self.page=page;self:flush() end
end
function I:flush() self.discard=true;self.awaitUp=true end
function I:focus(v) self.focused=v;self:flush() end
function I:settings(s,m,z,invert,auto)
 self.rig.sens=(math.max(10,math.min(100,s))/55)*(math.max(10,math.min(100,m))/50)
 self.rig.goal.dist=1.8+(100-math.max(0,math.min(100,z)))*.0625
 self.rig.invert=invert;self.rig.auto=auto
end
function I:ownsWorld()return self.focused and self.page=="hud" end
function I:consume(i)
 if not self:ownsWorld() or self.discard then self.discard=false;return 0,0,0,0,0 end
 if self.awaitUp and (i.lockedLook or not i.drag) then self.awaitUp=false end
 return i.drag and not self.awaitUp and i.dx or 0,i.drag and not self.awaitUp and i.dy or 0,i.wheel,i.right,i.forward
end
return I