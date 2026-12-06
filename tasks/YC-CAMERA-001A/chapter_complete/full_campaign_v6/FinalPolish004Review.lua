local D=require("Dora")
local A=D.App
return function(out)
 local function save(name,data) assert(D.Content:save(out.."/"..name,data)) end
 local lines={}
 local function pass(line)
  lines[#lines+1]="PASS "..line
  save("checks.txt",table.concat(lines,"\n"))
 end
 local c=require("CamCampaign").new(function()end,D.Path(out,"final-polish.sav"))
 local q={wheel=0,dx=0,dy=0,right=0,forward=0}
 local function frames(count)
  for _=1,count or 1 do
   D.sleep()
   c.g.uiState.auditRects={};c.g.uiState.auditActions={}
   c:tick(math.min(.08,A.deltaTime),q,true)
  end
 end
 local function untilAction(id)
  for _=1,180 do
   frames()
   local f=c.g.uiState.auditActions[id]
   if f then return f end
  end
  error("missing live control: "..id)
 end
 local function shot(id)
  frames(2);A:saveScreenshot(out.."/"..id..".tga");frames(3)
 end
 local ok,err=xpcall(function()
  for _,name in ipairs({
   "ActionMouse","BattalionPanel","Battalions","BattleCatalogModels","BattleField","BattleHUD","BattleTactics",
   "CamCampaignRun","CamChapterPanel","CampaignBook","CampaignWorld","ChapterIntegration","CombatPeople",
   "EstatePanel","Homestead","OverviewLOD","Spotlight","UISettings","WorldStepTwoReview","battle","voxel_ui_layer",
  }) do
   assert(load(assert(D.Content:load(name..".lua")),name))
  end
  pass("all changed Lua modules parsed by native Lua")
  local prep=c.g.uiState.settings
  assert(prep.resFull==nil)
  prep:beginDisplay()
  assert(prep.firstDisplay)
  untilAction("确认并进入游戏")
  shot("display-first")
  local i=prep:defaultResIndex()
  assert(prep:request(i))
  frames(4)
  prep.pending.deadline=A.totalTime-.01
  frames(3);assert(not prep.pending and prep.firstDisplay)
  assert(prep:request(i))
  untilAction("确认并进入游戏")()
  frames(3)
  assert(not prep.firstDisplay and not prep.pending and prep.resFull==0)
  local saved=D.Content:load(D.Path(out,"ui-settings.txt"))
  assert(saved and saved:find("resFull=0",1,true))
  local reloaded=require("UISettings").new(c.g);reloaded:beginDisplay()
  assert(not reloaded.firstDisplay and reloaded.resWidth==prep.resWidth)
  c.mix=prep
  pass("first display, fifteen-second rollback, accept and saved preference reload")

  local s=c.g.story
  c:selectChapter("chapter4")
  s=c.g.story;s.step,s.day,s.optional.spotSkip=29,8,true;s.grain=2;c.calendarDay=8
  q.skip=true;frames(2);q.skip=nil
  assert(s:act("uncle") and s:finishTalk());frames(12)
  local t,b=c.tactics,s.battle
  assert(t.b==b and t:canEditFormation())
  assert(b:order(1,2));assert(t:canEditFormation(),"an initial deployment order must not lock formation")
  local function open() untilAction("军务 · 编队##deployment")();frames(2);assert(c.homeMenu=="formation") end
  open()
  local initial=#b.allies
  untilAction("新增乡勇营")();frames(2)
  assert(#b.units==4)
  local f=require("Battalions")
  local e=f.init(s)
  local ap,grain=s.ap,s.grain
  assert(ap>0 and grain>0)
  untilAction("弓箭 +3##train1")();frames(3)
  assert(#b.allies==initial+3 and #b.units==5 and b.units[5].id==5 and b.units[5].roles[1]==1)
  assert(s.ap==ap-1 and s.grain==grain-1 and b.units[1].zone==2)
  local editor=c.estateScene.formationEdit.editor
  editor.value="";editor.cursor=0;editor:focus(true);editor.node:emit("TextInput","东瓯水关守备新营")
  untilAction("保存营名")();frames(2)
  assert(f.name(e,5)=="东瓯水关守备新营" and b.units[5].name==f.name(e,5))
  shot("battalion-editor")
  untilAction("新增乡勇营")();frames(3)
  untilAction("长枪 +3##train2")();frames(3)
  assert(#b.units==6 and b.units[6].id==6 and b.units[6].roles[3]==2)
  untilAction("收起军务")();frames(3)
  q.squad=5;frames();q.squad=nil
  assert(b.selected==5 and t.rosterPage==2)
  q.squad=6;frames();q.squad=nil
  assert(b.selected==6 and t.rosterPage==2)
  assert(t:command("zone",3));assert(t:command("move"));assert(t:command("confirm"))
  assert(b.units[6].zone==3)
  shot("battle-six-camps")
  assert(t:command("start") and not t:canEditFormation())
  for _=1,8 do frames() end
  assert(not c.g.uiState.auditActions["军务 · 编队##deployment"])
  assert(t:command("squad",5))
  assert(b.selected==5 and b.phase=="交战")
  assert(require("CombatPeople").rewind(b))
  assert(not t:canEditFormation() and b.units[5].id==5 and b.units[6].id==6)
  pass("first deployment, IME editor, live troops refresh, battalions five and six, dispatch, active phase and rewind")

  c:title();c:selectChapter("chapter2")
  s=c.g.story;s.step=19;s.day=5;s.page="探索";c.calendarDay=5
  q.skip=true;frames(2);q.skip=nil
  local p=c.g:target("uncle").point
  c.g.map.x,c.g.map.y,c.g.map.z=p[1]-.92,p[2]+.48,c.g.map:elevation(p[1]-.92,p[2]+.48)
  assert(s:act("uncle"));frames(28)
  assert(c.dressing.actors.uncle.root.visible and not c.dressing.actors.pei.root.visible and not c.dressing.actors.de.root.visible)
  shot("ancestral-dialogue")
  assert(s:finishTalk() and s.film=="sacrifice")
  for _=1,63 do c:tick(.18,{},false) end
  frames(5)
  assert(c.filmTime and c.filmTime>=11.3)
  local uncle=c.dressing.actors.uncle.root
  local kin=c.templeKin.root
  assert(uncle.visible and kin.visible and (uncle.x-kin.x)^2+(uncle.z-kin.z)^2>=1.1^2)
  assert(not c.h.s.actors.uncle.root.visible and not c.g.registry.items.uncle.node.visible)
  shot("ancestral-oath")
  pass(("ancestral oath speakers %.2fH apart; both redundant Wang rigs hidden"):format(((uncle.x-kin.x)^2+(uncle.z-kin.z)^2)^.5))

  local C=require("BattleCatalogModels")
  for _,key in ipairs({"archer","spear","shield","raider","raiderBow","commander"}) do
   local node=assert(C.staticActor(c.g.root,key),key)
   local span=node:getLocalBoundsMax().y-node:getLocalBoundsMin().y
   assert(span>=.99 and span<1.3 and node:getLocalBoundsMin().y>-.001)
   node:removeFromParent()
  end
  pass("all six static soldier GLBs natively loaded and grounded")
 end,debug.traceback)
 c:close()
 assert(ok,err)
end
