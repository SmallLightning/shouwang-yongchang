local D=require("Dora")
local V=require("village_data")
local roads=require("AtlasLines").roads
local art=require("ArtIcons")
local events=require("RoadData")
local H={}
H.lines={[11]={"老船家","站稳了么？缓口气。沿岸走，到桥头就能望见街市。"},[12]={"hero","多谢。我再去桥头打听。"},[16]={"王沛","桥那边的乡亲，都到了么？"},[17]={"王沛","护乡先要认得乡亲。先随我们去校场看看。"},[18]={"王德","校场就在那头，请。"},[20]={"王叔杲","今日守住了渡口。下一回，再议筑堡。"}}
H.mapBase=require("Compass").base
H.markers=require("Compass").update
-- The measured Walk loop in HeroActor travels .8167 H across the two ClipEvents foot contacts.
local stepLength = .8167 / 2
function H.distanceText(distance)
 local steps = math.floor(distance / stepLength + .5)
 return steps == 0 and "就在附近" or ("约 %d 步"):format(steps)
end

local function markerCaption(label)
 local lastText, lastWidth
 return function(name, distance, x)
  local suffix = " · " .. H.distanceText(distance)
  local text = name .. suffix
  local width = math.min(440, math.floor((2 * math.min(x, 1920 - x) - 24) / 8) * 8)
  if text == lastText and width == lastWidth then return end
  lastText, lastWidth = text, width
  label.text = text
  local count = utf8.len(name)
  while label.width > width and count > 0 do
   label.text = name:sub(1, utf8.offset(name, count) - 1) .. "…" .. suffix
   count = count - 1
  end
 end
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
 local root=D.Node();canvas:addChild(root,35,"village-hud")
 local function marker(cam,tx,tz)
   local fx,fy,fz=cam[4]-cam[1],cam[5]-cam[2],cam[6]-cam[3];local h=math.max(.001,(fx*fx+fz*fz)^.5);local l=(h*h+fy*fy)^.5
   local dx,dy,dz=tx-cam[1],g.map:elevation(tx,tz)+1.55-cam[2],tz-cam[3]
   local depth=(dx*fx+dy*fy+dz*fz)/l;local k=540/math.tan(math.rad(D.View.fieldOfView*.5))/math.max(.02,math.abs(depth))
   local u,v=(-fz*dx+fx*dz)/h*k,(h*h*dy-fy*(fx*dx+fz*dz))/(h*l)*k
   if depth<=0 then if math.abs(u)<1 then v=-1 end;local r=math.max(.001,math.abs(u)/820,math.abs(v)/371);u,v=u/r,v/r end
   local clip=math.max(1,math.abs(u)/820,math.abs(v)/371)
   return 960+u/clip,540+v/clip,clip>1 or depth<=0
 end
 local sideMark=D.Node();root:addChild(sideMark,0,"side-waypoint");local sideIcon=D.DrawNode();sideMark:addChild(sideIcon);sideIcon:drawPolygon({D.Vec2(-5,0),D.Vec2(0,8),D.Vec2(5,0),D.Vec2(0,-8)},D.Color(0xffc89b63));local sideName=D.Label("sarasa-mono-sc-regular",19);sideMark:addChild(sideName,0,"caption");sideName.y=-22;sideName.outlineWidth=.13
 local waypoint=D.Node();root:addChild(waypoint,0,"main-waypoint")
 local icon=D.DrawNode();waypoint:addChild(icon);icon:drawPolygon({D.Vec2(-9,0),D.Vec2(0,12),D.Vec2(9,0),D.Vec2(0,-12)},D.Color(0xffb5402f),1.8,D.Color(0xffe7c68e))
 local title=D.Label("sarasa-mono-sc-regular",22);waypoint:addChild(title,0,"caption");title.y=-25;title.outlineWidth=.14
 local setMainCaption, setSideCaption = markerCaption(title), markerCaption(sideName)
 local bubble,words=panel(root,"",380)
 local toast=D.Node();root:addChild(toast)
 local card=D.DrawNode();toast:addChild(card)
 local function quad(d,x,y,w,h,c) d:drawPolygon({D.Vec2(x,y),D.Vec2(x+w,y),D.Vec2(x+w,y+h),D.Vec2(x,y+h)},D.Color(c)) end
 quad(card,8,0,292,80,0xf1332c25);quad(card,0,7,308,66,0xf1332c25);quad(card,8,75,292,3,0xffc89b63);quad(card,5,12,4,53,0xffb5402f)
 local item=art.add(toast,"grain",48);item.position=D.Vec2(49,40)
 local function caption(text,x,y,size,col)
  local n=D.Label("sarasa-mono-sc-regular",size);toast:addChild(n);n.text=text;n.color=D.Color(col);n.anchor=D.Vec2(0,.5);n.position=D.Vec2(x,y);return n
 end
 caption("行囊收录",90,57,17,0xffdfbb8b);local itemName=caption("粮袋 ×1",90,28,30,0xfff1eee4);local displayed
 local dust=D.DrawNode();toast:addChild(dust)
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
  local cam=g.chapterHost.h.r.pose;local node=require("story").nodes[g.story.step]
  waypoint.visible=not not (cam and node and not g.story.optional.atHome and not g.chapterHost.homeMenu)
  sideMark.visible=false
  if waypoint.visible then
   local tgt=g:target(node[2]);local nav=g.uiState.nav
   local navPoint=nav and require("Atlas").point(g,nav)
   local dest=navPoint or tgt.point
   local label=navPoint and (g.uiState.navName or nav) or tgt.name
   local sx,sy,edge=marker(cam,dest[1],dest[2])
   waypoint.position=D.Vec2(sx,sy)
   setMainCaption(label,((g.map.x-dest[1])^2+(g.map.y-dest[2])^2)^.5,sx)
   g.waypointAudit={x=sx,y=sy,edge=edge}
   local near,key;local S=require("story")
   if not g.story.optional.atHome and g.story.ap>0 then
    for who,side in pairs(require("CampaignBook").prep[g.story.day] or S.sides) do
     if not g.story.optional[g.story.day..who] then local target=g:target(who);local p=target.point;local dd=(p[1]-g.map.x)^2+(p[2]-g.map.y)^2
      if dd<625 and (not near or dd<near) then near=dd;key={p,side[1]} end
     end
    end
   end
   sideMark.visible=key~=nil
   if key then local ux,uy=marker(cam,key[1][1],key[1][2]);if math.abs(ux-sx)<160 and math.abs(uy-sy)<55 then uy=uy+(uy>540 and -58 or 58) end
    sideMark.position=D.Vec2(ux,uy);setSideCaption(key[2],math.sqrt(near),ux)
   end
  end
  if g.toastItem and displayed~=g.toastItem then
   displayed=g.toastItem;item:removeFromParent();item=art.add(toast,art.items[displayed.name] or "bag",48)
   item.position=D.Vec2(49,40);itemName.text=displayed.name.." ×"..displayed.qty
  end
  toast.visible=(g.itemToast or 0)>0;toast.opacity=math.min(1,(g.itemToast or 0)/.45)
  local remaining=g.itemToast or 0
  toast.position=D.Vec2(1550+110*(math.max(0,remaining-2.45)/.35)^2,735)
  dust:clear();if remaining>0 and remaining<.65 then for j=1,7 do local age=1-remaining/.65
   quad(dust,270+j*3+age*19,16+j*5+age*14,3,3,0xffc89b63) end end
  local best,sx,sy,id,txt=8^2
  local function offer(key,line,x,y,z)
   local dist=(g.map.x-x)^2+(g.map.y-z)^2
   if dist<best then local u,v=project(g.chapterHost.h.r.pose,x,y+(key=="boatman" and 1.58 or 1.36),z)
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
