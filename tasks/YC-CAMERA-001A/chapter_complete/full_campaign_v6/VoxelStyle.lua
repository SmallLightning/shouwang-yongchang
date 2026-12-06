local D=require("Dora")
local M={}
M.gameTitle=assert(D.Content:load("GameTitle.txt"),"GameTitle.txt"):match("^%s*(.-)%s*$")
M.font="sarasa-mono-sc-regular"
M.ink=0xff36271f
M.paper=0xffeee0c1
M.moon=0xfff7e9cf
M.gold=0xffdfbd8e
M.jade=0xffa5d0b8
M.quest={x=36,y=151,w=340,h=170,guideY=269}
M.dialogue={x=36,w=1848,bottom=24,bodyX=246,bodyW=1200,optionX=1492,optionY=937,optionW=374}

function M.viewport(size)
 local k=math.min(size.width/1920,size.height/1080)
 return {k=k,x=(size.width-1920*k)/2,y=(size.height-1080*k)/2}
end

function M.pos(view,x,y)
 return D.Vec2(view.x+x*view.k,view.y+y*view.k)
end

function M.rect(ink,x,y,w,h,color)
 if w<=0 or h<=0 then return end
 ink:drawPolygon({D.Vec2(x,y),D.Vec2(x+w,y),D.Vec2(x+w,y+h),D.Vec2(x,y+h)},D.Color(color))
end
local rect=M.rect

function M.plate(ink,x,y,w,h,color,lip,depth)
 local corner=math.min(5,w*.12,h*.12)
 depth=depth or 4
 rect(ink,x+corner,y,w-corner*2,h,color)
 rect(ink,x,y+corner,corner,h-2*corner,color)
 rect(ink,x+w-corner,y+corner,corner,h-2*corner,color)
 if lip then rect(ink,x+corner,y+h-2,w-corner*2,2,lip) end
 rect(ink,x+corner,y,w-corner*2,depth,0x70261a14)
end

function M.button(ink,x,y,w,h,style,hot,pressed)
 local chosen=style=="active"
 local jade=style=="jade"
 local thickness=pressed and 3 or 6
 local color=jade and (hot and 0xff41594d or 0xff34483f)
     or chosen and (hot and 0xffb05640 or 0xff944331)
     or hot and 0xff6d4e37 or 0xff513b2d
 M.plate(ink,x,y,w,h,color,hot and 0xffd0a371 or 0xffb18556,thickness)
 rect(ink,x+w-5,y+5,4,h-11,0x542a1d15)
 if w>=36 then rect(ink,x+5,y+h-7,w-11,1,0x68d5a068) end
end

function M.pocket(ink,x,y,w,h,selected,jade)
 M.plate(ink,x,y,w,h,selected and (jade and 0xff34483f or 0xff594434) or 0xff463429,
     0xff2a1f17,1)
 rect(ink,x+5,y+h-6,w-10,4,0xff2a2019)
 rect(ink,x+3,y+5,4,h-10,0xff302319)
 rect(ink,x+w-6,y+5,3,h-10,selected and (jade and 0xff75a58d or 0xffd4ab68) or 0xff866447)
 rect(ink,x+5,y+2,w-10,3,selected and (jade and 0xff83b598 or 0xffd4ab68) or 0xffa28058)
 if selected then
  local edge=jade and 0xffa5d0b8 or 0xffefc88b
  rect(ink,x+10,y+h-12,12,2,edge)
  rect(ink,x+10,y+h-22,2,10,edge)
 end
end

function M.segments(ink,x,y,w,amount,color)
 local gap=2
 local cell=(w-9*gap)/10
 amount=math.min(1,math.max(0,amount))*10
 for i=0,9 do
  local left=x+i*(cell+gap)
  rect(ink,left,y,cell,6,0xff78604b)
  local f=math.min(1,math.max(0,amount-i))
  if f>0 then rect(ink,left,y,cell*f,6,color) end
 end
end

local label, widths, count
function M.width(text,size)
 if text=="" then return 0 end
 if not label then
  label=assert(D.Label(M.font,40))
  widths={};count=0
 end
 local width=widths[text]
 if not width then
  if count>=2048 then widths={};count=0 end
  label.text=text;width=label.width
  widths[text]=width;count=count+1
 end
 return width*size/40
end

function M.fit(text,size,width)
 if M.width(text,size)<=width then return text end
 local good=""
 for _,code in utf8.codes(text) do
  local nextText=good..utf8.char(code)
  if M.width(nextText.."…",size)>width then break end
  good=nextText
 end
 return good.."…"
end

function M.lines(text,size,width)
 local out,current={},""
 for _,code in utf8.codes(text) do
  local ch=utf8.char(code)
  if code==10 then out[#out+1]=current;current=""
  elseif current~="" and M.width(current..ch,size)>width then
   out[#out+1]=current;current=ch
  else current=current..ch end
 end
 out[#out+1]=current
 return out
end

return M
