-- Reserve measured glyph bounds in the ImGui window that owns focus and scrolling.
local D=require("Dora")
local UI=require("ImGui")
local Style=require("VoxelStyle")
local T={};local state

function T.begin(s)
 state=s;s.inkText={};s.inlineIcons={}
end

function T.icon(id,size,tint,cooldown)
 UI.Dummy(D.Vec2(size,size))
 if not UI.IsItemVisible() then return end
 local a=UI.GetItemRectMin()
 local v=state.view
 local icons=state.inlineIcons
 icons[#icons+1]={id=id,x=(a.x-v.x)/v.k,y=(a.y-v.y)/v.k,size=size/v.k,tint=tint,cooldown=cooldown}
end

local function paint(value,rgb,wrap,heading)
 local text=tostring(value)
 local v=state.view
 local size=heading and 32 or 27
 if state.titleConfirm or state.overlay=="pause" then size=heading and 34 or 28 end
 local avail=math.max(12,UI.GetContentRegionAvail().x/v.k-4)
 local lines=wrap and Style.lines(text,size,avail) or {Style.fit(text,size,avail)}
 local width=0
 for _,line in ipairs(lines) do width=math.max(width,Style.width(line,size)) end
 local leading=size*1.3
 UI.Dummy(D.Vec2((width+2)*v.k,leading*#lines*v.k))
 if not UI.IsItemVisible() then return end
 local a=UI.GetItemRectMin()
 local clip,window=UI.GetWindowPos(),UI.GetWindowSize()
 for j,line in ipairs(lines) do
  local top=a.y+(j-1)*leading*v.k
  if top>=clip.y and top+leading*v.k<=clip.y+window.y then
   local pos=(a.x-v.x)/v.k
   local y=1080-(top-v.y)/v.k-leading/2
   local color=rgb or (state.overlay=="codex" and Style.ink or Style.moon)
   state.inkText[#state.inkText+1]={x=pos,y=y,px=size,w=width+2,text=line,color=color}
  end
 end
end
function T.text(x,color) paint(x,color,false,false) end
function T.wrap(x,color) paint(x,color,true,false) end
function T.color(color,x) paint(x,color,true,true) end
return T
