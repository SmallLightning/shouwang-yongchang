local D=require("Dora")
local UI=require("ImGui")
local Type=require("ReadableType")
local M={}
local function icon(id,size,k,tint,cooldown)
 Type.icon(id,size*k,tint,cooldown)
end
function M.intel(b,z,k)
 local affinity=require("TerrainAffinity")
 local foot,bow,ladder=affinity.count(b,z)
 Type.text(("[%s] %s　%s"):format(({"Z","X","C"})[z],b.zones[z],b.phase=="交战" and "现场敌情" or "首批预计"))
 for j,p in ipairs({{"unit_shield","步卒",foot},{"unit_archer","弓手",bow},{"ladder","云梯手",ladder}}) do
  if j>1 then UI.SameLine() end
  icon(p[1],31,k);UI.SameLine();Type.text(p[2].." "..p[3])
 end
 local pair=({{"unit_shield","unit_spear"},{"unit_archer","weapon"},{"unit_spear","unit_archer"}})[z]
 icon(pair[1],29,k);UI.SameLine();icon(pair[2],29,k);UI.SameLine();Type.text(affinity.notes[z])
end
function M.skills(t,pane,k)
 local h=t.b.hero;local now=t.b.clock
 for j,p in ipairs({{"lmb","左键","挥剑"},{"rmb","右键","格挡"},{"skill_dash","E","破浪斩",h.dashArtReady,6},{"skill_whirl","R","落雁诀",h.whirlReady,10}}) do
  local cd=math.max(0,(p[4] or 0)-now)
  pane("art_"..j,695+(j-1)*124,945,122,126,function()
   local level=math.floor(226+24*math.sin(now*3))
   icon(p[1],41,k,cd>0 and 0xff827b70 or (0xff000000|(level<<16)|(level<<8)|level),cd>0 and cd/p[5] or 0)
   UI.SameLine();Type.text(p[2])
   Type.text(cd>0 and ("%.1fs"):format(cd) or p[3])
   if cd>0 then UI.ProgressBar(1-cd/p[5],D.Vec2(85*k,5*k),"") end
  end)
 end
end
return M