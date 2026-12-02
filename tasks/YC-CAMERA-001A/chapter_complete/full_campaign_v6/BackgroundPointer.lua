-- Optional coordinate probe. The inactive SDL window receives button edges, while
-- Windows withholds the global cursor position. Clip against the current ImGui window.
local UI=require("ImGui")
local P={}
function P.sample(state,x,y,down)
 local p=state.backgroundPointer or {}
 state.backgroundPointer=p
 p.x,p.y=x,y
 p.pressed=down and not p.down
 p.released=not down and p.down
 p.down=down
 if p.pressed then p.owner=nil end
end
function P.hit(state,id,foregroundLayer)
 local p=state.backgroundPointer
 if not p or not p.x or not UI.IsItemVisible() or (state.guideBlocksPointer and not foregroundLayer) then return false end
 local a,b=UI.GetItemRectMin(),UI.GetItemRectMax()
 local pos,size=UI.GetWindowPos(),UI.GetWindowSize()
 local inside=p.x>=math.max(a.x,pos.x) and p.x<math.min(b.x,pos.x+size.x) and
  p.y>=math.max(a.y,pos.y) and p.y<math.min(b.y,pos.y+size.y)
 if p.pressed and inside then p.owner=id end
 if p.released and p.owner==id then
  p.owner=nil
  return inside
 end
 return false
end
return P
