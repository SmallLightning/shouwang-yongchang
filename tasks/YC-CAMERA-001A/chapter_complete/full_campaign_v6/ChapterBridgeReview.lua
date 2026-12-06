local D=require("Dora")
local March=require("march")
local People=require("CombatPeople")
local Battle=require("battle")
local Formation=require("Battalions")
local Arch=require("StoneArch")

return function(out,baseline)
 local checks={}
 local tableRows={"stage,from,to,length,samples,unsupported_water,main_bridge,second_bridge,first_wet_x,first_wet_z"}
 local unitRows={"stage,from,to,ally_samples,unsupported_water,main_bridge,second_bridge,first_wet_x,first_wet_z,arch_crossed,roster"}
 local function note(line)
  checks[#checks+1]=line
  D.Content:save(out.."/checks.txt",table.concat(checks,"\n"))
 end
 local c=require("CamCampaign").new(function(line) print(line) end,out.."/isolated-test.sav")
 local map=c.g.map
 local wetCenters,wetAllies,missed,emptyCrossings=0,0,0,0
 local function sampleMatrix(stage,routes)
  local archLegs={}
  for from,row in ipairs(routes) do for to,route in ipairs(row) do if from~=to then
   local samples,wet,main,west,firstX,firstZ=0,0,0,0,nil,nil
   for j=2,#route.points do
    local a,b=route.points[j-1],route.points[j]
    local steps=math.max(1,math.ceil(((a[1]-b[1])^2+(a[2]-b[2])^2)^.5/.025))
    for i=0,steps do
     local x,z=a[1]+(b[1]-a[1])*i/steps,a[2]+(b[2]-a[2])*i/steps
     samples=samples+1
     local height,id=map:bridgeHeight(x,z)
     if height<=0 and map:waterAt(x,z) then wet=wet+1;firstX,firstZ=firstX or x,firstZ or z
     elseif height>0 and id=="main_bridge" then main=main+1
     elseif height>0 and id=="second_bridge" then west=west+1 end
    end
   end
   wetCenters=wetCenters+wet
   if main>850 then archLegs[from*10+to]=true end
   tableRows[#tableRows+1]=("%s,%d,%d,%.5f,%d,%d,%d,%d,%s,%s"):format(stage,from,to,route.length,samples,wet,main,west,firstX or "",firstZ or "")
  end end end
  return archLegs
 end
 local function marchUnits(stage,archLegs)
  for from=1,4 do for to=1,4 do if from~=to then
   local b=Battle.new(3,c.g.story)
   b.surfaceMap=map;b.fortStage=stage
   b.fortHeight=stage=="fort" and 2.25 or stage=="raised" and 1.55 or stage=="works" and .65 or 0
   local squad=b.units[1]
   squad.zone=from;squad.to=from
   Formation.arrange(b)
   for i,u in ipairs(b.units) do u.fortStage=stage;u.fortIndex=i;require("FortSurface").bind(u,map) end
   for _,a in ipairs(b.allies) do
    local p=People.home(b.units[a.squad],a.slot)
    a.x,a.z=p.x,p.z;a.floorY=map:elevation(a.x,a.z)
   end
   b:start()
   b.enemies={};b.column=8;b.clock=-120 -- Isolate a real march without enemy interference.
   if to==4 then
    -- The reserve is a route origin; normal battle orders cannot target it.
    squad.to,squad.path=to,March[from][to]
    squad.duration=squad.path.length/b:marchSpeed(squad);squad.eta=squad.duration
   else assert(b:order(1,to)) end
   local trials,wet,main,west,firstX,firstZ=0,0,0,0,nil,nil
   local crossing={}
   local starts={}
   for _,a in ipairs(b.allies) do if a.squad==1 then starts[a.slot]={a.x,a.z} end end
   while squad.eta>0 do
    b:tick(.04)
    for _,a in ipairs(b.allies) do if a.squad==1 then
     trials=trials+1
     local height,id=map:bridgeHeight(a.x,a.z)
     if height<=0 and map:waterAt(a.x,a.z) then wet=wet+1;firstX,firstZ=firstX or a.x,firstZ or a.z
     elseif height>0 and id=="main_bridge" then
      main=main+1
      local along=Arch.localPoint(a.x,a.z)
      local flag=along<-3 and 1 or along>3 and 2 or 0
      if (a.floorY or 0)>0 then crossing[a.slot]=(crossing[a.slot] or 0)|flag end
     elseif height>0 and id=="second_bridge" then west=west+1 end
    end end
   end
   assert(squad.zone==to)
   local crossed=0
   for _,flag in pairs(crossing) do if flag==3 then crossed=crossed+1 end end
   wetAllies=wetAllies+wet
   unitRows[#unitRows+1]=("%s,%d,%d,%d,%d,%d,%d,%s,%s,%d,%d"):format(stage,from,to,trials,wet,main,west,firstX or "",firstZ or "",crossed,squad.roster)
   if archLegs[from*10+to] and crossed~=squad.roster then
    missed=missed+squad.roster-crossed
    if crossed==0 then emptyCrossings=emptyCrossings+1 end
    note(("%s %d->%d: %d/%d soldiers crossed the arch"):format(stage,from,to,crossed,squad.roster))
    for _,a in ipairs(b.allies) do if a.squad==1 and crossing[a.slot]~=3 then
     note(("slot %d %d: %.2f,%.2f -> %.2f,%.2f"):format(a.slot,crossing[a.slot] or 0,starts[a.slot][1],starts[a.slot][2],a.x,a.z))
    end end
   end
  end end end
 end
 local ok,why=xpcall(function()
  for _,phase in ipairs({{"chapter1","open",1,0},{"chapter2","alert",5,0},{"chapter3","works",6,0},{"chapter3","raised",7,2},{"chapter4","fort",8,2}}) do
   c:selectChapter(phase[1])
   c.g.story.day,c.g.story.materials=phase[3],phase[4]
   assert(c:prepareBattleRoutes()==phase[2])
   marchUnits(phase[2],sampleMatrix(phase[2],March))
   note("native paths and marching actors sampled: "..phase[2])
   D.sleep()
  end
  local short=March[4][1]
  assert(#short.points==4 and short.points[2][1]==143.9 and short.points[3][1]==145.6
   and math.abs(short.length-20.4)<.001,"4->1 gate shortcut changed")
 end,debug.traceback)
 c:close()
 D.Content:save(out.."/route-centers.csv",table.concat(tableRows,"\n"))
 D.Content:save(out.."/marching-allies.csv",table.concat(unitRows,"\n"))
 note(("unsupported water: %d center samples, %d marching-ally samples"):format(wetCenters,wetAllies))
 note(("arch crossing coverage: %d crossing orders unobserved; %d soldiers short of both deck markers at ETA"):format(emptyCrossings,missed))
 if not ok then error(why,0) end
 if not baseline then assert(wetCenters==0 and wetAllies==0 and emptyCrossings==0,"unsupported water or failed crossing on a march") end
end
