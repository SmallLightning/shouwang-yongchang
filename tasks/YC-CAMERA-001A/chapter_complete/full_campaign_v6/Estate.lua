local E={}
E.crops={"水乡青菜","稻谷","瓯柑"}
E.furniture={"方桌","单凳","木箱","屏风","灯笼","太师椅","书架","茶案","花盆","石桌石凳","石榴盆景","荷花缸","荷影宫灯"}
E.ids={"table","stool","crate","screen","lamp","chair","shelf","tea","pot","stone","bonsai","lotus","palace-lamp"}
E.guests={"老船家","王叔杲","宁村来客","铁匠","石匠"}
E.lines={"船靠稳了，今日来尝口鲜。","屋檐下又闻到饭香了。","这一盏茶，叫我想起宁村。","炉子熄了，我来吃顿热的。","合拢的石缝又窄了些，你去看过么？"}
E.recipes={{"永昌鱼丸",1,7,"fish"},{"温州麦饼",2,6,"flour"},{"瓯柑茶",3,8},{"清炒时蔬",1,5},{"金脆灯盏糕",2,11,"flour",1},{"鲜腌江蟹生",1,14,"crab",2}}
function E.elegance(h)
 local value,seen=0,{}
 for key,id in pairs(h) do if key:match("^cell%d+$") then
  value=value+(seen[id] and 1 or 3);seen[id]=true
 end end
 return value
end
function E.milestone(h)
 local score=E.elegance(h);h.rank=math.max(h.rank or 0,score>=9 and 2 or score>=3 and 1 or 0)
 return h.rank
end
function E.state(s)
 if not s.estate then s.estate={coins=18,clock=0,nextRaid=100,guest=1,order=4,seed1=2,seed2=1,seed3=1,fish=1,flour=1} end
 return s.estate
end
function E.pack(s)
 if not s.estate then return "" end
 local a={}
 for k,v in pairs(s.estate) do
  if k:match("^campname[1-6]$") or k:match("^campicon[1-6]$") then
   if type(v)=="string" and v:match("^[^;|\r\n]+$") then a[#a+1]=k.."="..v end
  else
   a[#a+1]=k.."="..math.floor(v*100+.5)
  end
 end
 table.sort(a);return table.concat(a,";")
end
function E.unpack(s,txt)
 if txt=="" then return true end
 local h,legacyInventory={},{}
 local function number(v)
  local n=tonumber(v)
  return n%100==0 and n//100 or n/100
 end
 for term in txt:gmatch("[^;]+") do
  local k,v=term:match("^(%a+%d*)=([^;|]+)$")
  if k then
   if k:match("^campname[1-6]$") then h[k]=v
   elseif k:match("^campicon[1-6]$") then
    if v:match("^[a-z_]+$") then h[k]=v end
   elseif v:match("^%d+$") then h[k]=number(v)
   else return false end
  else
   -- Older decoders produced float IDs. Returning furniture or harvesting
   -- after a reload could add stock at keys such as furn1.0 or food2.0.
   k,v=term:match("^(%a+%d+)%.0=(%d+)$")
   if not k then return false end
   local furniture=tonumber(k:match("^furn(%d+)$"))
   local crop=tonumber(k:match("^food(%d+)$"))
   if not (furniture and furniture>=1 and furniture<=#E.ids or crop and crop>=1 and crop<=#E.crops) then return false end
   legacyInventory[k]=(legacyInventory[k] or 0)+number(v)
  end
 end
 for k,v in pairs(legacyInventory) do h[k]=(h[k] or 0)+v end
 if not h.coins or not h.clock or not h.nextRaid then return false end
 s.estate=h
 return true
end
function E.act(s,k,i,v)
 local h=E.state(s)
 local function count(key,n)h[key]=(h[key] or 0)+n end
 if k=="plant" then
  if h["plot"..i] or (h["seed"..v] or 0)<1 then return false end
  count("seed"..v,-1);h["plot"..i]=v
 elseif k=="water" then
  if not h["plot"..i] or h["ripe"..i] then return false end;h["ripe"..i]=h.clock+22
 elseif k=="harvest" then
  if not h["ripe"..i] or h.clock<h["ripe"..i] then return false end
  count("food"..h["plot"..i],1);h["plot"..i]=nil;h["ripe"..i]=nil
 elseif k=="buySeed" or k=="buyFurn" or k=="fish" or k=="flour" or k=="crab" then
  if k=="buyFurn" and i==13 and E.milestone(h)<2 then return false end
  local cost=k=="buyFurn" and 5 or 2;if h.coins<cost then return false end
  h.coins=h.coins-cost;count(k=="buySeed" and "seed"..i or k=="buyFurn" and "furn"..i or k,1)
 elseif k=="cook" then
  local r=E.recipes[i];if not r or (h.rank or 0)<(r[5] or 0) then return false end;local key="food"..r[2];local extra=r[4]
  if h.order~=i or (h[key] or 0)<1 or extra and (h[extra] or 0)<1 then return false end
  count(key,-1);if extra then count(extra,-1) end;count("coins",r[3]);h.guest=math.random(#E.guests);h.served=i;count("favor",1);h.order=math.random(4+(h.rank or 0))
 elseif k=="place" then
  if h["cell"..i] or (h["furn"..v.id] or 0)<1 then return false end
  count("furn"..v.id,-1);h["cell"..i]=v.id;h["rot"..i]=v.rot;E.milestone(h)
 elseif k=="recover" then
  if not h["cell"..i] then return false end;count("furn"..h["cell"..i],1);h["cell"..i]=nil;h["rot"..i]=nil
 elseif k=="delegate" then
  if h.raid~=1 then return false end;h.raid=2;h.returnAt=h.clock+6
 else return false end
 return true
end
return E
