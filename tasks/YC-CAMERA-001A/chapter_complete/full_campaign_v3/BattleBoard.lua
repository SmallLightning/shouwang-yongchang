local D=require("Dora")
local V=require("village_data")
local march=require("march")
return function(t,parent,d,ov,box,label,rect)
 local ink=0xe62e2924
 local function panel(x,y,w,h) box(d,x,y,w,h,ink,0x88c89b63) end
 if ov=="live" then
  for _,r in pairs(require("LiveLayout")) do panel(r[1],1080-r[2]-r[4],r[3],r[4]) end
  local b=t.b
  label(parent,("第 %d / %d 波 · %s     击退 %d    敌情 · %s"):format(b.wave,b.waves,b.phase=="部署" and "回溯" or "交战",b.kills,b.zones[b:threat()]),28,52,1034,0xfff1eee4)
  label(parent,("%s · 体力 %d"):format(b.heroMode and t.c.g.story.name or "战术观察",math.ceil(b.hero.hp)),25,50,92,0xffdfbc8b)
  label(parent,"J 连击 · K 格挡 · Shift 闪步疾跑 · 空格 跳跃",19,50,55,0xfff1eee4)
  label(parent,"Y 残时玉",18,562,55,0xff91bbad)
  rect(d,364,94,160,6,0xff64584a);rect(d,364,94,160*math.max(0,t.b.hero.hp)/48,6,0xffa5ae6a)
  return
 end
 panel(32,997,1856,70)
 if ov=="settle" then
  panel(55,281,1810,565)
  local b=t.b
  local total=b.kills+b.escaped;local stopped=b.kills/math.max(1,total)
  local grade=stopped>=.8 and "甲" or stopped>=.55 and "乙" or "丙"
  box(d,99,652,130,130,0xffb5402f,0xffd5ad86);label(parent,grade,83,164,720,0xfff1eee4,.5,.5)
  label(parent,"乡防纪事",56,275,745,0xfff1eee4,0,.5)
  label(parent,("拦截 %d%%   ·   %d 波乡防"):format(math.floor(stopped*100+.5),b.waves),26,278,680,0xffdfbc8b,0,.5)
  local stats={{"击退",b.kills},{"突破",b.escaped},{"伤员",b.wounded},{"物资损失",b.suppliesLost},{"救援",b.rescued}}
  for i,v in ipairs(stats) do local x=112+(i-1)*346
   label(parent,v[1],27,x,570,0xffdfbc8b);label(parent,tostring(v[2]),54,x,504,0xfff1eee4)
  end
  rect(d,109,453,1670,2,0xff8a5a3b)
  return
 end
 local art=require("ArtIcons")
 if t.folded then panel(1474,222,393,735) else
 panel(1440,834,427,146);panel(1440,291,427,533);panel(1438,31,431,220)
 end
 local sheet=D.Node();parent:addChild(sheet);t.mapSheet=sheet
 local sheetInk=D.DrawNode();sheet:addChild(sheetInk);parent,d=sheet,sheetInk
 -- The actual button rectangle owns its stepped border.
 box(d,48,183,1352,798,ink,0x88c89b63);rect(d,72,208,1301,681,0xffeae3d3)
 local function xy(x,z)return 87+x*7.42,858-z*5.45 end
 local function stroke(ps,w,col)
  for i=2,#ps do local a,b=ps[i-1],ps[i];d:drawSegment(D.Vec2(xy(a[1],a[2])),D.Vec2(xy(b[1],b[2])),w,D.Color(col)) end
 end
 stroke(V.riverLine,16,0xff75998e)
 for _,p in ipairs(require("AtlasLines").roads) do stroke(p,1.6,0xfffdf8eb) end
 for i,pad in ipairs(t.field.pads) do
  local x,y=xy(pad[1],pad[2]);rect(d,x-8,y-8,16,16,i==t.zone and 0xffb5402f or 0xff776249)
  label(parent,t.b.zones[i] or "预备",24,x+12,y+25,0xff382f28,0,0)
  local nextY=y-24
  for j,unit in ipairs(t.b.units) do
   if unit.zone==i and unit.eta==0 then
    local palette={0xff405465,0xff856139,0xffa44735,0xff596543}
    box(d,x+10,nextY,139,31,palette[j],0xffdbc19a)
    local icon=art.add(parent,art.units[j],29);icon.position=D.Vec2(x+29,nextY+16)
    label(parent,({"弓队","枪队","刀盾","预备"})[j].." "..unit.count,19,x+92,nextY+15,0xfff1eee4,.5,.5)
    nextY=nextY-35
   end
  end
 end
 local u=t.b.units[t.b.selected];local path=u.eta>0 and u.path or t.orderPrompt and march[u.zone][t.orderPrompt.zone]
 if path and path.length>.01 then
  stroke(path.points,2,0xffa77545)
  local eta=u.eta>0 and u.eta or path.length/2.45
  local mid=path.points[math.max(1,math.ceil(#path.points/2))]
  local x,y=xy(mid[1],mid[2]);label(parent,("ETA %.1fs"):format(eta),25,x-46,y+32,0xff734329)
 end
end
