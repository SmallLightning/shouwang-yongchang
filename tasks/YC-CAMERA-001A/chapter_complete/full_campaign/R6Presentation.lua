local D=require("Dora")
local P={}
local contacts={boat="内弯码头",merchant="街市",pei="王氏宗祠",de="校场",smith="铁匠铺",keeper="粮仓",farmer="农田"}
function P.place(g)
 local x,z=g.map.x,g.map.y
 local director=g.chapterHost.h.dir
 if director.active and (director.i==16 or director.i==17) then
  local p=director.marks.inside;x,z=p[1],p[3]
 end
 local _,bridge=g.map:bridgeHeight(x,z)
 if bridge then return bridge=="main_bridge" and "主石桥" or "次级便桥" end
 if g.inside=="ancestral-main" then return "王氏宗祠" end
 local zone=g.map.zone({x=x,y=z,source=g.map.source})
 if zone then return zone.label end
 local distance,best=2.8^2,"乡间道路"
 for id,name in pairs(contacts) do local p=g:target(id).point;local d=(p[1]-x)^2+(p[2]-z)^2
  if d<distance then best=name;distance=d end
 end
 return best
end
function P.dialogue(c,dt)
 local s=c.g.story;local d=c.h.dir
 if s.page~="交谈" then c.talkStep=nil;c.talkFade=0;return false end
 if c.talkStep~=s.step then c.talkStep=s.step;c.talkOpen=false;c.talkFade=0 end
 if not c.talkOpen then
  local established=d.active and ((s.step==1 and d.i>=11) or (s.step==6 and d.i==18 and d.elapsed>.35) or (s.step==14 and d.i==20 and d.elapsed>.4) or (s.step==5 and d.i>=16) or d.waiting)
  if established or (not d.active and c.played["交谈"..s.step]) then
   c.talkOpen=true;c.log(("talk_open step=%d shot=%s place=%s"):format(s.step,d.active and d.i or "settled",P.place(c.g)))
  end
 end
 if c.talkOpen then c.talkFade=math.min(1,c.talkFade+dt/.22) end
 return c.talkOpen
end
local function label(root,size,color)
 local n=D.Label("sarasa-mono-sc-regular",size);n.color=D.Color(color);root:addChild(n);return n
end
local function rect(node,x,y,w,h,color)
 node:drawPolygon({D.Vec2(x,y),D.Vec2(x+w,y),D.Vec2(x+w,y+h),D.Vec2(x,y+h)},D.Color(color))
end
local Book=require("CampaignBook")
local names=Book.days
function P.calendar(c)
 local root=D.Node();D.Director.ui:addChild(root);root.order=120;root.visible=false
 local ink=D.DrawNode();root:addChild(ink)
 local old=label(root,46,0xffd8bb94);local today=label(root,74,0xff302820);local year=label(root,32,0xffdfcaa2);local seal=label(root,47,0xfff1eee4)
 year.text="嘉\n靖\n丙\n辰";year.position=D.Vec2(-477,18)
 local sub=label(root,28,0xffe7ceb1);sub.y=-189;seal.text="守"
 local calendar={root=root,age=0,active=false}
 function calendar:start(day)
  self.day=day;self.active=true;self.age=0;self.stamped=false;root.visible=true
  year.text=Book.years[day]:gsub("年","")
  year.text=({[4]="第\n二\n章",[6]="第\n三\n章",[8]="第\n四\n章",[10]="尾\n声"})[day] or year.text
  old.text=names[day-1] or "残时玉 · 回溯";today.text=names[day];c.log("calendar enter day="..day)
 end
 function calendar:update(dt,skip)
  self.age=self.age+dt;local a=self.age
  if skip or a>=3.50 then self.active=false;root.visible=false;c.log("calendar exit day="..self.day.." skip="..tostring(skip));return end
  local scale=math.min(D.View.size.width/1920,D.View.size.height/1080);root.scaleX=scale;root.scaleY=scale
  root.opacity=math.min(1,a/.23,(3.50-a)/.44);ink:clear()
  rect(ink,-970,-550,1940,1100,0xfa2e2924)
  for lane=0,6 do
   local sweep=math.min(1,(a+lane*.045)/.83);local x=-1120+sweep*2250
   for col=0,9 do rect(ink,x-col*39,-500+lane*152,42,154,(0x28<<24)|0x937257) end
  end
  rect(ink,-526,-109,96,256,0xff5e4233);rect(ink,-522,-105,86,249,0xff845d3f)
  sub.text=Book.years[self.day].."　·　"..names[self.day];sub.opacity=math.min(1,math.max(0,(a-1.75)/.42))
  root.x=math.sin(a*85)*5*math.max(0,1-math.abs(a-1.66)/.10)*scale
  local leave=math.min(1,math.max(0,(a-.32)/.62));local enter=math.min(1,math.max(0,(a-.78)/.70))
  local ox=-320*leave;local tx=390*(1-enter)^2
  old.x=ox;old.opacity=1-leave;today.x=tx;today.opacity=enter
  local function tint(alpha,rgb)return (math.floor(255*math.max(0,math.min(1,alpha)))<<24)|rgb end
  -- Each tile starts in the old block and lands in its own slot in the new one.
  for row=0,3 do for col=0,19 do
   local homeX=-380+38*col;local homeY=-70+35*row
   local delay=((19-col)*.6+row)/15
   local depart=math.min(1,math.max(0,(a-.32-.24*delay)/.65))
   local arrive=math.min(1,math.max(0,(a-.72-.20*(1-delay))/.62))
   if depart<1 then
    local x=homeX-depart^2*(160+col*11);local y=homeY+math.sin(col*3+row)*depart*73
    rect(ink,x,y,38,35,tint(1-depart,0x78563b))
    if row==0 then rect(ink,x,y,38,5,tint(1-depart,0x533b2b)) end
   end
   if arrive>0 then
    local x=homeX+(1-arrive)^2*(150+col*12);local y=homeY+(1-arrive)*math.sin(row+col)*68
    local flip=math.max(.08,math.abs(math.cos((1-arrive)*math.pi)))
    rect(ink,x,y-4,38,35*flip,tint(arrive,0x865d3e))
    rect(ink,x,y,38,35*flip,tint(arrive,0xc89b63))
    if row==3 then rect(ink,x,y+32*flip,38,3,tint(arrive,0xe5c28d)) end
    if row==0 then rect(ink,x,y,38,6,tint(arrive,0x855837)) end
   end
  end end
  for j=1,48 do
   local q=(j*37%49)/49;local stage=math.sin(math.pi*leave);local x=ox-365+q*730
   rect(ink,x-leave*(80+j*5),-45+(j*47%89)+stage*math.sin(j)*72,5+j%9,7+j%7,tint(stage,0xb98e62))
   local gather=math.sin(math.pi*enter)
   rect(ink,tx-360+q*720+(1-enter)*(j*9),-60+j*31%120+gather*math.sin(j)*60,8,9,tint(gather,0xd5b183))
  end
  seal.visible=a>=1.50
  if seal.visible then
   if not self.stamped then self.stamped=true;c:emit("WOOD_CRATE");c:emit("JADE_GLOW");c.log("calendar stamp day="..self.day) end
   local y=-107+math.max(0,1-(a-1.5)/.16)^2*65
   local burst=math.max(0,math.min(1,(a-1.64)/.54))
   for j=1,28 do
    local radius=(46+j%6*10)*burst
    rect(ink,360+math.cos(j*2.4)*radius,y+math.sin(j*2.4)*radius,4+j%5,5,tint(4*burst*(1-burst),j%3==0 and 0xd2a165 or 0xbf5542))
   end
   rect(ink,327,y-35,72,70,0xffb5402f);seal.position=D.Vec2(363,y)
  end
 end
 return calendar
end
return P
