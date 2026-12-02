local E=require("Estate");local T=require("ReadableType")
return function(c,pane,button,k)
 local g=c.g;local s=g.story;local h=c.estateScene;local e=E.state(s);local menu=c.homeMenu
 local function btn(label,f)button(label,false,f,610*k,40*k,true)end
 local function act(label,cmd,i,v)btn(label,function()c:estateAction(cmd,i,v)end)end
 if require("V3Panels").draw(c,pane,button,k) then return end
 pane("estate_menu",1240,80,660,({plot=382,shop=924,restaurant=395,decor=610,raid=350,memory=620,drill=476})[menu],function()
  T.text(({plot="庭前菜畦",shop="家私百货铺",restaurant="永昌小馆",decor="布置家园",memory="记忆青石碑",drill="校场扩编",raid="城外哨报"})[menu]);T.text(("铜钱 %d　粮草 %d　行动力 %d"):format(e.coins,s.grain,s.ap))
  if menu=="plot" then local i=h.pick;local kind=e["plot"..i]
   if not kind then for j,n in ipairs(E.crops) do act(n.." · 播种　库存 "..(e["seed"..j] or 0),"plant",i,j) end
   elseif not e["ripe"..i] then act("给"..E.crops[kind].."浇水","water",i)
   elseif e.clock>=e["ripe"..i] then act("采收入行囊","harvest",i)
   else T.text(("距收获 %d 秒"):format(math.ceil(e["ripe"..i]-e.clock))) end
  elseif menu=="shop" then
   for j,n in ipairs(E.crops) do act(n.."种子 · 2 文","buySeed",j) end
   act("鲜鱼 · 2 文","fish");act("面粉 · 2 文","flour")
   for j,n in ipairs(E.furniture) do act(n.." · 5 文","buyFurn",j) end
  elseif menu=="restaurant" then
   T.wrap(E.guests[e.guest].."："..E.lines[e.guest]);local r=E.recipes[e.order]
   T.wrap("今日想吃"..r[1].."。备料："..E.crops[r[2]]..(e.order==1 and "、鲜鱼" or e.order==2 and "、面粉" or ""))
   act("烹制"..r[1].."　收 "..r[3].." 文","cook",e.order)
  elseif menu=="decor" then
   T.text(("格 %d / 16　%s × %d　朝向 %d°"):format(h.cell,E.furniture[h.piece],e["furn"..h.piece] or 0,h.rot*90))
   btn("换一件家具",function()h.piece=h.piece%#E.ids+1 end)
   btn("向前一格",function()h.cell=h.cell%16+1 end);btn("退后一格",function()h.cell=(h.cell+14)%16+1 end)
   btn("旋转九十度",function()h.rot=(h.rot+1)%4 end);act("放置到预览位置","place",h.cell,{id=h.piece,rot=h.rot});act("收回格中家具","recover",h.cell)
  elseif menu=="drill" then
   for i,n in ipairs({"弓队","枪队","刀盾队","预备队"}) do btn(n.."扩编一人 · 1 AP、1 粮",function()
    if s.ap<=0 or s.grain<=0 or (e["train"..i] or 0)>=8 then h.message="训练名额或资源不足";return end
    s.ap=s.ap-1;s.grain=s.grain-1;e["train"..i]=(e["train"..i] or 0)+1;g:save();h.message=n.."扩编完成"
   end) end
  elseif menu=="memory" then
   for j=1,4 do btn("重温第 "..j.." 章",function()c:memoryEntry("chapter"..j) end) end
   btn("宁村来客 · 民俗回忆",function()c:memoryEntry("folk")end);btn("守堡挑战",function()c:memoryEntry("challenge")end)
  elseif menu=="raid" then
   btn("交由乡兵自行击退",function()c:estateAction("delegate");c.homeMenu=nil end)
   btn("亲自出战",function()e.raid=nil;e.nextRaid=e.clock+150;c:memoryEntry("challenge")end)
  end
  if h.message then T.text(h.message) end;btn("收起 [Esc]",function()c.homeMenu=nil;h.message=nil end)
 end)
end