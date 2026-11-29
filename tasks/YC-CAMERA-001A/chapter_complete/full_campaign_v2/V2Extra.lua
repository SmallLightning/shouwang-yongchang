local D=require("Dora");local Estate=require("Estate");local fields=require("FieldActions")
return function(path)
 local log={};local function note(m)log[#log+1]=m;D.Content:save(path.."/extra.log",table.concat(log,"\n"))end
 local c=require("CamCampaign").new(function()end,D.Path(path,"campaign-v2-player.sav"));local g=c.g
 local function tick(n)for _=1,n do c:tick(.04,{dx=0,dy=0,right=0,forward=0,wheel=0},false) end end
 c:selectChapter("homestead");tick(1);local h=c.estateScene;local s=g.story
 local function offerAt(p,key)
  g.map.x,g.map.y=p[1],p[2];g.map.z=g.map:elevation(p[1],p[2])
  for _,o in ipairs(fields.options(c)) do if o.key==key then assert(o.perform());return end end
  error("missing "..key)
 end
 offerAt(h.plots[1],"bed1");assert(c.homeMenu=="plot");c.homeMenu=nil
 offerAt(h.restaurant,"restaurant");assert(c.homeMenu=="restaurant");c.homeMenu=nil
 offerAt(h.shop,"shop");assert(c.homeMenu=="shop");c.homeMenu=nil
 offerAt({h.x+3.7,h.z+1.8},"stele");assert(c.homeMenu=="memory")
 c:memoryEntry("chapter2");assert(g.story.step==15 and c.memoryReturn)
 c:tick(.02,{memoryExit=true},false);assert(g.story.optional.atHome and not c.memoryReturn)
 c:memoryEntry("challenge");c.calendar.active=false;c.calendarDay=8;tick(1);local t=c.tactics;assert(t.b and t.b.waves==3)
 assert(not t.folded)
 t:command("guideSkip");assert(t:command("squad",4));assert(t:command("zone",2));assert(t:command("move"));assert(t.b.orders==2 and t.orderPrompt)
 assert(t:command("cancel") and t.b.orders==2);assert(t:command("move"));assert(t:command("confirm") and t.b.orders==1 and t.b.units[4].eta>0)
 note("PASS open 2D board confirmation, cancellation, ETA and one order spent")
 while g.story.battle do if t.b.phase~="交战" then assert(t:command("start")) end;tick(1) end
 assert(t:acceptReport() and g.story.optional.atHome);note("PASS real stele replay + F8; 3-wave volunteered challenge and return to saved estate")
 local people=require("CombatPeople")
 local b=require("battle").new(1,{day=8});b.day=8;b.fortHeight=2.25;b.units[3].zone=4;assert(b:start())
 for i=1,315 do b:tick(.04) end
 assert(#b.siege.boats>=2 and b.siege.landed>0)
 local enemy={team="enemy",kind=2,zone=1,x=0,z=1,hp=35,stun=0}
 b.enemies={enemy};b.hero.x=0;b.hero.z=0;b.hero.yaw=0;b.hero.hp=48;b.hero.action="Attack01";b.hero.chain=1;b.hero.struck=false
 people.strike(b);local light=35-enemy.hp
 enemy.hp=35;enemy.stun=0;b.hero.struck=false;b.hero.chain=4;people.strike(b)
 assert(math.abs(light-3.45*.72)<.001 and math.abs(35-enemy.hp-11.15)<.001 and enemy.brokenUntil>b.clock)
 note("PASS water reinforcements embarked, light strike met guard, fourth strike broke guard")
 c:selectChapter("chapter4");local wide=require("battle").new(1,{day=8,estate={train1=8}})
 wide.day=8;wide.fortHeight=2.25;assert(wide:start());wide:tick(.04)
 for _,a in ipairs(wide.allies) do if a.squad==1 then assert(math.abs(g.map:elevation(a.x,a.z)-a.floorY)<.001) end end
 note("PASS all 20 fully expanded gate archers stand on the modeled wall crest")
 c:selectChapter("homestead")
 local e=Estate.state(g.story)
 for i,r in ipairs(Estate.recipes) do
  e.order=i;e["food"..r[2]]=1;e.fish=1;e.flour=1;local coins=e.coins
  assert(c:estateAction("cook",i) and e.coins==coins+r[3]);assert(not c:estateAction("cook",i))
 end
 for i=1,10 do e.coins=5;assert(c:estateAction("buyFurn",i));assert(c:estateAction("place",i,{id=i,rot=i%4}));assert(not c:estateAction("place",i,{id=i,rot=0}));assert(c:estateAction("recover",i)) end
 note("PASS all 4 recipes, 10 furniture SKUs, occupied-cell rejection and recovery")
 c:selectChapter("chapter3");g.story.grain=1;g.story.ap=1;c.calendar.active=false;tick(1)
 offerAt(h.drill,"drill");assert(c.homeMenu=="drill")
 for i,day in ipairs({1,4,6,8}) do local b=require("battle").new(1,{day=day});assert(b.units[1].count==4+2*i) end
 note("PASS physical training trigger, base rosters 6/8/10/12")
 c:selectChapter("chapter4")
 local s=g.story;s.step=30;s.page="探索";s.day=9;c.calendarDay=9;c.calendarStory=s
 c.calendar.active=false;local e=Estate.state(s)
 assert(c:estateAction("plant",1,1) and c:estateAction("water",1))
 for _=1,230 do c:updateEstate(.1) end
 assert(c:estateAction("harvest",1) and e.food1==1 and not e.raid)
 note("PASS cultivation on day 9 before entering free play")
 c:close()
end