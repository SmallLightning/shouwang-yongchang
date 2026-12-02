-- Continuous segment checks use the same collision predicates as exploration.
local P={}
local function segment(map,x,z,tx,tz)
 local n=math.max(1,math.ceil(math.sqrt((x-tx)^2+(z-tz)^2)/.19))
 for i=1,n do if not map:clear(x+(tx-x)*i/n,z+(tz-z)*i/n) then return false end end
 return true
end
function P.find(map,x,z,tx,tz)
 if segment(map,x,z,tx,tz) then return {{tx,tz}} end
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
  if #open==0 then break end
  local p=pop()
  if p.g<=best[key(p.a,p.b)] then
   if (p.x-tx)^2+(p.z-tz)^2<2 and segment(map,p.x,p.z,tx,tz) then
    local path={{tx,tz}};while p.parent do table.insert(path,1,{p.x,p.z});p=p.parent end
    local smooth={};local sx,sz=x,z;local i=1
    while i<=#path do local j=i;while j<#path and segment(map,sx,sz,path[j+1][1],path[j+1][2]) do j=j+1 end
     smooth[#smooth+1]=path[j];sx,sz=table.unpack(path[j]);i=j+1 end;return smooth
   end
   for _,d in ipairs(dirs) do local v=make(p.a+d[1],p.b+d[2],p);local k=key(v.a,v.b)
    if v.x>=0 and v.z>=0 and v.x<=180 and v.z<=120 and (not best[k] or v.g+.0001<best[k]) and segment(map,p.x,p.z,v.x,v.z) then best[k]=v.g;push(v) end
   end
  end
 end
end
return P
