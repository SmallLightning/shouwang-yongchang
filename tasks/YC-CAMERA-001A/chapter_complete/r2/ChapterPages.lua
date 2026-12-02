local UI=require("ImGui")
local Story=require("story")
local C=require("registry_data")
return function(c)
 local g,h=c.g,c.h;local page=h.ui.page;local s=g.story
 if page=="hud" or page=="dialogue" then return end
 local titles={map="舆图",inventory="行囊",codex="任务与见闻",settings="镜头设置",pause="章节进度"}
 UI.Begin((titles[page] or "章节").."###chapterNavigation",{"AlwaysAutoResize","NoSavedSettings"},function()
  local n=Story.nodes[s.step]
  if page=="map" then
   local z=g.map:zone();UI.Text(("当前位置　%s　%.1f / %.1f H"):format(z and z.label or "乡路",g.map.x,g.map.y))
   if n then local p=g:target(n[2]);UI.Text(("目标　%s　%.1f / %.1f H"):format(p.name,p.point[1],p.point[2]))
    if UI.Button("沿路前往目标") then h.ui:setPage("hud");c.heldRoute=nil;g:guide() end
   end
  elseif page=="inventory" then
   UI.Text(("粮草 %d　搬运中 %d　物资损失 %d"):format(s.grain,s.carrying and 1 or 0,s.suppliesLost))
   for id,offer in pairs(Story.sides) do local v=0;for d=1,3 do if s.optional[d..id] then v=v+1 end end;UI.Text(offer[2].."贡献　"..v) end
  elseif page=="codex" then
   UI.Text(("第 %d 天　行动力 %d/3"):format(s.day,s.ap))
   for j,row in ipairs(Story.nodes) do if row[1]==s.day then UI.Text((j<s.step and "✓　" or j==s.step and "◆　" or "　　")..row[3]) end end
  elseif page=="settings" then
   UI.Text(("转镜灵敏度 %.2f"):format(h.r.sens))
   if UI.Button("降低灵敏度") then h.r.sens=math.max(.2,h.r.sens-.1) end
   UI.SameLine();if UI.Button("提高灵敏度") then h.r.sens=math.min(3,h.r.sens+.1) end
   if UI.Button("自动回正　"..(h.r.auto and "开" or "关")) then h.r.auto=not h.r.auto end
  elseif page=="pause" then
   if UI.Button("设置") then h.ui:setPage("settings") end
   if UI.Button("返回标题") then c:title() end
  end
  if UI.Button("返回探索 [Esc]") then h.ui:setPage("hud");h.ui:flush() end
 end)
end