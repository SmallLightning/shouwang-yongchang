local D=require("Dora")
local V=require("village_data")
local roads=require("AtlasLines").roads
local events=require("RoadData")
local M={}
local cx,cy,r=1752,158,103
local function point(x,y) return D.Vec2(cx+x,cy+y) end
local function disk(d,radius,color)
 local p={};for i=0,63 do local a=i*math.pi/32;p[#p+1]=point(radius*math.cos(a),radius*math.sin(a)) end
 d:drawPolygon(p,D.Color(color))
end
local function paint(d,x,y,dx,dy,w,color)
 local a=dx*dx+dy*dy;if a<.00001 then return end
 local b=x*dx+y*dy;local delta=b*b-a*(x*x+y*y-(r-w)^2)
 if delta<=0 then return end
 local t1=math.max(0,(-b-math.sqrt(delta))/a);local t2=math.min(1,(-b+math.sqrt(delta))/a)
 if t1<t2 then d:drawSegment(point(x+dx*t1,y+dy*t1),point(x+dx*t2,y+dy*t2),w,D.Color(color)) end
end
function M.base(d,rect,parent)
 disk(d,142,0xff4c4033);disk(d,138,0xffb19a6e);disk(d,135,0xff5d513d);disk(d,107,0xffc29f69);disk(d,r,0xffe4dac0)
 local trigrams={2,4,1,3,5,0,6,7}
 for i=0,7 do
  local a=math.pi/2-i*math.pi/4;local nx,ny=math.cos(a),math.sin(a)
  for row=0,2 do local rad=111+row*4.3
   local function bar(l,h) d:drawSegment(point(nx*rad-ny*l,ny*rad+nx*l),point(nx*rad-ny*h,ny*rad+nx*h),1.25,D.Color(0xffdfc79a)) end
   if trigrams[i+1] & (1<<row)~=0 then bar(-8,8) else bar(-8,-2.5);bar(2.5,8) end
  end
  if i%2==0 then local label=D.Label("sarasa-mono-sc-regular",14);parent:addChild(label);label.text=({"北","东","南","西"})[1+i//2]
   label.position=point(nx*131,ny*131);label.color=D.Color(0xfff3e0b7) end
 end
end
function M.update(g,d,rect)
 local x,z=g.map.x,g.map.y;local ox,oz=g.miniCX or x,g.miniCZ or z
 if (x-ox)^2+(z-oz)^2>625 then ox,oz=x,z end
 local k=1-math.exp(-6*math.min(.1,D.App.deltaTime))
 local function track(a,v)return a+k*(v-math.max(a-2.4,math.min(a+2.4,v))) end
 ox,oz=track(ox,x),track(oz,z);g.miniCX,g.miniCZ=ox,oz
 local function xy(px,pz)return (px-ox)*5,-(pz-oz)*5 end
 local function trace(ps,w,c)
  for i=2,#ps do local a,b=ps[i-1],ps[i];local ax,ay=xy(a[1],a[2]);local dx,dy=(b[1]-a[1])*5,(a[2]-b[2])*5;paint(d,ax,ay,dx,dy,w,c) end
 end
 trace(V.riverLine,5,0xff799e92);for _,ps in ipairs(roads) do trace(ps,1.2,0xfffdf7e6) end
 for _,b in ipairs(V.buildings) do local bx,by=xy(b.center[1],b.center[2]);if bx*bx+by*by<(r-4)^2 then rect(d,cx+bx-2,cy+by-2,4,4,0xff95775e) end end
 for _,e in ipairs(events) do if g.story.day>=e[5] and g.story.day<=e[6] and not g.story.optional["help_"..e[1]] then
  local ex,ey=xy(e[3],e[4]);if ex*ex+ey*ey<(r-5)^2 then rect(d,cx+ex-3,cy+ey-3,6,6,0xff657346) end end end
 local n=require("story").nodes[g.story.step];if n then local p=g:target(n[2]).point;if g.story.optional.atHome then local h=g.chapterHost.estateScene;p={h.x,h.z+4.8} end;local a,b=xy(p[1],p[2]);local f=math.max(1,math.sqrt(a*a+b*b)/(r-7))
  d:drawDot(point(a/f,b/f),5,D.Color(0xffb57c29)) end
 local mx,my=xy(x,z);local a=g.angle or 0;local fan={point(mx,my)}
 for i=-3,3 do local h=a+i*.15;fan[#fan+1]=point(mx+math.sin(h)*18,my-math.cos(h)*18) end
 d:drawPolygon(fan,D.Color(0xbcb5402f));d:drawDot(point(mx,my),4,D.Color(0xff993b2f))
 g.miniX,g.miniY=cx+mx,cy+my
end
return M
