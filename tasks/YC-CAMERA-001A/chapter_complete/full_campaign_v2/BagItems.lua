local B={}
local function inventory(s)
    local items={}
    local function add(name,cat,qty,desc,special)
        if qty>0 then items[#items+1]={name=name,cat=cat,qty=qty,desc=desc,special=special,quality=cat,dropReason="保留于章节进度",source="第一章"} end
    end
    add("残时玉","任务物品",1,"断环青玉。交战时每波可回溯一次，重新部署本地防线。",true)
    add("粮草","粮食",s.grain,"搬粮、乡里互助所得的现有粮草。")
    add("粮袋","任务物品",s.carrying and 1 or 0,"任务物品 · 1 袋，送到粮仓后交给仓管。")
    local wood=0
    for day=1,s.day do if s.optional[day.."smith"] then wood=wood+1 end end
    add("铺中木料","材料",wood,"整理铁匠铺所得。")
    add("河道情报","任务物品",s.step>10 and 1 or 0,"已将河岸侦察消息报给王氏。")
    add("修好的器具","装备",s.step>9 and 1 or 0,"交由乡兵使用。")
    add("筑堡木石","材料",s.materials or 0,"已登记入库的木石批次，影响施工进度。")
    add("宁村汤和信俗","任务物品",s.optional.folk and 1 or 0,"宁村来客讲述 · 文化图鉴已解锁。")
    if s.estate then for j,n in ipairs(require("Estate").crops) do add(n,"粮食",s.estate["food"..j] or 0,"庭院采收。") end end
    return items
end
B.list=inventory
function B.watch(g)
 local s=g.story
 local prev=g.bagSnapshot
 local wood=0;for day=1,s.day do if s.optional[day.."smith"] then wood=wood+1 end end
 local stock=s.estate and table.concat({s.estate.food1 or 0,s.estate.food2 or 0,s.estate.food3 or 0},",") or ""
 if prev and prev.stock==stock and prev.story==s and prev.grain==s.grain and prev.step==s.step and prev.carry==s.carrying and prev.wood==wood and prev.materials==s.materials then return end
 local nextState={stock=stock,story=s,grain=s.grain,step=s.step,carry=s.carrying,wood=wood,materials=s.materials,counts={}}
 local notify=prev and prev.story==s and s.step>=prev.step and s.step<=prev.step+1
 if not notify then g.receipts={};g.itemToast=0;g.toastItem=nil end
 for _,item in ipairs(inventory(s)) do
  nextState.counts[item.name]=item.qty
  local gain=item.qty-(prev and prev.counts[item.name] or 0)
  if notify and gain>0 then g.receipts[#g.receipts+1]={name=item.name,qty=gain} end
 end
 g.bagSnapshot=nextState
end
function B.update(g)
 B.watch(g)
 if (g.itemToast or 0)<=0 and #g.receipts>0 then
  g.toastItem=table.remove(g.receipts,1);g.itemToast=2.8
 end
end
return B
