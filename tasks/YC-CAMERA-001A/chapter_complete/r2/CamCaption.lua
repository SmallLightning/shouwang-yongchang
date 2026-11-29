local D=require("Dora")
local lines={
 ["01"]="虚构未来 · 城破",["03"]="虚构未来 · 城破",["07"]="嘉靖三十五年 · 河埠",
 ["10"]="老船家　站稳了么？不急，先缓口气。",["11"]="老船家　你寻王家？沿岸走，到桥头就能望见街市。",
 ["12"]="顾溯川　多谢。　[F] 回应船家",["16"]="王沛　桥那边的乡亲，都到了么？",
 ["20"]="王叔杲　下一回，再议筑堡。",["17"]="王沛　先随我们去看看。",["18"]="王德　校场就在那头，请。"
}
return function(h)
 local n=assert(D.Label("sarasa-mono-sc-regular",19));D.Director.ui:addChild(n)
 n.outlineWidth=.11;n.outlineColor=D.Color(0xfff0e9d6);n.color3=D.Color3(0x312f2b);n.anchor=D.Vec2(.5,0)
 return {node=n,update=function()
  local size=D.View.size;n.position=D.Vec2(0,12-size.height*.5)
  local txt
  if h.ui.page~="hud" then txt="操作焦点 · "..h.ui.page.."　[Esc] 返回"
  elseif h.dir.active then txt=lines[h.dir.shot[1]] or ""
   if h.dir.shot[1]=="12" and h.chapterHost then txt=h.chapterHost.g.story.name.."　多谢。　[F] 回应船家" end
  elseif h.r.mode=="observer" then txt="自由观察　WASD 平移　右拖环绕　滚轮调距　Esc 返回"
  else txt="WASD 行走　右拖环绕　滚轮调距　F 交谈　F5 预演　F6 观察" end
  if n.text~=txt then n.text=txt end
 end}
end