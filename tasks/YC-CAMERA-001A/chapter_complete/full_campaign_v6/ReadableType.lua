-- Reserve the actual ImGui layout box, then paint the glyphs at framebuffer scale.
local D=require("Dora")
local UI=require("ImGui")
local T={};local state
function T.begin(s) state=s;s.inkText={};s.inlineIcons={} end
function T.icon(id,size,tint,cooldown)
 UI.Dummy(D.Vec2(size,size))
 local a=UI.GetItemRectMin()
 local icons=state.inlineIcons
 icons[#icons+1]={id=id,x=a.x,y=a.y,size=size,tint=tint,cooldown=cooldown}
end
local function paint(value,rgb,wrap,heading)
 local text=tostring(value)
 local k=math.min(D.App.visualSize.width/1920,D.App.visualSize.height/1080)
 local big=state.titleConfirm or state.overlay=="pause"
 local px=(heading and (big and 38 or 32) or (big and 34 or 27))*math.max(.75,k)
 local avail=math.max(12,UI.GetContentRegionAvail().x-2)
 local lines={};local content,width,maxWidth="",0,0
 local function flush() lines[#lines+1]=content;maxWidth=math.max(maxWidth,width);content="";width=0 end
 for _,cp in utf8.codes(text) do
  local advance=px*(cp<128 and .53 or 1)
  if cp==10 then flush()
  else
   if wrap and width>0 and width+advance>avail then flush() end
   content=content..utf8.char(cp);width=width+advance
  end
 end
 flush()
 local w=math.max(1,math.min(avail,maxWidth+2));local h=px*1.23*#lines
 UI.Dummy(D.Vec2(w,h))
 if UI.IsItemVisible() then
  local a=UI.GetItemRectMin()
  for j,line in ipairs(lines) do
   state.inkText[#state.inkText+1]={x=a.x/k,y=1080-(a.y+(j-.5)*px*1.23)/k,
    px=px/k,w=w/k,text=line,color=rgb or (state.overlay=="codex" and 0xff2e2924 or 0xfff1eee4)}
  end
 end
end
function T.text(x) paint(x,nil,false,false) end
function T.wrap(x) paint(x,nil,true,false) end
function T.color(color,x) paint(x,color,true,true) end
return T
