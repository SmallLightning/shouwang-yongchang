local D=require("Dora")
local S={}
local names={"乡土初识","烽火乡关","石筑永昌","百年守望","记忆长存"}
local function path(g,n)
 assert(type(n)=="number" and n>=1 and n<=5 and n%1==0)
 return D.Path(g.savePath:gsub("[^/\\]+$",""),"campaign-v5-slot"..n..".sav")
end
function S.cards(g)
 local cards={}
 for i=1,5 do
  local file=path(g,i)
  local raw=D.Content:exist(file) and D.Content:load(file)
  local s=raw and require("story").decode(raw:match("^[^\r\n]+"))
  if s then
   local chapter=s.day<=3 and 1 or s.day<=5 and 2 or s.day<=7 and 3 or s.day<=9 and 4 or 5
   local stamp=(s.estate or {}).savedat
   cards[i]=("%s · %s  |  第 %d 日  |  %s"):format(names[chapter],s.name,s.day,stamp and os.date("%m-%d %H:%M",math.floor(stamp)) or "早期检查点")
  else cards[i]=raw and "损坏的存档" or "空位" end
 end
 return cards
end
function S.use(g,n,write)
 local previous=g.savePath
 local target=path(g,n)
 if write and (g.story.name=="" or g.story.battle or g.story.reviewPending) then return false end
 g.savePath=target
 local ok,result=pcall(function()
  if write then g:save();return D.Content:exist(target) end
  return g:restore()
 end)
 g.savePath=previous
 if not ok or not result then return false end
 return true
end
return S