local E=require("Estate")
local M={}
M.jobs={
 {"河畔家书","boat","拾回被河风卷走的旧信",{{"晒干再归还","老船家把信夹回衣襟，分你几文船钱。",4,0},{"陪他读一遍","读到小孙子的名字，他给你包了一份干粮。",1,1}}},
 {"铁匠试刀","smith","在铺前试过新刀的平衡",{{"说说握柄","他依言把柄尾磨圆，付给你工钱。",5,0},{"先问巡夜乡兵","乡兵试握点头，匀出一份口粮。",2,1}}},
 {"护送族谱","pei","把包好的谱册送到宗祠",{{"交给管册老人","老人一一数过名字，把茶钱塞到你手里。",4,0},{"请孩子辨认家人","孩子认出祖父的名讳，给你送来家中饭食。",0,2}}}
}
M.echoes={{"河埠绳结",{49.2,64.1},"潮水涨过几回，这个绳结仍系在老地方。"},{"宗祠门槛","pei","鞋底磨浅的地方，记着每一个回家的人。"},{"墙基线石",{145.4,32.44},"拉直的是墨线，商量的是谁家的门还要留着。"},{"古桥石缝",{77.24727,70.05123},"两岸的脚步声，在桥心试着合到了一起。"}}
M.letters={[13]={"上金急报","上金传讯|河口见舟|乡人候渡|请赴校场"},[20]={"筑堡倡议","乡居临水|岁有风警|合族议石|保我邻里"},[30]={"家风手札","护乡之义|不独在城|邻里相扶|世代相传"}}
function M.point(c,key)return type(key)=="table" and key or c.g:target(key).point end
function M.choose(c,j,k)
 local e=E.state(c.g.story);if not e["taskproof"..j] or e["job"..j]~=1 then return false end
 local option=M.jobs[j][4][k];if not option then return false end
 e["job"..j]=k+1;e.coins=e.coins+option[3];c.g.story.grain=c.g.story.grain+option[4];c.g:save();c.estateScene.message=option[2];return true
end
function M.offers(c,options)
 local g,s=c.g,c.g.story;local e=s.estate or {};local function add(id,point,label,cb)
  local p=M.point(c,point);if (g.map.x-p[1])^2+(g.map.y-p[2])^2<2.25^2 then options[#options+1]={key=id,label=label,perform=cb} end end
 add("board",{69.02322,70.05123},"读水乡告示",function()c:openEstate("board");return true end)
 local sources={{50.81284,66.96721},"smith","merchant"}
 local verbs={"拾起河阶上的家书","试刀 · 看刃口是否卷起","接过包好的族谱"}
 for j,job in ipairs(M.jobs) do if e["job"..j]==1 and not e["taskproof"..j] then
  add("errand"..j,sources[j],verbs[j],function()
   local state=E.state(s);if state["taskproof"..j] then return false end
   state["taskproof"..j]=1;c:emit(j==2 and "SFX_SPEAR_SWING" or "UI_CONFIRM")
   if c.avatar then c.avatar.held=j==2 and "Inspect" or "Pickup";c.avatar.age=0 end
   g.toastItem={name=({"河畔家书","试刀记录","托付的王氏族谱"})[j],qty=1};g.itemToast=2.8;g:save();return true end)
  elseif e["job"..j]==1 then add("villagejob"..j,job[2],job[3],function()c:openEstate("branch",j);return true end) end end
 for j,echo in ipairs(M.echoes) do if not e["echo"..j] and (j~=3 or s.day>=6) then add("echo"..j,echo[2],"触碰 · "..echo[1],function()
  local estate=E.state(s);if estate["echo"..j] then return false end
  estate["echo"..j]=1;c.echoTime=1.45;c.echoPose=c.h.r.pose;c.echoText=echo[3];g.toastItem={name=echo[1].." · 图鉴已收录",qty=1};g.itemToast=2.8;c:emit("SFX_JADE_CHARGE");g:save();return true end) end end
end
return M