local D=require("Dora")
local I={}
I.shortcuts={["舆图 M"]="map",["行囊 B"]="bag",["典籍 T"]="codex",["暂停 Esc"]="pause",["引路 H"]="guide"}
I.items={["残时玉"]="jade",["粮草"]="basket",["粮袋"]="grain",["铺中木料"]="crate",["修好的器具"]="weapon",["河道情报"]="intel"}
I.items["筑堡木石"]="crate";I.items["宁村汤和信俗"]="codex"
I.items["河畔家书"]="intel";I.items["试刀记录"]="weapon";I.items["托付的王氏族谱"]="codex"
for _,name in ipairs(require("Estate").crops) do I.items[name]="basket";I.items[name.."种子"]="grain" end
for _,name in ipairs(require("Estate").furniture) do I.items[name]="crate" end
I.items["鲜鱼"]="basket";I.items["面粉"]="grain"
I.units={"unit_archer","unit_spear","unit_shield","unit_reserve"}
function I.add(parent,id,size)
 local n=assert(D.Sprite("icon_"..id..".png"),id);parent:addChild(n);n.scaleX=size/64;n.scaleY=size/64
 return n
end
function I.forButton(v,battle)
 if I.shortcuts[v.label] then return I.shortcuts[v.label],"shortcut" end
 local name=v.label:match("^([^\n]+)")
 if v.id:find("##slot_",1,true) then return I.items[name],"item" end
 local team=tonumber(v.id:match("##s(%d+)$"))
 if team then
  local u=battle and battle.units[team]
  return (u and u.icon) or I.units[u and (u.skin or u.kind) or team],"unit"
 end
end
return I
