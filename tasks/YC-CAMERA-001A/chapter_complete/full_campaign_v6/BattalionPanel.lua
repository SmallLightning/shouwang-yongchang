local D=require("Dora")
local UI=require("ImGui")
local T=require("ReadableType")
local M=require("Battalions")
return function(c,pane,button,k)
 local s=c.g.story;local e=M.init(s);local h=c.estateScene
 local edit=h.formationEdit or {id=1,slot=1};h.formationEdit=edit
 if e["active"..edit.id]~=1 then for i=1,6 do if e["active"..i]==1 then edit.id=i;break end end end
 local id=edit.id;local p,sp=M.pool(s);local stats=M.stats(s,id)
 local function btn(text,on,w,f,height,icon)
  button(text,on,f,w*k,(height or 55)*k,icon~=nil,false,icon and {icon=icon})
 end
 local unitIcons=require("ArtIcons").units
 local serviceIcons={"emblem_drum","emblem_fire","basket"}
 local function select(n)
  if edit.editor then edit.editor:focus(false) end
  edit.id=n;edit.slot=1;edit.support=false;edit.namedId=nil;edit.message=nil
 end
 local function save(refresh)
  if refresh~=false and c.tactics.b then assert(c.tactics:refreshFormation()) end
  c.g:save()
 end
 pane("camp_roster",124,118,370,865,function()
  T.color(D.Color(0xffdfbc8b),"军务 · 乡勇营")
  for j=1,6 do if e["active"..j]==1 then
   btn(M.name(e,j).."##camp"..j,id==j,330,function()select(j)end,40,M.icon(e,j))
  end end
  UI.Separator()
  T.color(D.Color(0xffdfbc8b),"营务管理")
  btn("新增营",false,160,function()local n=M.add(s);if n then select(n);save();edit.message="空营已建。配属兵力后即可出战。" else edit.message="最多编设六营" end end,46,"emblem_banner")
  UI.SameLine()
  btn("解编营",false,160,function() if M.remove(s,id) then select(1);save() else edit.message="请保留一支有兵力的乡勇营" end end,46,"weapon")
  edit.editor=edit.editor or require("NameEditor").new()
  local editor=edit.editor
  if edit.namedId~=id then editor.value=M.name(e,id);editor.cursor=utf8.len(editor.value);edit.namedId=id end
  T.color(D.Color(0xffdfbc8b),"编辑营名（1–8字）")
  UI.InvisibleButton("##camp_name",D.Vec2(330*k,48*k))
  local a,b=UI.GetItemRectMin(),UI.GetItemRectMax()
  local state=c.g.uiState
  if UI.IsItemClicked() then
   editor:focus(true)
   local x=(UI.GetMousePos().x-a.x)/k-10
   editor.cursor=0
   for _,j in utf8.codes(editor.value) do
    local nextChar=utf8.offset(editor.value,editor.cursor+2) or #editor.value+1
    if require("VoxelStyle").width(editor.value:sub(1,nextChar-1),27)>x then break end
    editor.cursor=editor.cursor+1
   end
  end
  if editor.active then D.Keyboard:updateIMEPosHint(D.Vec2(a.x+10*k,b.y)) end
  local enter=editor:tick()
  local prefix,suffix=editor:parts()
  local caret=editor.active and math.floor(D.App.runningTime*2)%2==0 and "│" or ""
  state.buttonInk[#state.buttonInk+1]={id="##camp_name",label=prefix..caret..suffix,
   x=a.x,y=a.y,w=b.x-a.x,h=b.y-a.y,hot=UI.IsItemHovered(),selected=editor.active,left=true}
  if state.auditRects then state.auditRects["##camp_name"]={a.x,a.y,b.x,b.y} end
  local function saveName()
   if M.rename(s,id,editor.value) then
    editor:focus(false);editor.value=M.name(e,id);editor.cursor=utf8.len(editor.value);edit.message="已保存营名";save()
   else edit.message="营名可用一至八字" end
  end
  if enter then saveName() end
  btn("保存营名",true,330,saveName,44,"codex")
  T.color(D.Color(0xffdfbc8b),"可用预备池")
  T.text(("刀盾 %d　长枪 %d"):format(p[3],p[2]))
  T.text(("弓箭 %d　乡勇 %d"):format(p[1],p[4]))
  T.text(("鼓手 %d　工兵 %d　医护 %d"):format(sp[1],sp[2],sp[3]))
 end)
 pane("camp_grid",525,118,765,616,function()
  T.color(D.Color(0xffdfbc8b),M.name(e,id).." · 主战编制")
  T.text("三列纵队　每格最多六人")
  for i=1,9 do
   if (i-1)%3~=0 then UI.SameLine() end
   local role,n=M.slot(e,id,i)
   btn((role==0 and "空位" or M.roles[role].."排 "..n).."##cell"..i,not edit.support and edit.slot==i,218,function()edit.slot=i;edit.support=false end,60,unitIcons[role])
  end
  T.color(D.Color(0xffdfbc8b),"支援连")
  for i=1,3 do if i>1 then UI.SameLine() end
   local role=M.service(e,id,i)
   btn((M.support[role] or "待配属").."##support"..i,edit.support and edit.slot==i,218,function()edit.slot=i;edit.support=true end,45,serviceIcons[role])
  end
  T.color(D.Color(0xffdfbc8b),"营旗图标 · 点击更换")
  local curIcon=M.icon(e,id,stats.skin)
  for idx,em in ipairs(M.emblems) do
   if (idx-1)%4~=0 then UI.SameLine() end
   btn(M.emblemNames[idx].."##emblem"..idx,curIcon==em,162,function()
    if M.setIcon(s,id,em) then edit.message="已更换营旗图标";save() end
   end,39,em)
  end
 end)
 pane("camp_pool",525,747,765,237,function()
  T.color(D.Color(0xffdfbc8b),edit.support and "支援库 · 选入当前格" or "兵力池 · 选入当前格")
  local poolIcons=edit.support and serviceIcons or unitIcons
  for j,name in ipairs(edit.support and M.support or M.roles) do
   if j%2==0 then UI.SameLine() end
   btn(name.." 余"..(edit.support and sp[j] or p[j]).."##assign"..j,false,332,function()
    if M.assign(s,id,edit.slot,j,edit.support) then edit.message=nil;save() else edit.message=edit.support and "本项无余量或已经配属，可先清空其他格" or "可征募新兵，或清空其他格返还兵力" end
   end,44,poolIcons[j])
  end
  btn("清空此格 · 返还兵力",false,420,function()if M.assign(s,id,edit.slot,0,edit.support) then edit.message=nil;save() else edit.message="至少需要一排出战" end end,46,"crate")
 end)
 pane("camp_stats",1320,118,465,495,function()
  T.color(D.Color(0xffdfbc8b),"战团属性")
  local rows={{"总兵力",stats.count,54},{"近战杀伤",stats.melee,300},{"远程压制",stats.ranged,270},
   {"防线韧性",stats.defense,460},{"行军速度",stats.speed,6},{"组织上限 %",100*stats.maxMorale,110},{"精锐加成 %",stats.experience*1.25,25}}
  for _,row in ipairs(rows) do
   T.text(("%s　%.1f"):format(row[1],row[2]))
   UI.PushStyleColor("PlotHistogram",D.Color(0xffc89b63),function()
    UI.ProgressBar(math.min(1,row[2]/row[3]),D.Vec2(370*k,5*k),"")
   end)
  end
 end)
 pane("camp_drill",1320,622,465,248,function()
  T.icon("emblem_banner",36*k)
  UI.SameLine(0,8*k)
  T.color(D.Color(0xffdfbc8b),"征募扩编 · 直接加兵")
  T.icon("guide",26*k)
  UI.SameLine(0,6*k)
  T.text(("行动力 -1　余%d"):format(s.ap))
  UI.SameLine(0,14*k)
  T.icon("grain",26*k)
  UI.SameLine(0,6*k)
  T.text(("粮草 -1　余%d"):format(s.grain))
  local canTrain=s.ap>=1 and s.grain>=1
  for kind,role in ipairs(M.roles) do
   if kind%2==0 then UI.SameLine() end
   local available=canTrain and (e["train"..kind] or 0)<8
   btn("+3 "..role.."##train"..kind,available,195,function()
    local joined,reserve=M.train(s,id,kind)
    if joined then
     edit.message=("%s扩编：本营 +%d，兵力池 +%d"):format(role,joined,reserve);save()
    else edit.message="训练名额或行动力/粮草不足" end
   end,44,unitIcons[kind])
  end
  if edit.message then T.wrap(edit.message) end
 end)
 pane("camp_close",1320,878,465,95,function()btn("收起军务",true,360,function()
  if edit.editor then edit.editor:focus(false) end;c.homeMenu=nil
 end,52,"map")end)
end
