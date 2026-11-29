-- V6 Hand-drawn Ming Water-Town Atlas with landmark icons & post-game homestead sites (永昌小馆 / 自家小院 / 家私铺)
local D=require("Dora")
local V=require("village_data")
local A=require("AtlasLines")
local road=require("RoadData")
local Story=require("story")
local M={}

local function xy(x,z)
 local k=math.min(1250/V.size[1],765/V.size[2])
 return 100+x*k,905-z*k
end

local function line(d,ps,color,width)
 local pts={};for _,p in ipairs(ps) do pts[#pts+1]=D.Vec2(xy(p[1],p[2])) end
 for i=2,#pts do d:drawSegment(pts[i-1],pts[i],width,D.Color(color)) end
end

local function addMapIcon(parent,d,iconFile,x,y,size)
 d:drawDot(D.Vec2(x,y),size*.56,D.Color(0xee332a22))
 d:drawDot(D.Vec2(x,y),size*.48,D.Color(0xfff5efe0))
 if D.Content:exist(iconFile) then
  local sp=D.Sprite(iconFile)
  if sp then
   local sc=size/math.max(1,sp.width,sp.height)
   sp.scaleX=sc;sp.scaleY=sc;sp.position=D.Vec2(x,y)
   parent:addChild(sp)
  end
 end
end

M.links={dock="boat",market="merchant",hall="pei",bridge="bridge",granary="keeper",drill="de"}

function M.point(g,id)
 if id=="market" then return V.probes.market end
 if id=="bridge" then return V.probes.main_s end
 if id=="restaurant" or id=="shop" or id=="villa" then
  local sites=require("EstateSites")
  if id=="restaurant" and sites.restaurant then return {sites.restaurant[1],sites.restaurant[2]+2.15} end
  if id=="shop" and sites.shop then return {sites.shop[1],sites.shop[2]+2.1} end
  if id=="villa" and sites.villa then return {sites.villa[1],sites.villa[2]+4.5} end
 end
 for _,e in ipairs(road) do if id==e[1] then return {e[3],e[4]} end end
 local target=g:target(M.links[id] or id);return target and target.point
end

function M.draw(g,parent,d,ui,label,rect)
 line(d,V.riverLine,0xff75998e,22)
 for _,p in ipairs(A.roads) do line(d,p,0xfff3efe4,3) end
 for i=2,#A.wall do
  local a,b=A.wall[i-1],A.wall[i];for j=0,8,2 do
   local function pt(t)return {a[1]+(b[1]-a[1])*t,a[2]+(b[2]-a[2])*t} end
   line(d,{pt(j/10),pt((j+1)/10)},0xffac8757,1)
  end
 end
 for _,b in ipairs(V.buildings) do local x,y=xy(b.center[1],b.center[2]);rect(d,x-5,y-3,10,7,0xff8a735b) end
 for _,e in ipairs(road) do local x,y=xy(e[3],e[4]);rect(d,x-3,y-3,6,6,0xff788145) end

 local choices={
  {"dock","码头",-66,-18,"icon_guide.png"},
  {"market","街市",-42,-28,"icon_bag.png"},
  {"hall","宗祠",20,18,"icon_codex.png"},
  {"bridge","石桥",20,20,"icon_map.png"},
  {"granary","粮仓",20,-18,"icon_grain.png"},
  {"drill","校场",20,16,"icon_weapon.png"},
 }
 if g.story.day==9 or g.story.optional.atHome then
  choices[#choices+1]={"restaurant","永昌小馆",22,0,"icon_basket.png"}
  choices[#choices+1]={"villa","自家小院",22,18,"icon_jade.png"}
  choices[#choices+1]={"shop","家私铺",22,-18,"icon_crate.png"}
 end

 ui.atlasHits={}
 for _,e in ipairs(choices) do
  local p=M.point(g,e[1])
  if p then
   local x,y=xy(p[1],p[2])
   addMapIcon(parent,d,e[5],x,y,28)
   label(parent,e[2],20,x+e[3],y+e[4],0xff2e2924,0,.5)
   ui.atlasHits[#ui.atlasHits+1]={e[1],x,y}
  end
 end
 for _,e in ipairs(road) do local x,y=xy(e[3],e[4]);ui.atlasHits[#ui.atlasHits+1]={e[1],x,y} end

 local n=Story.nodes[g.story.step]
 if n and g:target(n[2]) then
  local p=g:target(n[2]).point;local x,y=xy(p[1],p[2]);rect(d,x-8,y-8,16,16,0xffbf934c)
 end
 local dest=M.point(g,ui.mapDest)
 if dest then
  local x,y=xy(dest[1],dest[2]);d:drawDot(D.Vec2(x,y),20,D.Color(0x55b5402f))
 end
 local x,y=xy(g.map.x,g.map.y);d:drawDot(D.Vec2(x,y),7,D.Color(0xffb5402f))
 label(parent,"朱砂 · 你的位置     金方 · 主线     绿点 · 路边活动     图标 · 聚落与小馆地标",17,95,104,0xff534536,0,.5)
end

return M
