local D=require("Dora")
local V=require("village_data")
local roads=require("AtlasLines").roads
local tiles=require("HUDIconTiles")
local events=require("RoadData")
local H={}
H.lines={[11]={"老船家","站稳了么？缓口气。沿岸走，到桥头就能望见街市。"},[12]={"hero","多谢。我再去桥头打听。"},[16]={"王沛","桥那边的乡亲，都到了么？"},[17]={"王沛","护乡先要认得乡亲。先随我们去校场看看。"},[18]={"王德","校场就在那头，请。"},[20]={"王叔杲","今日守住了渡口。下一回，再议筑堡。"}}
local function clip(x,y,dx,dy)
 local lo,hi=0,1
 local function side(p,q)
  if math.abs(p)<.00001 then return q>=0 end
  local t=q/p
  if p<0 then lo=math.max(lo,t) else hi=math.min(hi,t) end
  return lo<=hi
 end
 if side(-dx,x-1589) and side(dx,1878-x) and side(-dy,y-56) and side(dy,252-y) then
  return x+lo*dx,y+lo*dy,x+hi*dx,y+hi*dy
 end
end
function H.mapBase(d,rect)
 rect(d,1578,45,311,218,0xee2e2924);rect(d,1586,53,295,202,0xffd9cdad)
end
function H.markers(g,d,rect)
 local x,z=g.map.x,g.map.y
 local cx,cz=g.miniCX or x,g.miniCZ or z
 if (x-cx)^2+(z-cz)^2>25^2 then cx,cz=x,z end
 local k=1-math.exp(-6*math.min(.1,D.App.deltaTime))
 local function track(a,v)return a+k*(v-math.max(a-2.4,math.min(a+2.4,v))) end
 cx,cz=track(cx,x),track(cz,z);g.miniCX,g.miniCZ=cx,cz
 local function xy(px,pz)return 1733+(px-cx)*5.8,154-(pz-cz)*5.8 end
 local function stroke(points,r,color)
  for i=2,#points do local a,b=points[i-1],points[i]
   local ax,ay=xy(a[1],a[2]);local bx,by=xy(b[1],b[2])
   local x1,y1,x2,y2=clip(ax,ay,bx-ax,by-ay)
   if x1 then d:drawSegment(D.Vec2(x1,y1),D.Vec2(x2,y2),r,D.Color(color)) end
  end
 end
 stroke(V.riverLine,5,0xff819e94)
 for _,p in ipairs(roads) do stroke(p,1.3,0xfff8f1df) end
 for _,b in ipairs(V.buildings) do local bx,by=xy(b.center[1],b.center[2])
  if bx>1593 and bx<1873 and by>61 and by<247 then rect(d,bx-3,by-3,6,6,0xff98795b) end end
 local mx,my=xy(x,z)
 local step=require("story").nodes[g.story.step];if step then local p=g:target(step[2]).point
  local tx,ty=xy(p[1],p[2]);local f=math.max(1,math.abs(tx-1733)/137,math.abs(ty-154)/90);tx,ty=1733+(tx-1733)/f,154+(ty-154)/f;rect(d,tx-5,ty-5,10,10,0xff9d6e29) end
 for _,e in ipairs(events) do
  if (e[3]-x)^2+(e[4]-z)^2<28^2 and g.story.day>=e[5] and g.story.day<=e[6] and not g.story.optional["help_"..e[1]] then
   local ex,ey=xy(e[3],e[4]);if ex>1592 and ex<1875 and ey>60 and ey<249 then rect(d,ex-3,ey-3,6,6,0xff64744f) end
  end
 end
 local yaw=g.chapterHost.h.r.yaw
 d:drawSegment(D.Vec2(mx,my),D.Vec2(mx-math.sin(yaw)*14,my+math.cos(yaw)*14),2,D.Color(0xff47392f))
 d:drawSegment(D.Vec2(mx,my),D.Vec2(mx+math.sin(g.angle)*10,my-math.cos(g.angle)*10),2,D.Color(0xffb5402f))
 rect(d,mx-4,my-4,8,8,0xffb5402f);g.miniX,g.miniY=mx,my
end
local chat={porter="这担货得趁早送去街市。",ferry="船走内弯，别靠河沿太近。",training="脚跟站稳，再抬枪。",sack="米袋搁这边，别挡了路。",runner="桥北正等着消息。",evacuees="孩子都在，咱们一道走。"}
local function project(p,x,y,z)
 if not p then return end
 local fx,fy,fz=p[4]-p[1],p[5]-p[2],p[6]-p[3]
 local h=(fx^2+fz^2)^.5;local len=(h^2+fy^2)^.5;if h<.001 then return end
 local dx,dy,dz=x-p[1],y-p[2],z-p[3];local depth=(dx*fx+dy*fy+dz*fz)/len
 if depth<.2 then return end
 local k=540/math.tan(math.rad(D.View.fieldOfView)/2)/depth
 local sx=960+(-fz*dx+fx*dz)/h*k
 local sy=540+((h*h*dy-fy*(fx*dx+fz*dz))/(h*len))*k
 if sx>170 and sx<1740 and sy>135 and sy<928 then return sx,sy end
end
local function panel(root,text,width)
 local wrap=D.Node();root:addChild(wrap);local ink=D.DrawNode();wrap:addChild(ink)
 local function band(x,y,w,h,color)
  ink:drawPolygon({D.Vec2(x,y),D.Vec2(x+w,y),D.Vec2(x+w,y+h),D.Vec2(x,y+h)},D.Color(color)) end
 band(-width/2,-23,width,46,0xcd2e2924);band(-width/2,-24,width,2,0xffc89b63)
 local n=D.Label("sarasa-mono-sc-regular",26);wrap:addChild(n);n.text=text;n.color=D.Color(0xfff1eee4)
 return wrap,n
end
function H.new(canvas,g)
 local root=D.Node();canvas:addChild(root);root.order=35
 local toast=panel(root,"获得 · 粮袋 ×1（已收入行囊）",410);toast.position=D.Vec2(1628,748)
 local bubble,words=panel(root,"",380)
 local icons=D.DrawNode();root:addChild(icons)
 local map={["舆图 M"]="map",["行囊 B"]="bag",["典籍 T"]="book",["暂停 Esc"]="gear",["引路 H"]="lore"}
 local nameWrap=D.Node();canvas:addChild(nameWrap);nameWrap.order=38
 local nameInk=D.DrawNode();nameWrap:addChild(nameInk)
 local nameLabel=D.Label("sarasa-mono-sc-regular",45);nameWrap:addChild(nameLabel);nameLabel.anchor=D.Vec2(0,.5)
 nameLabel.color=D.Color(0xfff8f0da)
 local prev=""
 local timer,activeId=0,nil
 return {update=function(_,dt,visible,state)
  nameWrap.visible=state.overlay=="naming" and state.nameRect~=nil
  if nameWrap.visible then
   local k=D.View.size.height/1080;local r=state.nameRect;local x,y=r[1]/k,1080-r[4]/k
   local w,h=(r[3]-r[1])/k,(r[4]-r[2])/k
   nameInk:clear()
   local function edge(a,b,c,e) nameInk:drawSegment(D.Vec2(a,b),D.Vec2(c,e),2,D.Color(0xffd5b886)) end
   nameInk:drawPolygon({D.Vec2(x,y),D.Vec2(x+w,y),D.Vec2(x+w,y+h),D.Vec2(x,y+h)},D.Color(0xff524638))
   edge(x,y,x+w,y);edge(x,y+h,x+w,y+h);edge(x,y,x,y+h);edge(x+w,y,x+w,y+h)
   nameLabel.text=state.nameValue~="" and state.nameValue or "顾溯川";nameLabel.position=D.Vec2(x+24,y+h/2)
   nameLabel.scaleX=math.min(1,(w-55)/math.max(1,nameLabel.width));nameLabel.scaleY=nameLabel.scaleX
   local advances,width={},0
   for _,cp in utf8.codes(state.nameValue or "") do width=width+(cp<128 and .5 or 1);advances[#advances+1]=width end
   local per=nameLabel.width*nameLabel.scaleX/math.max(1,width)
   for j,v in ipairs(advances) do advances[j]=v*per end
   state.nameGlyphs=advances
   nameLabel.color=D.Color(state.nameValue~="" and 0xfff8f0da or 0xffd6c3a4)
   if state.nameActive and D.App.runningTime%.9<.55 then local cursor=x+24+(advances[utf8.len(state.namePrefix or "")] or 0)
    edge(cursor,y+h*.20,cursor,y+h*.80) end
  end
  root.visible=visible;if not visible then return end
  toast.visible=(g.itemToast or 0)>0;toast.opacity=math.min(1,(g.itemToast or 0)/.45)
  local scale=D.View.size.height/1080;local first=state.buttonInk and state.buttonInk[1]
  local key=tostring(first and first.x)..":"..tostring(first and first.label)..":"..scale..":"..#(state.buttonInk or {})
  if key~=prev then icons:clear();prev=key
   for _,b in ipairs(state.buttonInk or {}) do local grid=tiles[map[b.label]]
    if grid then local bx=b.x/scale+7;local by=1080-(b.y+b.h*.5)/scale+16
     for row,data in ipairs(grid) do for col=1,#data do local color=tiles.colors[data:sub(col,col)]
      if color then local x,y=bx+2*(col-1),by-row*2
       icons:drawPolygon({D.Vec2(x,y),D.Vec2(x+2,y),D.Vec2(x+2,y+2),D.Vec2(x,y+2)},D.Color(color))
      end end end
    end
   end
  end
  local best,sx,sy,id,txt=8^2
  local function offer(key,line,x,y,z)
   local dist=(g.map.x-x)^2+(g.map.y-z)^2
   if dist<best then local u,v=project(g.chapterHost.h.r.pose,x,y+1.20,z)
    if u then best,sx,sy,id,txt=dist,u,v,key,line end end
  end
  for _,e in ipairs(events) do local a=g.chapterHost.road.actors[e[1]]
   if a and a.root.visible then offer(e[1],chat[e[1]] or "桥那头的人家也起早了。",a.root.x,a.root.y,a.root.z) end
  end
  for _,k in ipairs({"boatman","vendor","farmer","instructor"}) do local a=g.chapterHost.h.s.actors[k]
   offer(k,({boatman="缆绳系牢，就不怕船碰岸。",vendor="新到的米，刚卸的船。",farmer="今日的米要早些送进仓。",instructor="收步，再来一遍。"})[k],a.x,a.floorY or 0,a.z)
  end
  if id~=activeId then timer=0;activeId=id end
  timer=timer+dt
  bubble.visible=id~=nil and timer%9<4.7
  if bubble.visible then bubble.position=D.Vec2(sx,sy);words.text=txt;bubble.opacity=math.min(1,timer%9/.26,(4.7-timer%9)/.42) end
  state.bubbleId=bubble.visible and id or nil
 end}
end
return H