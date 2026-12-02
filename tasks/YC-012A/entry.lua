local D=require("Dora")
local A=D.App
return function(mode,dir,hostOptions)
    local opts=hostOptions or {}
    local log={}
    local function note(t) log[#log+1]=t;D.Content:save(dir.."/trace.log",table.concat(log,"\n")) end
    local bands={HD={1280,720},FHD={1920,1080},QHD={2560,1440},restart={1280,720}}
    if bands[mode] then
        local w,h=table.unpack(bands[mode])
        if mode=="QHD" then A.fullScreen=true else A.winSize=D.Size(w,h) end
        local limit=A.runningTime+10
        repeat D.sleep() until A.bufferSize.width==w and A.bufferSize.height==h or A.runningTime>limit
        assert(A.bufferSize.width==w and A.bufferSize.height==h,"buffer unsupported")
    end
    if not opts.sharedHost then A.fpsLimited=true;A.targetFPS=60;D.View.vsync=false end
    note(("Dora %s win=%dx%d buffer=%dx%d"):format(A.version,A.winSize.width,A.winSize.height,A.bufferSize.width,A.bufferSize.height))
    local g=require("game").new(note,mode=="play" and (opts.checkpoint or "W:/checkpoint.txt") or dir.."/test-save.txt")
    local draw=require("panel")(g)
    local host=D.Node();D.Director.entry:addChild(host)
    local stop=false;local left,right=false,false
    host:gslot("AppEvent",function(e) if e=="WindowFocusLost" and g.cam.mode=="FirstPerson" then g.cam:switch("Explore",g:foot()) end end)
    host:schedule(function(dt)
        local dx,dz=0,0
        if mode=="play" then
            local k,m=D.Keyboard,D.Mouse
            if k:isKeyDown("F10") then stop=true end
            if g.story.page=="探索" or g.story.page=="演练" or g.story.page=="交谈" then
                if k:isKeyDown("Escape") or k:isKeyDown("1") then g.cam:switch("Explore",g:foot())
                elseif k:isKeyDown("2") then g.cam:switch("FirstPerson",g:foot())
                elseif k:isKeyDown("3") then g.cam:switch("Command",g:foot()) end
                local x=(k:isKeyPressed("D") and 1 or 0)-(k:isKeyPressed("A") and 1 or 0)
                local f=(k:isKeyPressed("W") and 1 or 0)-(k:isKeyPressed("S") and 1 or 0)
                local yaw=g.cam.mode=="FirstPerson" and g.cam.yaw or -3*math.pi/4
                dx,dz=-math.cos(yaw)*x+math.sin(yaw)*f,math.sin(yaw)*x+math.cos(yaw)*f
                if g.cam.mode=="Command" then g.cam:input(dx,dz,m.wheel.y,dt);dx,dz=0,0
                elseif g.cam.mode=="FirstPerson" then g.cam:input(m.delta.x,m.delta.y,0,dt)
                else g.cam:input(0,0,m.wheel.y,dt) end
                if g.cam.mode=="Command" and g.story.battle and ((m.leftButtonPressed and not left) or (m.rightButtonPressed and not right)) then
                    local v,win=D.View.size,A.visualSize
                    local mx,my=m.position.x*v.width/win.width,m.position.y*v.height/win.height
                    if mx>560 or my>340 then
                        local screen=D.Vec2(mx,v.height-my);local view=D.Director.entry
                        local o,r=view:getRayOrigin(screen),view:getRayDirection(screen)
                        if r.y<-.0001 then local t=-o.y/r.y;g.story.battle:ordersAt(o.x+t*r.x,o.z+t*r.z,m.leftButtonPressed,g.encounterView) end
                    end
                end
                left,right=m.leftButtonPressed,m.rightButtonPressed
                if k:isKeyDown("E") then g:interact() end
                if k:isKeyDown("F") then g:operate("door") end
                if k:isKeyDown("V") then g:operate("window") end
                if k:isKeyDown("H") then if g.route then g.route=nil else g:guide() end end
                if g.story.battle and (k:isKeyDown("J") or g.cam.mode=="FirstPerson" and m.leftButtonPressed) then g.story.battle:intent(g.sector or 1) end
            end
        end
        if not g.testing then g:tick(math.min(dt,.1),dx,dz) end
        draw();return false
    end)
    if opts.onReady then opts.onReady(g,function() stop=true end) end
    if mode=="play" then repeat D.sleep() until stop
    else require("exercise")(mode,dir,g,note) end
    host:removeFromParent();g:close();note("exit: camera removed, root and UI scheduler released; relative="..tostring(D.Mouse.relativeMode))
end