local D=require("Dora")
local Type=require("ReadableType")
local S={}
local steps={
 explore={{1390,592,460,152,"问候乡亲","走近有互动提示的人物，按 F 搭话。","F"},
 {781,959,106,103,"查收行囊","按 B 查看物品，关闭后继续引导。","B"},
 {677,959,106,103,"辨认方位","按 M 查看舆图和当前目标。","M"},
 {1524,24,366,84,"每日行动力","每天有三点用于筹备，主线交谈无需消耗。","Enter"},
 {10,958,326,116,"残时玉","战中可申请回溯本波。按 Enter 继续。","Enter"},
 {38,18,380,98,"观察水乡","移动鼠标转镜。交战时左键挥剑，右键格挡。","转镜"},
 {677,959,566,103,"使用快捷栏","按住 Alt 呼出指针点击 HUD，松开恢复转镜。","Alt"},
 {1093,959,150,103,"军务 · 编队","按住 Alt，点军务编队，练兵扩编或调整乡勇营。","军务"}},
 deploy={{1450,254,420,515,"选择乡勇营","按 1 至 6 选择出战乡勇营。","1–6"},
 {65,190,1300,650,"观察战场","按 M 或 Tab 切换战略图。","M / Tab"},
 {60,909,1350,105,"复核军令","Z / X / C 选防区，按 G 复核，也可右键目的地。","G"}},
 live={{1200,956,698,96,"亲自参战","按 V 切至主角跟随视角。","V"},
 {690,940,506,132,"挥剑","鼠标左键挥剑；也可按 J。移动鼠标即可转镜。","LMB"},
 {28,956,660,96,"闪步疾行","按左 Shift 闪步，按住继续疾跑。","Shift"},
 {52,136,646,88,"众志成城","战意蓄满后按 Q；援军将补入空防区。","Q"},
 {690,940,506,132,"架剑","按住鼠标右键格挡，迎击瞬间可弹反。","RMB"},
 {1450,286,442,336,"查看战场按钮","按住 Alt 呼出鼠标，松开回到跟拍。","Alt"}},
 interval={{1435,800,450,225,"波间调度","幸存者可以换防，途中暂不计入防区。"}},
 result={{95,295,1700,465,"乡防纪事","查看本场拦截与救援，再继续剧情。"}}
}
function S.new()
 local n=D.DrawNode();D.Director.ui:addChild(n,820)
 local labels={}
 for i,size in ipairs({34,26,25,25,37}) do
  local label=D.Label("sarasa-mono-sc-regular",size)
  label.order=2;label.anchor=D.Vec2(0,.5);n:addChild(label);labels[i]=label
 end
 local done=D.Label("sarasa-mono-sc-regular",29);D.Director.ui:addChild(done,821);done.color3=D.Color3(0xc6d398);done.visible=false
 n:onCleanup(function() done:removeFromParent() end)
 local icons={}
 for _,key in ipairs({"lmb","rmb"}) do local s=D.Sprite("icon_"..key..".png");n:addChild(s);s.order=3;s.visible=false;icons[key]=s end
 return {node=n,labels=labels,done=done,icons=icons}
end
function S.group(c,overlay)
 local story=c.g.story;local t=c.tactics
 if overlay or c.g.uiState.settings.pending or c.g.uiState.settings.firstDisplay or c.homeMenu or c.h.dir.active or c.calendar.active or t.orderPrompt then return end
 local group=t.b and (t.report and "result" or t.b.phase=="交战" and "live" or t.b.phase=="间歇" and "interval" or "deploy") or story.page=="探索" and not story.optional.atHome and "explore"
 if group and not story.optional["spot"..group] and not story.optional.spotSkip then return group end
end
function S.draw(state,c,pane,btn,k,overlay,input)
 local node=state.node;node:clear();node.visible=false;c.spotKey=nil
 local story,t=c.g.story,c.tactics
 if state.observe then
  local watch=state.observe;state.observe=nil
  if state.story==story then
   if watch.test() then watch.pass()
   elseif watch.waitForOrder and t.orderPrompt then state.observe=watch end
  end
 end
 local time=(state.successUntil or 0)-D.App.runningTime
 state.done.visible=time>0
 if time>0 then
  local size=D.View.size;state.done.text="✓  "..state.successKey;state.done.position=D.Vec2(0,.31*size.height);state.done.opacity=math.min(1,time*4);state.done.scaleX=size.width/1920;state.done.scaleY=size.height/1080
 end
 local group=S.group(c,overlay);if not group then return end
 if state.story~=story then state.progress={};state.story=story end
 if group~=state.group or not state.progress[group] then state.group=group;state.index=state.progress[group] or 1;state.progress[group]=state.index end
 local s=steps[group][state.index];if not s then return end
 node.visible=true
 local size=D.View.size;local sx,sy=size.width/1920,size.height/1080
 local function pt(x,y)return D.Vec2((x-960)*sx,(540-y)*sy) end
 local function rect(x,y,w,h,col)node:drawPolygon({pt(x,y),pt(x+w,y),pt(x+w,y+h),pt(x,y+h)},D.Color(col))end
 local x,y,w,h=s[1],s[2],s[3],s[4]
 rect(0,0,1920,y,0x92201d18);rect(0,y+h,1920,1080-y-h,0x92201d18)
 rect(0,y,x,h,0x92201d18);rect(x+w,y,1920-x-w,h,0x92201d18)
 local pulse=.5+.5*math.sin(D.App.totalTime*3.5)
 local gold=(math.floor(153+90*pulse)<<24)|0xdfbc8b
 for _,seg in ipairs({{x,y,w,3},{x,y+h,w,3},{x,y,3,h},{x+w,y,3,h}}) do rect(seg[1],seg[2],seg[3],seg[4],gold) end
 local cx,cy=595,y>530 and 195 or 715
 rect(cx,cy,740,210,0xfa352f29)
 local ax,ay=x+w*.5,y+h*.5
 local tipX,tipY=math.max(x,math.min(x+w,cx+370)),math.max(y,math.min(y+h,cy+105))
 node:drawSegment(pt(cx+370,cy+(cy<ay and 210 or 0)),pt(tipX,tipY),2*sx,D.Color(gold))
 local vx,vy=tipX-(cx+370),tipY-(cy+(cy<ay and 210 or 0))
 local length=math.max(1,(vx*vx+vy*vy)^.5);vx,vy=vx/length,vy/length
 node:drawPolygon({pt(tipX,tipY),pt(tipX-18*vx+6*vy,tipY-18*vy-6*vx),
  pt(tipX-18*vx-6*vy,tipY-18*vy+6*vx)},D.Color(gold))
 local labels=state.labels
 local function label(j,text,x,y)
  local l=labels[j];l.text=text;l.position=pt(x,y);l.scaleX=sx;l.scaleY=sy;l.color3=D.Color3(j==1 and 0xdfbc8b or 0xf1eee4)
 end
 local badge=s[7] or "Enter"
 rect(cx+520,cy+12,193,57,0xff765939);label(5,"[ "..badge.." ]",cx+529,cy+40)
 for key,icon in pairs(state.icons) do icon.visible=key==badge:lower();if icon.visible then icon.position=pt(cx+687,cy+38);icon.scaleX=.65*sx;icon.scaleY=.65*sy end end
 label(1,s[5],cx+28,cy+38);label(2,s[6],cx+28,cy+89)
 rect(cx+22,cy+130,220,55,0xffa44534);rect(cx+261,cy+130,222,55,0xff645347)
 label(3,"下一步",cx+85,cy+157);label(4,"跳过引导",cx+312,cy+157)
 local function close(skip)
  if state.advanced then return end
  state.advanced=true
  if skip then story.optional.spotSkip=true else state.index=state.index+1;state.progress[group]=state.index;if not steps[group][state.index] then story.optional["spot"..group]=true end end
  if group=="deploy" and (skip or story.optional.spotdeploy) and t.tutorial then t:command("guideSkip") end
  if not t.b and story.page=="探索" and (skip or story.optional["spot"..group]) then c.g:save() end
 end
 state.advanced=false;c.spotKey=group..state.index
 local UI=require("ImGui")
 local function hit(id,left,width,skip)
  UI.PushStyleVar("WindowPadding",D.Vec2(0,0),function()
   pane("spot_hit_"..id,left,cy+130,width,55,function()
    local action=function()close(skip)end
    local pressed=UI.InvisibleButton("##"..id,D.Vec2(width*k,55*k))
    if require("BackgroundPointer").hit(c.g.uiState,id,true) or pressed then action() end
    local st=c.g.uiState
    if st.auditRects then local a,b=UI.GetItemRectMin(),UI.GetItemRectMax();st.auditRects[id]={a.x,a.y,b.x,b.y} end
    if st.auditActions then st.auditActions[id]=action end
   end)
  end)
 end
 hit("下一步##spot",cx+22,220,false);hit("跳过引导##spot",cx+261,222,true)
 local function success()
  close(false);state.successUntil=D.App.runningTime+.7;state.successKey=badge
  require("ChapterAudioRouter").dispatch(c,"UI_CONFIRM")
  c.log("guide action "..group.." "..badge)
 end
 if state.advanced then c.g.uiState.consumed=true;return end
 if input.back then close(true);c.g.uiState.consumed=true;return end
 if input.jump or input.start then
  if badge=="Enter" then success() else close(false) end
  c.g.uiState.consumed=true;return
 end
 local b=t.b
 local test
 if badge=="B" and input.bag or badge=="M" and input.atlas then
  local page=badge=="B" and "inventory" or "map";c.h.ui:setPage(page)
  if c.h.ui.page==page then success() end;c.g.uiState.consumed=true
 elseif badge=="F" and input.interact then
  local old=story.page;local last=story.last;test=function()return story.page~=old or c.h.dir.active or story.last~=last or c.g.uiState.roadText end
 elseif badge=="军务" then test=function()return c.homeMenu=="formation" end
 elseif badge=="1–6" and input.squad then
  local num=input.squad;test=function()return b.selected==num and t.unitChosen end
 elseif badge=="M / Tab" and input.fold then
  local folded=t.folded;test=function()return t.folded~=folded end
 elseif badge=="G" then
  local issued=t.issuedOrders;test=function()return issued~=t.issuedOrders end
 elseif badge=="V" and input.toggle then test=function()return b.heroMode end
 elseif badge=="Alt" and input.freeCursor then test=function()return not c.mouseLocked end
 elseif badge=="转镜" and input.lockedLook and math.abs(input.dx or 0)+math.abs(input.dy or 0)>0 then test=function()return true end
 elseif badge=="RMB" and input.guard then test=function()return b.hero.guard end
 elseif badge=="LMB" and input.strike then
  local before=b.hero.swingSerial or 0;test=function()return (b.hero.swingSerial or 0)>before end
 elseif badge=="Shift" and input.roll then test=function()return (b.hero.dash or 0)>0 end
 elseif badge=="Q" and input.rally and (b.spirit or 0)>=100 then test=function()return b.spirit<100 end
 end
 if test then state.observe={test=test,pass=success,waitForOrder=badge=="G"} end
end
return S
