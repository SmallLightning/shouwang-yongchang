local D=require("Dora")
local P={}
local paths={["王沛"]="portrait_wang_pei.png",["王叔杲"]="portrait_wang_shugao.png",["王德"]="portrait_wang_de.png"}
function P.add(parent,name,hero,x,y,height)
 local path=hero and "ui_assets/portrait_gu.png" or paths[name]
 if not path or not D.Content:exist(path) then path="ui_assets/portrait_npc.png" end
 local sp=assert(D.Sprite(path),path)
 local k=height/sp.height
 sp.scaleX=path=="ui_assets/portrait_npc.png" and -k or k;sp.scaleY=k
 sp.anchor=D.Vec2(.5,0);sp.position=D.Vec2(x,y);parent:addChild(sp)
 return sp,path
end
return P