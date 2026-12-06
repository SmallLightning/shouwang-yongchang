local D=require("Dora")
local A,K=D.App,D.Keyboard
local Story=require("story")
local Formation=require("Battalions")
local Icons=require("ArtIcons")

return function(out,hardware)
 local log={}
 local function record(text)
  log[#log+1]=text
  D.Content:save(out.."/checks.txt",table.concat(log,"\n"))
 end
 local c=require("CamCampaign").new(record,out.."/followup.sav")
 local listenForF=false
 local function frame(input)
  local q={dx=0,dy=0,wheel=0,right=0,forward=0}
  for k,v in pairs(input or {}) do q[k]=v end
  D.sleep()
  local pressed=listenForF and K:isKeyDown("F")
  if pressed then q.interact=true end
  local state=c.g.uiState
  state.auditActions={};state.auditRects={};state.auditClipped={}
  c:tick(.05,q,true)
  return pressed
 end
 local function waitFor(fn,label)
  for _=1,240 do
   local value=fn();if value then return value end
   frame()
  end
  error("timed out: "..label)
 end
 local function action(id)
  return waitFor(function()return c.g.uiState.auditActions[id]end,id)
 end
 local function button(prefix)
  for id,r in pairs(c.g.uiState.auditRects) do
   if id:sub(1,#prefix)==prefix then return id,r end
  end
  for id,r in pairs(c.g.uiState.auditClipped) do
   if id:sub(1,#prefix)==prefix then error("clipped control: "..id.." ["..table.concat(r,", ").."]") end
  end
  error("missing visible control: "..prefix)
 end
 local function checkRow(prefixes)
  local last
  for _,prefix in ipairs(prefixes) do
   local _,r=button(prefix)
   assert(r[1]>=0 and r[2]>=0 and r[3]<=A.visualSize.width+1 and r[4]<=A.visualSize.height+1,prefix)
   if last then
    assert(last[3]<=r[1]+1 and math.abs(last[2]-r[2])<2,"overlap or unaligned row: "..prefix)
   end
   last=r
  end
 end
 local function shot(id)
  for _=1,4 do frame() end
  A:saveScreenshot(out.."/"..id..".tga");D.sleep(.14)
 end
 local function chapter(step)
  c:title()
  c:selectChapter(step<15 and "chapter1" or step<21 and "chapter2" or step<27 and "chapter3" or "chapter4")
  local s=c.g.story
  local node=Story.nodes[step]
  s.step,s.day,s.grain,s.optional.spotSkip=step,node[1],3,true
  s.page="探索";s.name="顾溯川";c.g.uiState.titleConfirm=nil
  c.calendarDay=s.day
  frame({skip=true})
  local p=c.g:target(node[2]).point
  c.g.map.x,c.g.map.y,c.g.map.z=p[1]-.9,p[2]+.24,c.g.map:elevation(p[1]-.9,p[2]+.24)
  c.choiceKey="main"
  frame()
  return s
 end
 local function enter(step,startByF,saveShot)
  local s=chapter(step)
  local session=c.tactics.session
  assert(Formation.setIcon(s,1,"emblem_fire"))
  if startByF and hardware then
   listenForF=true
   D.Content:save(out.."/hardware-ready.txt",tostring(step))
   local count,untilTime=0,A.runningTime+16
   while A.runningTime<untilTime and not c.tactics.b do
    if frame() then count=count+1 end
   end
   assert(count>=2 and c.tactics.b,"Windows F edges did not reach deployment: "..count)
   for _=1,24 do if frame() then count=count+1 end end
   listenForF=false
   record(("PASS Windows SDL F key-down edges at step %d during dialogue and deployment: %d"):format(step,count))
  else
   for _=1,6 do
    frame({interact=true});if s.page=="交谈" then break end
    frame()
   end
   assert(s.page=="交谈","F did not open dialogue at step "..step)
   waitFor(function()return c.g.uiState.talkVisible and not c.h.dir.active end,"settled dialogue")
   if saveShot then shot("day2-dialogue") end
   for _=1,12 do frame({interact=true});frame() end
  end
  local t=c.tactics
  local b=assert(t.b,"F did not reach deployment at step "..step)
  assert(s.step==step and s.battle==b and b.phase=="部署" and b.wave==1 and b.orders==2)
  assert(t.session==session+1,"a single conversation created more than one battle")
  assert(b.units[1].icon=="emblem_fire")
  return s,b
 end

 local ok,err=xpcall(function()
  A.fullScreen=false;A.winSize=D.Size(1920,1080);D.sleep(.55)
  local s,b=enter(12,true,not hardware)
  assert(c.g:save())
  local raw=D.Content:load(c.g.savePath)
  local decoded=assert(Story.decode(raw:match("^[^\n]*")))
  assert(Formation.units(decoded)[1].icon=="emblem_fire")
  local unknown=raw:match("^[^\n]*"):gsub("campicon1=emblem_fire","campicon1=unknown_badge")
  assert(Formation.units(assert(Story.decode(unknown)))[1].icon=="unit_shield")
  record("PASS Day 2 夜间防守: repeated F enters exactly one deployment; emblem persisted in the checkpoint")
  for _,step in ipairs({6,13,17,18,23,25,29}) do
   enter(step,step==18)
   record("PASS F dialogue-to-deployment step "..step.." day "..c.g.story.day)
  end

  local old=Story.new();old:advanceIntro();old:advanceIntro();old:advanceIntro("旧存档")
  Formation.init(old)
  assert(Story.decode(old:encode(10,10)))
  assert(not Formation.setIcon(old,1,"wrong_icon"))
  local skins={}
  for _,u in ipairs(Formation.units(old)) do skins[u.skin]=true end
  assert(skins[1] and skins[2] and skins[3] and skins[4],"unbalanced default banners")
  assert(Formation.setIcon(old,1,"emblem_drum"))
  old.day=8
  assert(Formation.units(old)[1].count==36 and Formation.units(old)[1].icon=="emblem_drum","cosmetic edit froze troop growth")
  record("PASS legacy save without campicon, four default skins, invalid badge rejected and icon-only edit preserves day-based growth")
  for _,name in ipairs({"emblem_fort","emblem_banner","emblem_fire","emblem_drum"}) do
   local img=Icons.add(D.Director.ui,name,64)
   assert(img.width==64 and img.height==64)
   img:removeFromParent()
  end

  s,b=enter(12)
  local t=c.tactics
  assert(Formation.add(s)==5 and Formation.train(s,5,1))
  assert(Formation.add(s)==6 and Formation.train(s,6,2))
  assert(t:refreshFormation() and #b.units==6)
  for _,width in ipairs({1280,1920,2560}) do
   A.winSize=D.Size(width,width*9/16);D.sleep(.55);assert(A.bufferSize.width==width)
   frame()
   checkRow({"切换视角 [V]","军务 · 编队##deployment"})
   local _,e=button("军务 · 编队##deployment")
   assert(e[1]>810*c.g.uiState.view.k,"formation intersects with war briefing")
   button("查看主角")
   button("◀ 编队 1 / 2")
   if width==1920 then shot("deployment-page-1") end
   action("军务 · 编队##deployment")();frame()
   for i=1,8 do action(Formation.emblemNames[i].."##emblem"..i) end
   checkRow({"重盾##emblem1","长枪##emblem2","劲弩##emblem3","乡旗##emblem4"})
   checkRow({"铁堡##emblem5","战旗##emblem6","烈火##emblem7","战鼓##emblem8"})
   local _,clear=button("清空此格")
   local _,lastPool=button("乡勇 余")
   assert(lastPool[4]+1<clear[2],"pool overlaps clear button")
   button("+3 弓箭")
   action("战鼓##emblem8")();frame()
   assert(b.units[1].icon=="emblem_drum")
   assert(Icons.forButton({id="test##s1",label=b.units[1].name},b)=="emblem_drum")
   local restored=assert(Story.decode(D.Content:load(c.g.savePath):match("^[^\n]*")))
   assert(Formation.units(restored)[1].icon=="emblem_drum")
   if width==2560 then shot("battalion-emblems") end
   action("收起军务")();frame()
   local id=button("◀ 编队 1 / 2");action(id)();frame()
   button("◀ 编队 2 / 2")
   if width==1920 then shot("deployment-page-2") end
   action((button("◀ 编队 2 / 2")))();frame()
  end
  assert(t:command("fold"))
  waitFor(function()return t.foldAmount==1 end,"folded observation")
  button("开始本波");shot("folded-overview")
  assert(t:command("zone",2) and t:command("move"))
  frame();button("确认调动");shot("troop-order")
  assert(t:command("cancel"));frame()
  frame({start=true});assert(b.phase=="交战")
  for _=1,10 do frame({interact=true});frame() end
  checkRow({"1","2","3","4","5","6","V 切换视角","援护"})
  for n=1,6 do
   local found=false
   for _,ink in ipairs(c.g.uiState.buttonInk) do
    if ink.id==tostring(n) then
     assert(ink.meta.icon==b.units[n].icon and ink.drawn.lines[1].text==tostring(n),"clipped live squad number "..n)
     found=true;break
    end
   end
   assert(found,"live squad shortcut is missing")
  end
  shot("battle-live")
  record("PASS 720p/1080p/1440p formation, 8 emblem slots, paging, deployment, folded overview, order dialog and six live controls")
 end,debug.traceback)
 c:close()
 assert(ok,err)
end
