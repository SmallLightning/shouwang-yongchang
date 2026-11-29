-- Continuous segment checks use the same collision predicates as exploration.
local P={}
local function segment(map,x,z,tx,tz,pause)
 local n=math.max(1,math.ceil(math.sqrt((x-tx)^2+(z-tz)^2)/.19))
 for i=1,n do if pause and i%16==0 then pause() end;if not map:clear(x+(tx-x)*i/n,z+(tz-z)*i/n) then return false end end
 return true
end
function P.find(map,x,z,tx,tz,pause)
 if segment(map,x,z,tx,tz,pause) then return {{tx,tz}} end
 local size=.85
 local function key(a,b)return a..":"..b end
 local function make(a,b,parent)
  local wx,wz=x+a*size,z+b*size
  local g=parent and parent.g+math.sqrt((wx-parent.x)^2+(wz-parent.z)^2) or 0
  return {a=a,b=b,x=wx,z=wz,parent=parent,g=g,f=g+math.sqrt((wx-tx)^2+(wz-tz)^2)}
 end
 local first=make(0,0);local open={first};local best={[key(0,0)]=0}
 local dirs={{0,1},{1,1},{1,0},{1,-1},{0,-1},{-1,-1},{-1,0},{-1,1}}
 local function push(v)
  local i=#open+1
  while i>1 do local p=i//2;if open[p].f<=v.f then break end;open[i]=open[p];i=p end
  open[i]=v
 end
 local function pop()
  local v=open[1];local tail=table.remove(open)
  if #open>0 then local i=1;while i*2<=#open do local j=i*2;if j<#open and open[j+1].f<open[j].f then j=j+1 end
   if open[j].f>=tail.f then break end;open[i]=open[j];i=j end;open[i]=tail end
  return v
 end
 for count=1,19000 do
  if pause and count%6==0 then pause() end
  if #open==0 then break end
  local p=pop()
  if p.g<=best[key(p.a,p.b)] then
   if (p.x-tx)^2+(p.z-tz)^2<2 and segment(map,p.x,p.z,tx,tz,pause) then
    local path={{tx,tz}};while p.parent do table.insert(path,1,{p.x,p.z});p=p.parent end
    local smooth={};local sx,sz=x,z;local i=1
    while i<=#path do local j=i;while j<#path and segment(map,sx,sz,path[j+1][1],path[j+1][2],pause) do j=j+1 end
     smooth[#smooth+1]=path[j];sx,sz=table.unpack(path[j]);i=j+1 end;return smooth
   end
   for _,d in ipairs(dirs) do local v=make(p.a+d[1],p.b+d[2],p);local k=key(v.a,v.b)
    if v.x>=0 and v.z>=0 and v.x<=180 and v.z<=120 and (not best[k] or v.g+.0001<best[k]) and segment(map,p.x,p.z,v.x,v.z) then best[k]=v.g;push(v) end
   end
  end
 end
end
-- Reuse the verified squad corridor when the hero can join it without clipping.
function P.dispatch(map,march,x,z,zone,pause)
 local dest=march[zone][zone].points[1]
 if segment(map,x,z,dest[1],dest[2],pause) then return {dest} end
 local joins={}
 for origin=1,#march do
  local pts=march[origin][zone].points
  local rest=0
  for j=#pts-1,1,-1 do
   local a,c=pts[j],pts[j+1]
   rest=rest+((a[1]-c[1])^2+(a[2]-c[2])^2)^.5
   joins[#joins+1]={pts=pts,j=j,score=rest+((x-a[1])^2+(z-a[2])^2)^.5}
  end
 end
 table.sort(joins,function(a,b)return a.score<b.score end)
 for _,join in ipairs(joins) do
  local px,pz=x,z;local route={}
  for k=join.j,#join.pts do
   local v=join.pts[k]
   if not segment(map,px,pz,v[1],v[2],pause) then route=nil;break end
   route[#route+1]=v;px,pz=v[1],v[2]
  end
  if route then return route end
 end
 return P.find(map,x,z,dest[1],dest[2],pause)
end
P.direct=segment
return P
