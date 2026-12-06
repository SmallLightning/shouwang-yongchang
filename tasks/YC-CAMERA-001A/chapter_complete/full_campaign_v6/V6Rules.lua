local M={}
function M.check(log)
 local E=require("Estate");local T=require("TerrainAffinity")
 local b={units={{zone=1,eta=0,count=6}}}
 local enemy={team="enemy",kind=2};local ally={team="ally",squad=1,kind=2,skin=2}
 assert(math.abs(T.apply(b,enemy,ally,12)-10)<.0001)
 ally.skin=4;assert(T.apply(b,enemy,ally,12)==12)
 ally.skin=3;ally.kind=3;assert(T.apply(b,enemy,ally,12)==10)
 b.units[1].eta=1;assert(T.apply(b,enemy,ally,12)==12)
 b.units[1].eta=0;b.units[1].zone=2;ally.kind=1;ally.skin=1;assert(T.apply(b,ally,enemy,8)==10)
 assert(T.apply(b,{team="ally",squad=1,oil=true},enemy,8)==10)
 b.units[1].zone=3;assert(T.apply(b,ally,enemy,10)==12);ally.kind=3;assert(T.apply(b,ally,enemy,10)==10)
 log("PASS actual damage function: front resilience 1.20, flank arrow/oil 1.25, water intercept 1.20; reserves and transit excluded")
 local story=require("story").new();local batt=require("battle").new(1,story);local P=require("CombatPeople");assert(batt:start())
 local h=batt.hero;local e=batt.enemies[1];e.x,e.z=h.x,h.z+.65;e.target=h;e.stun=0;e.kind=2;e.cool=.15;batt.heroMode=true
 local flat={
  clear=function()return true end,elevation=function()return 0 end,
  bridgeHeight=function()return 0 end,waterAt=function()return false end,
 }
 P.heroInput(batt,{roll=true},0,.016,flat)
 assert(h.perfect==1 and batt.slow==.25 and h.bonus==2)
 local before=batt.clock;P.tick(batt,.20);assert(math.abs(batt.clock-before-.07)<.00001)
 log("PASS perfect dodge: 250 ms wall duration at 0.35x with real incoming attack and armed counter")
 local saved={};local house=E.state(saved);house.coins=120
 assert(not E.act(saved,"buyFurn",13))
 for i=1,3 do assert(E.act(saved,"buyFurn",i) and E.act(saved,"place",i,{id=i,rot=0})) end
 assert(house.rank==2 and E.elegance(house)==9 and E.act(saved,"buyFurn",13))
 assert(E.act(saved,"recover",1) and E.elegance(house)==6 and house.rank==2)
 for _,i in ipairs({1,2,5,6}) do
  local r=E.recipes[i];house.order=i;house["food"..r[2]]=1;house[r[4]]=1;local coins=house.coins
  assert(E.act(saved,"cook",i));assert(house.coins==coins+r[3] and house[r[4]]==0)
 end
 assert(house.favor==4)
 local decoded={};assert(E.unpack(decoded,E.pack(saved)) and decoded.estate.rank==2 and decoded.estate.furn13==1)
 log("PASS four named dishes consume harvest and pantry, pay copper and favor; unique furniture milestones and permanent rare lamp survive save decode")
end
return M