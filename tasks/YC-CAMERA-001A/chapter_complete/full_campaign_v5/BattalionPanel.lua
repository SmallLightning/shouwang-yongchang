local D=require("Dora")
local UI=require("ImGui")
local T=require("ReadableType")
local M=require("Battalions")
return function(c,pane,button,k)
 local s=c.g.story;local e=M.init(s);local h=c.estateScene
 local edit=h.formationEdit or {id=1,slot=1};h.formationEdit=edit
 if e["active"..edit.id]~=1 then for i=1,6 do if e["active"..i]==1 then edit.id=i;break end end end
 local id=edit.id;local p,sp=M.pool(s);local stats=M.stats(s,id)
 local function btn(text,on,w,f,height)button(text,on,f,w*k,(height or 55)*k)end
 local function select(n)edit.id=n;edit.slot=1;edit.support=false;edit.buffer=nil;edit.message=nil end
 local function save()c.g:save() end
 pane("camp_roster",124,135,370,838,function()
  T.color(D.Color(0xffdfbc8b),"军务 · 乡勇营")
  for j=1,6 do if e["active"..j]==1 then
   btn(M.name(e,j).."##camp"..j,id==j,330,function()select(j)end)
  end end
  btn("新增乡勇营",false,330,function()local n=M.add(s);if n then select(n);save() else edit.message="最多编设六营" end end)
  btn("解编本营",false,330,function() if M.remove(s,id) then select(1);save() else edit.message="请保留一支有兵力的乡勇营" end end)
  if not edit.buffer then edit.buffer=D.Buffer(64);edit.buffer.text=M.name(e,id) end
  T.text("编辑营名")
  UI.SetNextItemWidth(320*k)
  UI.PushStyleVar("FramePadding",D.Vec2(9*k,8*k),function()
   UI.PushStyleColor("FrameBg",D.Color(0xff675749),function()UI.InputText("##camp_name",edit.buffer)end)
  end)
  btn("保存营名",false,330,function()if M.rename(s,id,edit.buffer.text) then save() else edit.message="营名可用一至八字" end end)
 end)
 pane("camp_grid",525,135,765,770,function()
  T.color(D.Color(0xffdfbc8b),M.name(e,id).." · 主战编制")
  T.text("三列纵队　每格最多六人")
  for i=1,9 do
   if (i-1)%3~=0 then UI.SameLine() end
   local role,n=M.slot(e,id,i)
   btn((role==0 and "空位" or M.roles[role].."排 "..n).."##cell"..i,not edit.support and edit.slot==i,218,function()edit.slot=i;edit.support=false end,75)
  end
  T.color(D.Color(0xffdfbc8b),"支援连")
  for i=1,3 do if i>1 then UI.SameLine() end
   local role=M.service(e,id,i)
   btn((M.support[role] or "待配属").."##support"..i,edit.support and edit.slot==i,218,function()edit.slot=i;edit.support=true end)
  end
  T.color(D.Color(0xffdfbc8b),edit.support and "支援库 · 选入当前格" or "兵力池 · 选入当前格")
  for j,name in ipairs(edit.support and M.support or M.roles) do
   if j%2==0 then UI.SameLine() end
   btn(name.." 余"..(edit.support and sp[j] or p[j]).."##assign"..j,false,319,function()
    if M.assign(s,id,edit.slot,j,edit.support) then edit.message=nil;save() else edit.message="本项无余量或已经配属，可先清空其他格" end
   end)
  end
  btn("清空此格 · 返还兵力",false,420,function()if M.assign(s,id,edit.slot,0,edit.support) then edit.message=nil;save() else edit.message="至少需要一排出战" end end)
 end)
 pane("camp_stats",1320,135,465,790,function()
  T.color(D.Color(0xffdfbc8b),"战团属性")
  local rows={{"总兵力",stats.count,54},{"近战杀伤",stats.melee,300},{"远程压制",stats.ranged,270},
   {"防线韧性",stats.defense,460},{"行军 H/s",stats.speed,6},{"组织上限 %",100*stats.maxMorale,110},{"精锐加成 %",stats.experience*1.25,25}}
  for _,row in ipairs(rows) do
   T.text(("%s　%.1f"):format(row[1],row[2]))
   UI.PushStyleColor("PlotHistogram",D.Color(0xffc89b63),function()
    UI.ProgressBar(math.min(1,row[2]/row[3]),D.Vec2(370*k,5*k),"")
   end)
  end
  T.color(D.Color(0xffdfbc8b),"可用预备池")
  T.text(("刀盾 %d　长枪 %d"):format(p[3],p[2]))
  T.text(("弓箭 %d　乡勇 %d"):format(p[1],p[4]))
  T.text(("鼓手 %d　工兵 %d　医护 %d"):format(sp[1],sp[2],sp[3]))
  T.wrap("刀盾在前，长枪居中，弓手在后。")
  if edit.message then T.wrap(edit.message) end
 end)
 pane("camp_close",1320,875,465,95,function()btn("收起军务",true,360,function()c.homeMenu=nil end)end)
end
