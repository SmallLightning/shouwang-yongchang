local Story=require("story")
local Dialogue=require("DialogueActors")
local F={}
function F.options(c)
 local g=c.g;local s=g.story;local options={}
 if s.page~="探索" then return options end
 local extras=require("Homestead").offers(c);require("V5Site").offer(c,extras)
 if s.optional.atHome then require("VillageStories").offers(c,extras);return extras end
 local n=Story.nodes[s.step];local p=g:target(n[2]).point
 if (p[1]-g.map.x)^2+(p[2]-g.map.y)^2<=1.65^2 then
  options[#options+1]={key="main",label=n[3],perform=function()g.route=nil;return s:act(n[2]) end}
 end
 local e=g.roadOffer
 if e and not s.optional["help_"..e[1]] then
  options[#options+1]={key=e[1],label=e[9],perform=function()
   if not c.road:use(e) then return false end
   local name=Dialogue.roadNames[e[1]] or "乡亲"
   local prefix,body=s.last:match("^(.-)：(.*)$")
   g.uiState.roadText=prefix and not prefix:find("。",1,true) and body or s.last
   g.uiState.roadDialogue={id=e[1],name=name,portrait=e[7]}
   g.route=nil;g.vx,g.vz=0,0;g.marker.visible=false
   c:holdDialogueCamera();c.avatar:update(0)
   return true
  end}
 end
 local b=g:doorBuilding()
 if b then
  local id=b.id
  options[#options+1]={key="door:"..id,doorId=id,label=g.doorwork:actionLabel(id),
   perform=function()return g:operate("door",id) end}
 end
 local who,d=g:nearest();local side=(require("CampaignBook").prep[s.day] or Story.sides)[who]
 if side and d<=1.65 and s.ap>0 and not s.optional[s.day..who] then
  options[#options+1]={key="side",label=side[1].." · 1 AP",perform=function()if s:side(who) then g:save();return true end end}
 end
 for _,o in ipairs(extras) do options[#options+1]=o end
 require("VillageStories").offers(c,options);return options
end
function F.selected(c,options)
 for i,o in ipairs(options) do if o.key==c.choiceKey then return i end end
 return 1
end
function F.useSelected(c,displayedDoor)
 local opts=F.options(c)
 local key=displayedDoor and "door:"..displayedDoor or c.choiceKey
 if key and key:sub(1,5)=="door:" then
  c.choiceKey=nil
  for _,action in ipairs(opts) do
   if action.key==key then return action.perform() end
  end
  return false
 end
 local action=opts[F.selected(c,opts)]
 c.choiceKey=nil;return action and action.perform()
end
return F
