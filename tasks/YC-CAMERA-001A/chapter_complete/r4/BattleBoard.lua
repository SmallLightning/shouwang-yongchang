local D=require("Dora")
local V=require("village_data")
local march=require("march")
return function(t,parent,d,ov,box,label,rect)
 local ink=0xe62e2924
 local function panel(x,y,w,h) box(d,x,y,w,h,ink,0x88c89b63) end
 panel(32,997,1856,70)
 if ov=="settle" then
  panel(40,50,1840,928)
  for i=1,4 do panel(66+(i-1)*442,576,425,152) end
  panel(66,233,1752,304);return
 end
 if ov=="live" then
  panel(48,879,674,102);panel(1398,838,471,141)
  for i=1,3 do panel(1489,578-(i-1)*105,386,96) end
  panel(49,36,638,158);panel(1062,34,807,153);return
 end
 panel(1440,301,427,683);panel(1438,31,431,220)
 for i=1,3 do panel(62+(i-1)*440,35,427,140) end
 panel(48,183,1352,798);rect(d,72,208,1301,681,0xffeae3d3)
 local function xy(x,z)return 87+x*7.42,858-z*5.45 end
 local function stroke(ps,w,col)
  for i=2,#ps do local a,b=ps[i-1],ps[i];d:drawSegment(D.Vec2(xy(a[1],a[2])),D.Vec2(xy(b[1],b[2])),w,D.Color(col)) end
 end
 stroke(V.riverLine,16,0xff75998e)
 for _,p in ipairs(require("AtlasLines").roads) do stroke(p,1.6,0xfffdf8eb) end
 for i,pad in ipairs(t.field.pads) do
  local x,y=xy(pad[1],pad[2]);rect(d,x-8,y-8,16,16,i==t.zone and 0xffb5402f or 0xff776249)
  label(parent,t.b.zones[i] or "预备",20,x+12,y+12,0xff382f28,0,0)
 end
 local u=t.b.units[t.b.selected];local path=u.eta>0 and u.path or march[u.zone][t.zone]
 if path then stroke(path.points,2,0xffa77545) end
 local threat=t.field.pads[(4-t.b.wave)%3+1]
 local x,y=xy(threat[1],threat[2]);label(parent,"哨报",18,x-36,y-20,0xffb5402f,0,0)
end