-- Called by an isolated engine runner. Dev.Entry is the installed Dora file runner.
return function(project,taskDir,proof,restart)
    local D=require("Dora");local A=D.App
    local lines={}
    local function note(t) lines[#lines+1]=t;assert(D.Content:save(proof.."/trace.txt",table.concat(lines,"\n"))) end
    local function waitFor(fn,what)
        local limit=A.runningTime+12
        repeat D.sleep() until fn() or A.runningTime>=limit
        assert(fn(),what)
    end
    local function shot(name)
        local file="S:/"..name..".tga";D.sleep(.2);local actual=A:saveScreenshot(file);note("capture requested "..file.." engine="..tostring(actual))
        waitFor(function() return D.Content:exist(file) end,"capture "..name)
    end
    -- Do not bind the existing development server's HTTP/WS ports in this private process.
    package.loaded["Script.Dev.WebServer"]={}
    local runner=require("Script.Dev.Entry")
    local g,stopGame
    local test={checkpoint=taskDir.."/workspace_delivery/test-data/checkpoint.txt",
        onReady=function(game,stop) g=game;stopGame=stop end}
    local file=taskDir.."/preview"
    note(("engine=%s workDir=%s file=%s"):format(A.version,project,file))
    local ok,err=runner.enterEntryAsync({entryName="preview",fileName=file,workDir=project,
        projectRoot=project,runKind="file",argument={acceptance=test}})
    assert(ok,tostring(err));waitFor(function() return g~=nil end,"workspace host/onReady")
    local status=runner.getCurrentEntryStatus()
    assert(status.running and status.kind=="file" and status.fileName==file)
    note(("Dora file runner status=%s frame=%dx%d registry=%d bodies=%d"):format(tostring(status.kind),A.bufferSize.width,A.bufferSize.height,g.registry.count,g.native.count))
    assert(g.registry.count==224 and g.native.count==260)
    assert(g.registry.items.player.node.animationCount==5)
    local resolved=D.Content:getFullPath("models/GuSuchuan-actions.glb")
    assert(resolved:gsub("\\","/"):find(taskDir.."/models/",1,true),resolved)
    note("resolved hero="..resolved.." clips=5")
    if restart then
        assert(g:restore() and g.story.name=="回接试玩" and g.story.step==2)
        note("fresh process recovered custom name, stage 2, feet="..g.map.x..","..g.map.y)
    else
        assert(g.story.page=="声明");shot("workspace-intro")
        g.story:advanceIntro();g.story:advanceIntro();g.story:advanceIntro("回接试玩");g:save()
        assert(g:restore() and g.story.name=="回接试玩")
        local x,z=g.map.x,g.map.y;assert(g:guide())
        waitFor(function() local who,d=g:nearest();return who=="boat" and d<=1.45 end,"walk to boatman")
        assert((x-g.map.x)^2+(z-g.map.y)^2>.25);assert(g:interact())
        note(("walk %.3fH and speak to boatman; actual page=%s"):format(math.sqrt((x-g.map.x)^2+(z-g.map.y)^2),g.story.page))
        shot("workspace-boatman");assert(g:interact() and g.story.step==2)
    end
    stopGame();waitFor(function() return test.finished end,"shared host exit")
    assert(not D.Mouse.relativeMode and not g.root.parent)
    note("preview finished; scene detached, relative mouse released")
end
