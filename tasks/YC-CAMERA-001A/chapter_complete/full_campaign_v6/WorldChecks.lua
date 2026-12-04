local D=require("Dora")
local Story=require("story")
local Book=require("CampaignBook")
return function(dir)
 local rows={};local function note(v) rows[#rows+1]=v;D.Content:save(dir.."/world.log",table.concat(rows,"\n")) end
 local c=require("CamCampaign").new(note,D.Path(dir,"independent-test.sav"));local g=c.g
 local ok,err=xpcall(function()
  local input={dx=0,dy=0,wheel=0,right=0,forward=0,skip=true}
  local function untilReady(predicate, limit)
   for _=1,limit do
    if predicate() then return end
    c:tick(.03,input,false)
   end
   assert(predicate(),"chapter transition did not complete")
  end
  for _,key in ipairs({"chapter1","chapter2","chapter3","chapter4","epilogue","battle"}) do
   c:selectChapter(key);local s=g.story
   if key=="battle" then assert(s.battle and s.battle.waves==3)
   else assert(s.step==Book.entries[key]) end
   note("entry "..key.." -> "..s.step.." "..s.page)
  end
  c:title()
  for _,v in ipairs({{"chapter2","alert"},{"chapter3","works"},{"chapter4","fort"}}) do
   c:selectChapter(v[1]);untilReady(function()return c.worldStage==v[2] end,32)
   assert(g.map:clear(148.3265,25.12364),"blocked gate opening")
   assert(g.map:clear(67.29,18.30)==(v[2]=="alert"),"wall collision")
   note("geometry: "..v[2].." clear gate, wall sample "..tostring(g.map:clear(67.29,18.30)))
  end
  local m=g.map;m.x,m.y,m.z=145.4,32.50,0;local prev=-.01;local count=0
  for i=0,59 do local x,z=145.4,32.4-i*.1
   assert(m:clear(x,z),"blocked staircase "..z);local y=m:elevation(x,z)
   assert(y>=prev-.01 and y-prev<.22);m.x,m.y,m.z=x,z,y;prev=y;count=count+1
  end
  assert(prev>=2.24)
  for slot=1,20 do
   local x=145.4+((slot-1)%3-1)*.73
   local z=25.83+math.floor((slot-1)/3)*.35
   assert(math.abs(m:elevation(x,z)-prev)<.01 and m:clear(x,z),"unsupported archer slot "..slot)
  end
  note("PASS all 20 archer formation positions on the playable 2.25H deck")
  note(("walkable stair %d swept samples, crest %.2f H"):format(count,prev))
  c:selectChapter("chapter3");local s=g.story;assert(s:side("smith"));assert(not s:side("smith"));assert(s:side("merchant"));assert(s:side("keeper"));assert(not s:side("farmer"));assert(s.ap==0 and s.materials==3);untilReady(function()return c.worldStage=="raised" end,32)
  local found=false;for _,item in ipairs(require("BagItems").list(s)) do if item.name=="筑堡木石" and item.qty==3 then found=true end end;assert(found)
  assert(s:act("uncle") and s:finishTalk(),"mandatory survey blocked with zero AP");untilReady(function()return s.step==22 end,360)
  note("3AP, duplicate protection, real bag, optional materials advance geometry, zero AP story PASS")
 end,debug.traceback)
 c:close();if not ok then error(err) end
end