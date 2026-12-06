local D=require("Dora");local UI=require("ImGui");local T=require("ReadableType")
local E=require("Estate");local studio=require("HomeStudio");local stories=require("VillageStories")
local P={}
function P.draw(c,pane,button,k)
 local h=c.estateScene;local e=E.state(c.g.story);local menu=c.homeMenu
 local function btn(text,fn,w,on)button(text,on or false,fn,(w or 600)*k,43*k,true) end
 if menu=="formation" then require("BattalionPanel")(c,pane,button,k);return true end
 if menu=="shop" then
  pane("home_shop",1240,80,660,835,function()
   T.color(D.Color(0xffdfbc8b),"家私百货　·　"..e.coins.." 文")
   for j,name in ipairs(E.crops) do btn(name.."种子　2 文",function()c:estateAction("buySeed",j)end,185);if j<3 then UI.SameLine() end end
   btn("鲜鱼　2 文",function()c:estateAction("fish")end,200);UI.SameLine();btn("面粉　2 文",function()c:estateAction("flour")end,200)
   UI.SameLine();btn("江蟹　2 文",function()c:estateAction("crab")end,180)
   T.text(("木作五文　雅致 %d　民心 %d"):format(E.elegance(e),e.favor or 0))
   for j,name in ipairs(E.furniture) do btn(name..(j==13 and (e.rank or 0)<2 and " · 雅致九解锁" or ""),function()c:estateAction("buyFurn",j)end,270);if j%2==1 then UI.SameLine() end end
   btn("收起",function()c.homeMenu=nil end,180)
  end);return true
 elseif menu=="decor" then
  pane("garden_tray",180,894,1570,178,function()
   for j,set in ipairs(studio.groups) do if j>1 then UI.SameLine() end;btn(set[1],function()h.category=j;h.piece=set[2][1];h.moveFrom=nil end,207,(h.category or 1)==j) end
   UI.SameLine();btn("收回",function()studio.furn(c,"recover")end,136);UI.SameLine();btn("撤销",function()studio.furn(c,"undo")end,136);UI.SameLine();btn("保存退出",function()if studio.save(c) then c.homeMenu=nil end end,172)
   for n,id in ipairs(studio.groups[h.category or 1][2]) do if n>1 then UI.SameLine() end;btn(E.furniture[id].." ×"..(e["furn"..id] or 0),function()h.piece=id;h.moveFrom=nil end,180,h.piece==id) end
   T.text(h.message or (h.moveFrom and "移动家具" or "点击放置或选取家具").."　R 旋转　WASD 平移　右键环视　滚轮缩放")
  end);return true
 elseif menu=="restaurant" then
  pane("kitchen",1240,80,656,640,function()
   T.color(D.Color(0xffdfbc8b),"永昌小馆　·　"..E.guests[e.guest])
   T.text(("家园雅致 %d　乡邻民心 %d　铜钱 %d"):format(E.elegance(e),e.favor or 0,e.coins))
   if not h.cooking then
    for index,id in ipairs({1,2,5,6}) do
     local dish=E.recipes[id];local ready=(e.rank or 0)>=(dish[5] or 0)
     btn(dish[1]..(ready and "" or " · 雅致"..(id==5 and 3 or 9)),function()if ready then e.order=id;c.g:save() end end,294,id==e.order)
     if index%2==1 then UI.SameLine() end
    end
   end
   local order=h.cooking
   if not order then local recipe=E.recipes[e.order];T.wrap(E.lines[e.guest]);T.text("今日点菜　"..recipe[1]);T.text("备料　"..E.crops[recipe[2]]..(({fish="、鲜鱼",flour="、面粉",crab="、江蟹"})[recipe[4]] or ""))
    btn("配料入锅 · "..recipe[1],function()studio.cook(c,"ingredients",e.order)end)
   elseif order.stage=="fire" then
    T.text("金刻线间出锅　·　空格或点击");UI.Dummy(D.Vec2(430*k,49*k));btn("收火出锅",function()studio.cook(c,"fire")end)
   else T.color(D.Color(0xffdfbc8b),(order.gold and "珍品" or "佳品").."　"..E.recipes[order.id][1]);btn("摆盘上菜",function()studio.cook(c,"serve")end) end
   if h.message then T.wrap(h.message) end
   btn("观景 · "..({"随时流转","晨光","正午","黄昏","夜市"})[(e.sky or 0)+1],function()e.sky=((e.sky or 0)+1)%5;c.g:save() end,280);UI.SameLine()
   btn("离开灶台",function()c.homeMenu=nil end,255)
  end);return true
 elseif menu=="paper" then
  pane("dispatch_sheet",760,798,430,86,function()
   UI.SetCursorPosX(20*k);button("收好信笺",false,function()c.homeMenu=nil end,360*k,43*k,false)
  end);return true
 elseif menu=="board" or menu=="branch" then
  pane("village_board",1240,80,656,476,function()
   T.color(D.Color(0xffdfbc8b),menu=="board" and "水乡告示栏" or stories.jobs[h.pick][1])
   if menu=="board" then for j,v in ipairs(stories.jobs) do local state=e["job"..j] or 0
    btn(v[1].."　"..({"揭榜","已应约","已结","已结"})[state+1],function()
     if state==0 and not stories.accept(c,j) then h.message="暂未能记下这条委托。";return end
     h.message=v[3]
    end)
   end else local j=h.pick;T.wrap(stories.jobs[j][3]);if e["job"..j]==1 then for k,opt in ipairs(stories.jobs[j][4]) do btn(opt[1],function()stories.choose(c,j,k)end) end end end
   if h.message then T.wrap(h.message) end;btn("收起",function()c.homeMenu=nil end)
  end);return true
 end
end
return P
