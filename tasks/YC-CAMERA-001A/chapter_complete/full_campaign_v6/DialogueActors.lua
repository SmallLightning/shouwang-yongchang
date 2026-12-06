local D=require("Dora")
local Story=require("story")
local M={}

local contacts={
 boat={"老船家","boatman"}, merchant={"商贩","vendor"}, farmer={"农户","farmer"},
 keeper={"仓管","resident"}, pei={"王沛","pei"}, de={"王德","de"},
 smith={"铁匠","smith"}, scout={"哨员","scout","resident"}, uncle={"王叔杲","uncle"}
}
local names={["王叔果"]={"王叔果","shuguo"},["宁村来客"]={"宁村来客","visitor"},["乡兵"]={"乡兵","instructor"}}
for _,role in pairs(contacts) do names[role[1]]=role end
names["河岸哨员"]=contacts.scout
M.roadNames={
 porter="挑担人", ferry="船夫", sack="搬粮人", watch="守夜人", crossroad="乡亲",
 training="乡兵", runner="传信人", evacuees="撤离的乡亲", baskets="收筐人",
 letters="渡口乡亲", carter="运石车夫", fair="集市商贩"
}

function M.named(story,name)
 if name=="hero" or name=="顾溯川" or name==story.name then return {name=story.name,hero=true} end
 local role=names[name]
 if not role then return {name=name} end
 return {name=role[1],key=role[2],portrait=role[3] or role[2]}
end

function M.resolve(g)
 local s,ui=g.story,g.uiState
 if ui.roadText then
  local r=assert(ui.roadDialogue,"road dialogue source")
  return {name=r.name,road=r.id,portrait=r.portrait},ui.roadText
 end
 if s.page~="交谈" then return end
 local dir=g.chapterHost.h.dir
 if dir.active then
  if dir.waiting and s.step==1 then
   return M.named(s,"hero"),"多谢。还要请教，去街市该走哪条路？"
  end
  local line=require("VillageHUD").lines[dir.i]
  if line then return M.named(s,line[1]),line[2] end
 end
 local line=s.last or ""
 local name,body=line:match("^(.-)：(.*)$")
 if name then
  if name:match("^仓管在") then name="仓管" elseif name:match("^哨员沿") then name="哨员" end
  if names[name] or name==s.name or name=="顾溯川" then return M.named(s,name),body end
 end
 if s.step==8 or s.step==13 then return nil,line end
 local node=Story.nodes[s.step]
 local target=node and contacts[node[2]]
 return target and M.named(s,target[1]) or nil,line
end

function M.actor(host,role)
 if not role then return end
 if role.road then return host.road.actors[role.road] end
 local key=role.key
 if key=="instructor" and host.g.story.step==25 then return host.worksiteGuard end
 if key=="shuguo" then return host.templeKin end
 if key=="visitor" then return host.dialogueGuest end
 if key=="scout" then return host.g.registry.items.scout.actor end
 return host.dressing.actors[key]
end

function M.addPortrait(parent,role,x,y,targetH)
 local painted={
  pei="portrait_wang_pei.png",
  de="portrait_wang_de.png",
  uncle="portrait_wang_shugao.png",
  shuguo="portrait_wang_shuguo.png",
  boatman="portrait_boatman.png",
  visitor="portrait_visitor.png",
  smith="portrait_smith.png",
  vendor="portrait_vendor.png",
  farmer="portrait_farmer.png",
  resident="portrait_resident.png",
  instructor="portrait_instructor.png",
 }
 local path
 if role.hero then
  path="ui_assets/portrait_gu.png"
 elseif role.portrait and painted[role.portrait] and D.Content:exist(painted[role.portrait]) then
  path=painted[role.portrait]
 elseif role.portrait and D.Content:exist("ui_assets/dialogue_apack/"..role.portrait..".png") then
  path="ui_assets/dialogue_apack/"..role.portrait..".png"
 end
 if not path or not D.Content:exist(path) then return end
 local texture=assert(D.Texture2D(path),path)
 local sprite=D.Sprite(texture)
 local h=targetH or 640
 local scale=h/math.max(1,sprite.height)
 sprite.scaleX,sprite.scaleY=scale,scale
 sprite.anchor=D.Vec2(.5,0)
 sprite.position=D.Vec2(x or 190,y or -14)
 parent:addChild(sprite)
 return sprite
end
return M
