-- The estate stores a template, never references to live battle units.
local M={}
M.roles={"弓箭","长枪","刀盾","乡勇"}
M.support={"急行鼓手","火油工兵","战地医护"}
M.names={"主门重盾营","侧翼快反营","水关劲弩营","乡勇机动营","城墙守备营","乡关新营"}
M.emblems={"unit_shield","unit_spear","unit_archer","unit_reserve","emblem_fort","emblem_banner","emblem_fire","emblem_drum"}
M.emblemNames={"重盾","长枪","劲弩","乡旗","铁堡","战旗","烈火","战鼓"}
M.defaultEmblems={"unit_shield","unit_spear","unit_archer","unit_reserve","emblem_fort","emblem_banner"}
local preferredSkins={3,2,1,4,3,2}
local skinIcons={"unit_archer","unit_spear","unit_shield","unit_reserve"}
local allowedEmblems={}
for _,id in ipairs(M.emblems) do allowedEmblems[id]=true end
local function key(id,slot)return "company"..(id*10+slot) end
local function sup(id,slot)return "service"..(id*10+slot) end
function M.capacity(s,kind)
 local n=s.day>=8 and 12 or s.day>=6 and 10 or s.day>=4 and 8 or 6
 return 3*(n+((s.estate or {})["train"..kind] or 0))
end
function M.init(s)
 local e=require("Estate").state(s)
 local capacity=0;for k=1,4 do capacity=capacity+M.capacity(s,k) end
 if e.companyVersion and (e.campEdited or e.campCapacity==capacity) then return e end
 if e.companyVersion then for id=1,6 do for i=1,9 do e[key(id,i)]=nil end end end
 e.campCapacity=capacity
 e.companyVersion=1
 for i=1,4 do e["active"..i]=1 end
 local nextSlot={1,1,1,1,1,1}
 local function fill(i,k,count)
  while count>0 and nextSlot[i]<=9 do
   local n=math.min(6,count);e[key(i,nextSlot[i])]=k*10+n
   count=count-n;nextSlot[i]=nextSlot[i]+1
  end
 end
 local legacy=false;for i=1,4 do if e["split"..i]==1 then legacy=true end end
 if legacy then e.campEdited=1 end
 local extra=4
 for k=1,4 do
  local n=M.capacity(s,k)
  if legacy then
   local split=e["split"..k]==1 and math.min(n-1,e["allocation"..k] or n//2) or 0
   fill(k,k,n-split)
   if split>0 and extra<6 then extra=extra+1;e["active"..extra]=1;fill(extra,k,split) end
  else
   local j=0
   while n>0 do local amount=math.min(6,n);fill(1+(k-1+j)%4,k,amount);n=n-amount;j=j+1 end
  end
 end
 return e
end
function M.slot(e,id,i)
 local code=e[key(id,i)] or 0;return code//10,code%10
end
function M.service(e,id,i)return e[sup(id,i)] or 0 end
function M.pool(s)
 local e=M.init(s);local p,sp={}, {2,2,2}
 for k=1,4 do p[k]=M.capacity(s,k) end
 for id=1,6 do if e["active"..id]==1 then
  for i=1,9 do local k,n=M.slot(e,id,i);if k>0 then p[k]=p[k]-n end end
  for i=1,3 do local k=M.service(e,id,i);if k>0 then sp[k]=sp[k]-1 end end
 end end
 return p,sp
end
function M.assign(s,id,i,k,service)
 local e=M.init(s)
 if e["active"..id]~=1 or i<1 or i>(service and 3 or 9) or k<0 or k>(service and 3 or 4) then return false end
 local p,sp=M.pool(s)
 if service then
  local old=M.service(e,id,i)
  if old==k then return true end
  for j=1,3 do if k>0 and M.service(e,id,j)==k then return false end end
  if k>0 and sp[k]<=0 then return false end
  e[sup(id,i)]=k
 else
  local old,previous=M.slot(e,id,i)
  if k==0 and old>0 then local available=0;for j=1,4 do available=available+M.capacity(s,j)-p[j] end;if available<=previous then return false end end
  if old==k then return true end
  if k>0 and p[k]<=0 then return false end
  e[key(id,i)]=k==0 and 0 or 10*k+math.min(6,p[k])
 end
 e.campEdited=1;return true
end
function M.train(s,id,kind)
 local e=M.init(s)
 local trained=e["train"..kind] or 0
 if e["active"..id]~=1 or not M.roles[kind] or s.ap<1 or s.grain<1 or trained>=8 then return end
 s.ap=s.ap-1;s.grain=s.grain-1;e["train"..kind]=trained+1;e.campEdited=1
 local left=3
 for i=1,9 do
  local role,n=M.slot(e,id,i)
  if role==kind and n<6 then
   local take=math.min(6-n,left);e[key(id,i)]=10*kind+n+take;left=left-take
  end
 end
 if left>0 then
  for i=1,9 do if M.slot(e,id,i)==0 then e[key(id,i)]=10*kind+left;left=0;break end end
 end
 return 3-left,left
end
function M.name(e,id)return e["campname"..id] or M.names[id] end
function M.icon(e,id,skin)
 local custom=e and e["campicon"..id]
 return allowedEmblems[custom] and custom or M.defaultEmblems[id] or skinIcons[skin] or "unit_shield"
end
function M.setIcon(s,id,icon)
 local e=M.init(s)
 if e["active"..id]~=1 or not allowedEmblems[icon] then return false end
 e["campicon"..id]=icon
 return true
end
function M.rename(s,id,name)
 local e=M.init(s);name=name:gsub("[%c|;=]",""):match("^%s*(.-)%s*$")
 local count=utf8.len(name);if not count or count<1 or count>8 or e["active"..id]~=1 then return false end
 e["campname"..id]=name;e.campEdited=1;return true
end
function M.add(s)
 local e=M.init(s);for i=1,6 do if e["active"..i]~=1 then e["active"..i]=1;e.campEdited=1;return i end end
end
function M.remove(s,id)
 local e=M.init(s);local count=0
 for i=1,6 do if e["active"..i]==1 then count=count+1 end end
 local others=0;for j=1,6 do if j~=id and e["active"..j]==1 then others=others+M.stats(s,j).count end end
 if others==0 or count<=1 or e["active"..id]~=1 then return false end
 for i=1,9 do e[key(id,i)]=nil end
 for i=1,3 do e[sup(id,i)]=nil end
 e["campname"..id]=nil;e["campicon"..id]=nil;e["campexp"..id]=nil;e["active"..id]=0;e.campEdited=1;return true
end
function M.stats(s,id)
 local e=M.init(s);local a={0,0,0,0};local roles={};local supports={}
 for i=1,9 do local k,n=M.slot(e,id,i);if k>0 then a[k]=a[k]+n end end
 for i=1,3 do supports[M.service(e,id,i)]=true end
 local xp,total=0,0
 local pref=preferredSkins[id] or 3
 local skin=a[pref]>0 and pref or 1
 for _,k in ipairs({3,2,4,1}) do
  for j=1,a[k] do roles[#roles+1]=k end
  total=total+a[k];xp=xp+a[k]*((e["train"..k] or 0)+(e["xp"..k] or 0))
  if a[k]>a[skin] then skin=k end
 end
 local training=xp/math.max(1,total);xp=math.min(20,training+(e["campexp"..id] or 0))
 local power=1+.0125*xp
 return {id=id,name=M.name(e,id),icon=M.icon(e,id,skin),count=total,roles=roles,skin=skin,kind=skin==4 and 2 or skin,experience=xp,initialTraining=training,
  melee=(a[3]*4+a[2]*4.5+a[4]*3)*power,ranged=a[1]*4*power,
  defense=(a[3]*6+a[2]*4+a[1]*2+a[4]*3)*power*(supports[2] and 1.12 or 1),
  speed=3.8*power*(supports[1] and 1.25 or 1),maxMorale=1+.10*(a[3]+a[2])/math.max(1,total),
  medical=supports[3] or false,engineer=supports[2] or false,drummer=supports[1] or false}
end
function M.units(s)
 local e=M.init(s);local out={}
 for id=1,6 do if e["active"..id]==1 then
  local u=M.stats(s,id);if u.count>0 then
   u.origin=u.skin;u.zone=math.min(id,4);u.eta=0;u.morale=u.maxMorale;out[#out+1]=u
  end
 end end
 return out
end
function M.arrange(b)
 local used={}
 for _,u in ipairs(b.units) do
  if u.eta==0 then local n=used[u.zone] or 0
   u.lane=(n==0 and 0 or (n%2==1 and 1 or -1)*math.ceil(n/2))*3.6
   used[u.zone]=n+1
  else u.lane=0 end
 end
end
return M
