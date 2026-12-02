local D=require("Dora");local A=D.App
local Story=require("story")
local C=require("registry_data")
return function(mode,dir,g,note)
    local function shot(id)
        local path=dir.."/"..id..".tga";D.sleep(.12);A:saveScreenshot(path)
        local limit=A.runningTime+6;repeat D.sleep() until D.Content:exist(path) or A.runningTime>limit
        assert(D.Content:exist(path),id)
        local p=g.cam.node.position
        note(("frame %s %s camera=%.3f,%.3f,%.3f player=%.3f,%.3f,%.3f step=%d"):format(id,g.cam.mode,p.x,p.y,p.z,g.map.x,g.map.z,g.map.y,g.story.step))
    end
    local s=g.story;local map=g.map;local reg=g.registry
    if mode=="restart" then
        g.savePath="W:/_runtime/restart-check.txt"
        assert(g:restore() and g.story.page=="结尾" and g.story.step==15 and g.story.day==3)
        note("fresh process: previous FHD ending checkpoint loaded, name="..g.story.name)
        return
    end
    s:advanceIntro();s:advanceIntro();s:advanceIntro("")
    assert(s.name=="顾溯川")
    g:save();assert(g:restore());s=g.story
    note("restored default name, day 1 checkpoint")
    D.sleep(.8)
    shot("dock")
    local frames={"frame,engine_s,ms,draws,triangles,visible,modelInstances"}
    note(("benchmark-start %.6f"):format(A.runningTime))
    local last=A.totalTime
    for i=1,240 do
        D.sleep();local t=A.totalTime;local v=D.Director.entry.stats
        frames[#frames+1]=("%d,%.6f,%.4f,%d,%d,%d,%d"):format(i,t,(t-last)*1000,v.drawCalls,v.triangles,v.visibleVisuals,v.modelInstanceCount)
        last=t
    end
    note(("benchmark-end %.6f"):format(A.runningTime))
    D.Content:save(dir.."/frames.csv",table.concat(frames,"\n"))
    if mode~="FHD" then return end
    local node=g.cam.node
    for _,modeName in ipairs({"FirstPerson","Command","Explore"}) do
        local tick=g.ticks;g.cam:switch(modeName,g:foot());D.sleep(.68)
        assert(g.ticks>tick and g.cam.node==node)
        if modeName=="Command" then g.cam.cx,g.cam.cz=85,55;g.cam.commandZoom=171;D.sleep(.1) end
        shot(modeName)
    end
    local backup=s:encode(map.x,map.y)
    local function setup(x,z)
        map.x,map.y,map.z=x,z,map:elevation(x,z);g.vx,g.vz=0,0;g.route=nil
    end
    for _,key in ipairs({"cargo-crate","south-house-01_front","south-house-01_roof","south-house-01_door"}) do
        local item=reg.items[key];local pos=item.node.position;local spec=C.variants[key]
        assert(reg:replace(key,spec.testReplacement)==spec.testReplacement)
        assert(item.node.position.x==pos.x and item.node.position.z==pos.z)
        assert(reg:replace(key,"models/missing-review.glb")==spec.gray)
        assert(reg:replace(key,"models/marker.glb")==spec.gray)
        assert(s:encode(map.x,map.y)==backup)
    end
    local function inspectDoor(label,id)
        local b=map.byId[id or "south-house-01"];local stand=C.buildings[b.id].doorStand;setup(stand[1],stand[2])
        local x,z=map:entry(b);assert(not map:clear(x,z),"closed door")
        assert(g:operate("door") and map:clear(x,z),"open door")
        local lx,lz=map:entry(b,-b.wallThickness/2)
        assert(g.native:headroom(lx,b.plinth,lz,1),"1H head clearance")
        assert(not g.native:headroom(lx,b.plinth,lz,b.doorHeight+.12),"3D lintel above actual opening")
        note(("3D %s doorway clear 1H, blocked %.3fH, same X/Z"):format(b.id,b.doorHeight+.12))
        local ex,ez=map:entry(b,-.59);local dx,dz=ex-map.x,ez-map.y
        local length=math.sqrt(dx*dx+dz*dz)
        for i=1,math.floor(length/.03) do map.data.actor.speed=1;map:move(dx,dz,.03) end
        assert(math.sqrt((map.x-ex)^2+(map.y-ez)^2)<.12,"doorway traversal")
        D.sleep(.55);assert(g.inside==b.id and reg.items[b.id.."_roof"].alpha<.11)
        assert(not map:clear(map:world(b,b.width/2,0)),"wall")
        assert(g:operate("window"));shot("indoor-"..label)
        setup(stand[1],stand[2]);assert(g:operate("door"));assert(not map:clear(x,z))
    end
    inspectDoor("gray")
    local house=C.buildings["south-house-01"]
    local ax,az=map:entry(map.byId["south-house-01"],3.3)
    setup(ax,az);D.sleep(.65);shot("house-original")
    local before=s:encode(map.x,map.y)
    for _,k in ipairs(house.parts) do assert(reg:replace(k,C.variants[k].testReplacement)==C.variants[k].testReplacement) end
    assert(s:encode(map.x,map.y)==before);D.sleep(.15);shot("house-replacement")
    inspectDoor("review")
    for _,id in ipairs({"north-house-01","ancestral-main","granary-main"}) do inspectDoor(id,id) end
    local crate=reg.items["cargo-crate"].spec.position
    setup(crate[1]+1.25,crate[3]+1.25);D.sleep(.65);shot("crate-original")
    assert(not map:clear(crate[1],crate[3]));reg:replace("cargo-crate",C.variants["cargo-crate"].testReplacement);assert(not map:clear(crate[1],crate[3]))
    shot("crate-replacement")
    assert(not map:clear(table.unpack(map.source.probes.bridge_water)))
    note("native swap: crate, shell, roof, hinged door; same transform, blocked footprint, closed/open crossing, interior cutaway, interaction state; invalid/missing fallback")
    setup(table.unpack(C.spawn))
    g.testing=true
    -- Run continuous native simulation steps faster than wall clock; no location resets during the campaign.
    local count=0
    local function runToGoal()
        assert(g:guide(),"no walking guide step "..s.step)
        local steps=0
        repeat
            g:tick(1/40,0,0);steps=steps+1;count=count+1
            if steps%300==0 then D.sleep() end
            local who,d=g:nearest()
            if who==Story.nodes[s.step][2] and d<1.15 then g.route=nil;break end
        until not g.route or steps>4500
        local who,d=g:nearest()
        note(("day=%d step=%d near=%s %.3fH feet=%.2f,%.2f walkingTicks=%d"):format(s.day,s.step,who,d,map.x,map.y,steps))
        assert(steps<=4500 and d<=1.65 and who==Story.nodes[s.step][2],"route step "..s.step)
        g.vx,g.vz=0,0
    end
    while s.page~="结尾" do
        runToGoal()
        local who=g:nearest()
        if s.day==1 and Story.sides[who] then
            if not s.optional["1"..who] and s.ap>0 then assert(s:side(who));assert(not s:side(who)) end
        end
        assert(g:interact());assert(g:interact());if s.step==5 then assert(not s.carrying);shot("delivered") end
        local b=s.battle
        if b then
            local wave=0
            repeat
                if b.phase~="交战" then
                    if wave==0 or wave==1 then
                        local ids=wave==0 and {4,1} or {2,3}
                        for _,i in ipairs(ids) do local u=b.units[i];assert(b:order(i,u.zone%3+1));assert(math.abs(u.eta-u.path.length/2.45)<.0001) end
                        assert(not b:order(2,1))
                    end
                    assert(b:start());wave=wave+1
                    local activeTicks=g.ticks;g:tick(.025,0,0);if wave==1 then assert(b.units[4].eta>0 and b.units[4].zone~=b.units[4].to) end
                    g.cam:switch("Command",g:foot());g:tick(.1,0,0);assert(b.clock>0 and g.ticks>activeTicks)
                    g.cam:switch("Explore",g:foot())
                    if b.waves==3 and wave==2 then
                        g.cam:switch("Command",g:foot());g.cam.cx,g.cam.cz,g.cam.commandZoom=85,55,104
                        for i=1,24 do g:tick(.025,0,0) end;shot("wave2")
                        g.cam:switch("Explore",g:foot())
                    end
                end
                b:intent(b:threat());g:tick(.05,0,0);if g.ticks%100==0 then D.sleep() end
            until not s.battle
            note(("encounter finished waves=%d loss=%d aid=%d"):format(wave,b.loss,b.aid))
        end
        assert(count<50000)
    end
    assert(s.day==3 and s.step==15 and s.loss>=0);shot("ending")
    assert(g:restore() and g.story.page=="结尾")
    assert(D.Content:save("W:/_runtime/restart-check.txt",g.story:encode(map.x,map.y)))
    g:restart();local fresh=g.story;fresh:advanceIntro();fresh:advanceIntro();fresh:advanceIntro("浮风");assert(fresh.name=="浮风" and fresh.ap==3)
    -- No optional work at all: all main nodes are still eligible, same state machine.
    while fresh.page~="结尾" do
        assert(fresh:act(Story.nodes[fresh.step][2]));assert(fresh:finishTalk())
        while fresh.battle do local b=fresh.battle;if b.phase~="交战" then b:start() end;fresh:tick(.05) end
    end
    note(("without side work or player intent: wounded=%d supplies=%d rescued=%d; guided campaign: %d/%d/%d"):format(fresh.wounded,fresh.suppliesLost,fresh.rescued,s.wounded,s.suppliesLost,s.rescued))
    assert(not Story.decode("broken"));note("default/custom name; zero-side and AP-exhausted main; battle pause/two orders/transit; day 3 ending/checkpoint/restart passed")
    -- Additional road circuit covers the secondary bridge and both banks.
    setup(table.unpack(C.spawn));map.data.actor.speed=2.45
    for _,leg in ipairs(map.source.route) do
        for _,a in ipairs(leg.points) do
            local n=0
            while (map.x-a[1])^2+(map.y-a[2])^2>.035^2 do
                local dx,dz=a[1]-map.x,a[2]-map.y
                map:move(dx,dz,math.min(.04,math.sqrt(dx*dx+dz*dz)/2.45));n=n+1
                assert(n<1000,"circuit blocked "..leg.finish);if n%90==0 then D.sleep() end
            end
        end
        note("circuit "..leg.finish)
    end
end