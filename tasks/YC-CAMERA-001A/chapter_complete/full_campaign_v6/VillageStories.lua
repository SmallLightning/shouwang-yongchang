local D=require("Dora")
local E=require("Estate")
local Book=require("CampaignBook")
local M={}
M.jobs={
 {"河畔家书","boat","拾回被河风卷走的旧信",{{"晒干再归还","老船家把信夹回衣襟，分你几文船钱。",4,0},{"陪他读一遍","读到小孙子的名字，他给你包了一份干粮。",1,1}}},
 {"铁匠试刀","smith","在铺前试过新刀的平衡",{{"说说握柄","他依言把柄尾磨圆，付给你工钱。",5,0},{"先问巡夜乡兵","乡兵试握点头，匀出一份口粮。",2,1}}},
 {"护送族谱","pei","把包好的谱册送到宗祠",{{"交给管册老人","老人一一数过名字，把茶钱塞到你手里。",4,0},{"请孩子辨认家人","孩子认出祖父的名讳，给你送来家中饭食。",0,2}}}
}
M.echoes={{"河埠绳结","潮水涨过几回，这个绳结仍系在老地方。"},
 {"宗祠门槛","鞋底磨浅的地方，记着每一个回家的人。"},
 {"墙基线石","拉直的是墨线，商量的是谁家的门还要留着。"},
 {"古桥石缝","两岸的脚步声，在桥心试着合到了一起。"}}
M.letters={[13]={"上金急报","上金传讯|河口见舟|乡人候渡|请赴校场"},[20]={"筑堡倡议","乡居临水|岁有风警|合族议石|保我邻里"},[30]={"家风手札","护乡之义|不独在城|邻里相扶|世代相传"}}
M.sources={{50.81284,66.96721},"smith","merchant"}
M.letterReach=1.40
function M.point(c,key)return type(key)=="table" and key or c.g:target(key).point end

function M.recipient(c,j)
 local keeper=c.genealogyKeeper
 if j==3 and keeper and Book.wangFallen(c.g.story) then
  return {keeper.root.x,keeper.root.z}
 end
 return M.point(c,M.jobs[j][2])
end

local function exploring(c)
 local g=c.g
 return g.story.page=="探索" and not c.tactics.b and not c.h.dir.active
  and not c.airAge and not c.calendar.active and not g.uiState.roadText
end

local function withinReach(c,point,range,aimHeight)
 if not exploring(c) then return false end
 local g,m=c.g,c.g.map
 local x,z=point[1],point[2]
 if (m.x-x)^2+(m.y-z)^2>=range^2 then return false end
 local floor=m:elevation(x,z)
 if math.abs(m.z-floor)>.55 or (m:waterAt(m.x,m.y) and m:bridgeHeight(m.x,m.y)<=0)
  or not m:clear(m.x,m.y,m.z) then return false end
 return not g.native:hit(m.x,m.z+.89,m.y,x,floor+aimHeight,z)
end

local function checkpoint(g)
 local ok,saved=pcall(g.save,g)
 if not ok then g.log(tostring(saved)) end
 return ok and saved
end

function M.choose(c,j,k)
 local job=M.jobs[j]
 local option=job and job[4][k]
 if not option or not withinReach(c,M.recipient(c,j),2.25,.89) then return false end
 local s=c.g.story
 local e=E.state(s)
 local key="job"..j
 if e["taskproof"..j]~=1 or e[key]~=1 then return false end
 local coins,grain=e.coins,s.grain
 e[key],e.coins,s.grain=k+1,coins+option[3],grain+option[4]
 if not checkpoint(c.g) then
  e[key],e.coins,s.grain=1,coins,grain
  return false
 end
 c.estateScene.message=option[2]
 return true
end
function M.accept(c,j)
 if not M.jobs[j] then return false end
 local key="job"..j
 local state=E.state(c.g.story)
 local previous=state[key]
 if (previous or 0)~=0 then return false end
 state[key]=1
 if not checkpoint(c.g) then state[key]=previous;return false end
 return true
end

local function canReadNotice(c)
 local g=c.g
 local board=c.dialogueBoard.node
 local x,z=g.map.x,g.map.y
 if not board.visible or (x-board.x)^2+(z-board.z)^2>=2.25^2 then return false end
 local eye=D.Vec3(x,g.map.z+.94,z)
 if board:convertToNodeSpace(eye).z<.22 then return false end
 local face=board:convertToWorldSpace(D.Vec3(0,1.15,.19))
 return not g.native:hit(eye.x,eye.y,eye.z,face.x,face.y,face.z)
end

function M.sourceHint(c)
 if not exploring(c) or c.homeMenu then return end
 local g=c.g
 local e=g.story.estate
 if not e then return end
 local nearest,best
 for j,source in ipairs(M.sources) do
  if e["job"..j]==1 and not e["taskproof"..j] then
   local p=M.point(c,source)
   local distance=(g.map.x-p[1])^2+(g.map.y-p[2])^2
   local range=j==1 and M.letterReach or 2.25
   if distance>=range^2 and distance<(best or 13^2) then
    local floor=g.map:elevation(p[1],p[2])
    if math.abs(g.map.z-floor)<1.25 and not g.native:hit(g.map.x,g.map.z+.89,g.map.y,p[1],floor+.12,p[2]) then
     nearest,best=p,distance
    end
   end
  end
 end
 return nearest
end

local function canReadEcho(c,j,story)
 local g=c.g
 if g.story~=story or story.page~="探索" or story.optional.atHome or c.tactics.b
  or c.h.dir.active or c.airAge or c.calendar.active or c.homeMenu or g.uiState.roadText then return false end
 local site=c.echoProps and c.echoProps[j]
 if not site or not site.root.visible or not site.root.parent.visible
  or site.minDay and story.day<site.minDay then return false end
 local m,node=g.map,site.root
 local dx,dz=m.x-node.x,m.y-node.z
 local distanceSquared=dx*dx+dz*dz
 if distanceSquared>=site.reach^2 or math.abs(m.z-node.y)>.50
  or m:waterAt(m.x,m.y) and m:bridgeHeight(m.x,m.y)<=0 then return false end
 local actor=m.data.actor
 if not m:clear(m.x,m.y,m.z) or
  m.sceneCollision:blocker(m.x,m.y,m.z,actor.radius,actor.height,c.worldStage) then return false end
 -- Trace to the surface facing the player so the cleat's own collider cannot mask the knot.
 local offset=distanceSquared>0 and math.min(.5,site.edge/math.sqrt(distanceSquared)) or 0
 return not g.native:hit(m.x,m.z+.88,m.y,node.x+dx*offset,node.y+site.aimHeight,node.z+dz*offset)
end

function M.offers(c,options)
 if not exploring(c) then return end
 local g,s=c.g,c.g.story;local e=s.estate or {}
 if canReadNotice(c) then
  options[#options+1]={key="board",label="读水乡告示",perform=function()
   if not canReadNotice(c) then return false end
   c:openEstate("board")
   return true
  end}
 end
 local verbs={"拾起掉在路上的家书","试刀 · 看刃口是否卷起","接过包好的族谱"}
 for j,job in ipairs(M.jobs) do if e["job"..j]==1 and not e["taskproof"..j] then
  local range,aimHeight=j==1 and M.letterReach or 2.25,j==1 and .045 or .89
  local point=M.point(c,M.sources[j])
  if withinReach(c,point,range,aimHeight) then
   options[#options+1]={key="errand"..j,label=verbs[j],perform=function()
    local proof="taskproof"..j
    if g.story~=s or e["job"..j]~=1 or e[proof] or not withinReach(c,M.point(c,M.sources[j]),range,aimHeight) then return false end
    e[proof]=1
    if not checkpoint(g) then e[proof]=nil;return false end
    c:emit(j==2 and "SFX_SPEAR_SWING" or "UI_CONFIRM")
    if c.avatar then c.avatar.held=j==2 and "Inspect" or "Pickup";c.avatar.age=0 end
    return true
   end}
  end
  elseif e["job"..j]==1 and withinReach(c,M.recipient(c,j),2.25,.89) then
   options[#options+1]={key="villagejob"..j,label=job[3],perform=function()
    if g.story~=s or e["job"..j]~=1 or e["taskproof"..j]~=1
     or not withinReach(c,M.recipient(c,j),2.25,.89) then return false end
    c:openEstate("branch",j);return true
   end}
  end end
 for j,echo in ipairs(M.echoes) do
  local key="echo"..j
  if not e[key] and canReadEcho(c,j,s) then
   options[#options+1]={key=key,label="查看 · "..echo[1],perform=function()
    if not canReadEcho(c,j,s) then return false end
    local estate=E.state(s)
    if estate[key] then return false end
    estate[key]=1
    local ok,saved=pcall(g.save,g)
    if not ok or not saved then
     estate[key]=nil
     if not ok then g.log(tostring(saved)) end
     return false
    end
    c.echoTime=1.45;c.echoText=echo[2]
    g.toastItem={name=echo[1].." · 图鉴已收录",qty=1};g.itemToast=2.8
    c:emit("SFX_JADE_CHARGE");return true
   end}
  end
 end
end
return M
