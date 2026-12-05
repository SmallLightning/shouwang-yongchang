local D=require("Dora")
local V=D.Vec3
local director=D.Director
local folder="__STAGE__"
local root=D.Path(folder,"tasks","YC-012A")
local capture=D.Path(folder,"capture")
local search=D.Content.searchPaths
table.insert(search,1,root)
D.Content.searchPaths=search

local actors={}
local matchEnv=setmetatable({PROBE_MODEL=function(n,i,j)
    if i<=3 then actors[i]=actors[i] or {}; actors[i][j]=n end
end},{__index=_G})
local matched=assert(load(assert(D.Content:load("matched_view.lua")),"@matched_view.lua","t",matchEnv))()
package.loaded.encounter_view=matched
local overlay=require("map-selection-overlay")
local mounts=assert(load(assert(D.Content:load("GEAR_CONFIG.lua")),"@GEAR_CONFIG.lua"))()
local bows=assert(load(assert(D.Content:load("BOW_CONFIG.lua")),"@BOW_CONFIG.lua"))()
assert(bows[5].id=="C4")
local configs={bows[5],mounts[2].fitted,mounts[3].fitted}
configs[1].name="bow"
local function node(parent)
    local item=D.Node3D()
    parent:addChild(item)
    return item
end
local function attach(parent,actor,part)
    local start=node(parent)
    start.position,start.angleY,start.scale=actor.position,actor.angleY,actor.scale
    local pivot=node(start)
    pivot.position=V(table.unpack(part.location))
    local yaw=node(pivot)
    local pitch=node(yaw)
    local roll=node(pitch)
    local x,y,z,w=table.unpack(part.rotation)
    yaw.angleY=math.deg(math.atan(2*(x*z+w*y),1-2*(x*x+y*y)))
    pitch.angleX=math.deg(math.asin(math.max(-1,math.min(1,2*(w*x-y*z)))))
    roll.angleZ=math.deg(math.atan(2*(x*y+w*z),1-2*(x*x+z*z)))
    local equip=assert(D.Model3D("models/"..part.name..".glb"))
    assert(equip.materialCount>0)
    equip.scale=V(part.scale,part.scale,part.scale)
    roll:addChild(equip)
    return start
end

local pending,pressed,panelBounds
local overlayMode="off"
local nativeUI=require("ImGui")
local wrapped=setmetatable({Button=function(text,...)
    local native=nativeUI.Button(text,...)
    local activated=pending and string.find(text,pending,1,true)==1
    if activated then
        pressed=text
        pending=nil
        print("[YCFULL] BUTTON "..text)
    end
    return native or activated
end,Begin=function(name,flags,inside)
    return nativeUI.Begin(name,flags,function()
        inside()
        local p,size=nativeUI.GetWindowPos(),nativeUI.GetWindowSize()
        panelBounds={x=p.x,y=p.y,w=size.x,h=size.y}
    end)
end},{__index=nativeUI})
local panelEnv=setmetatable({require=function(name)
    if name=="ImGui" then return wrapped end
    return require(name)
end},{__index=_G})
local newPanel=assert(load(assert(D.Content:load("panel.lua")),"@panel.lua","t",panelEnv))()

local simulated={leftButtonPressed=false,rightButtonPressed=false,position=D.Vec2(0,0),delta=D.Vec2(0,0),wheel=D.Vec2(0,0)}
local keyboard={isKeyDown=function() return false end,isKeyPressed=function() return false end}
local hostDora=setmetatable({Mouse=simulated,Keyboard=keyboard},{__index=D})
local env=setmetatable({require=function(name)
    if name=="Dora" then return hostDora end
    if name=="panel" then
        return function(g)
            local main=newPanel(g)
            return function()
                main()
                overlay.draw(overlay.layout(g,overlayMode,panelBounds))
            end
        end
    end
    return require(name)
end},{__index=_G})
local entry=assert(load(assert(D.Content:load("entry.lua")),"@entry.lua","t",env))()

local function activate(label)
    pressed=nil
    pending=label
    local limit=D.App.runningTime+3
    repeat D.sleep() until pressed or D.App.runningTime>limit
    assert(pressed,"panel unavailable: "..label)
end
local function panTo(cam,foot,x,z)
    for _=1,180 do
        local dx,dz=x-cam.cx,z-cam.cz
        local d=math.sqrt(dx*dx+dz*dz)
        if d<.001 then break end
        local dt=math.min(.1,d/24)
        cam:input(dx/d,dz/d,0,dt)
        cam:update(dt,foot)
    end
    assert(math.abs(cam.cx-x)<.001 and math.abs(cam.cz-z)<.001)
end
local function zoomTo(cam,foot,value)
    cam:input(0,0,-math.log(value/cam.commandZoom)/.12,.016)
    cam:update(.7,foot)
    assert(math.abs(cam.commandZoom-value)<.00001)
end

local function test(g,stop)
    g.testing=true
    local s=g.story
    local story=require("story")
    local data=require("registry_data")
    s:advanceIntro(); s:advanceIntro(); s:advanceIntro("")
    for _=1,6 do assert(s:act(story.nodes[s.step][2]));assert(s:finishTalk()) end
    assert(s.page=="演练" and s.step==6 and s.battle.phase=="部署")
    local b=s.battle
    assert(g.cam.commandZoom==55)
    local x,z=table.unpack(data.targets.de.point)
    g.map.x,g.map.y,g.map.z=x,z,g.map:elevation(x,z)
    g.cam:switch("Command",g:foot())
    g.cam.cx,g.cam.cz=93,64
    g.cam:update(.7,g:foot())
    g:tick(0,0,0)
    for i,unit in ipairs(actors) do
        for j,actor in ipairs(unit) do
            local lo,hi=actor:getLocalBoundsMin(),actor:getLocalBoundsMax()
            assert(math.abs((hi.y-lo.y)*actor.scale.y-.7)<.0001)
            print(string.format("[YCFULL] HEIGHT %d %d %.8f",i,j,(hi.y-lo.y)*actor.scale.y))
            attach(g.encounterView.squads[i],actor,configs[i])
        end
    end
    local function shot(tag)
        D.sleep(.20)
        local p=g.encounterView.squads[2].position
        print(string.format("[YCFULL] STATE %s %d %d %s %.6f %.6f %.6f %.6f %.6f %.3f",
            tag,b.selected,b.orders,b.phase,b.clock,b.units[2].eta,p.x,p.z,g.cam.cx,g.cam.commandZoom))
        print(string.format("[YCFULL] PANEL %s %.2f %.2f %.2f %.2f",tag,panelBounds.x,panelBounds.y,panelBounds.w,panelBounds.h))
        for _,lab in ipairs(overlay.layout(g,overlayMode,panelBounds)) do
            print(string.format("[YCFULL] LABEL %s %d %s %.3f %.3f %.3f %.3f %s %s",
                tag,lab.id,lab.kind,lab.requested_x,lab.requested_y,lab.x,lab.y,tostring(lab.selected),lab.text))
        end
        local file=D.Path(capture,tag.."_FULL.tga")
        D.App:saveScreenshot(file)
        local deadline=D.App.runningTime+4
        repeat D.sleep() until D.Content:exist(file) or D.App.runningTime>deadline
        assert(D.Content:exist(file),file)
        local done=false
        assert(director:captureGameAsync(D.Path(capture,tag..".png"),function(ok,clock,size)
            assert(ok,tag)
            print(string.format("[YCFULL] FRAME %s %.7f %dx%d",tag,clock,size.width,size.height))
            done=true
        end))
        repeat D.sleep() until done
    end
    local function click(name,right,worldX,worldZ)
        local mx,my=overlay.project(g.cam,V(worldX,0,worldZ))
        local view,win=D.View.size,D.App.visualSize
        assert(mx and mx>=0 and my>=0 and mx<view.width and my<view.height,"click offscreen")
        simulated.position=D.Vec2(mx*win.width/view.width,my*win.height/view.height)
        local before,orders=b.selected,b.orders
        local key=right and "rightButtonPressed" or "leftButtonPressed"
        simulated[key]=true
        D.sleep(.12)
        simulated[key]=false
        D.sleep(.12)
        print(string.format("[YCFULL] CLICK %s %.4f %.4f %d %d %d %d",
            name,mx,my,before,b.selected,orders,b.orders))
    end
    D.sleep(.5)
    assert(director:beginGameCapture())
    print("[YCFULL] BOOT "..D.App.version.." GAME_ZOOM "..g.cam.commandZoom)
    local v,visual,win,buf=D.View.size,D.App.visualSize,D.App.winSize,D.App.bufferSize
    print(string.format("[YCFULL] SIZES %.1f %.1f %.1f %.1f %.1f %.1f %.1f %.1f",v.width,v.height,visual.width,visual.height,win.width,win.height,buf.width,buf.height))
    shot("A_55_BASE")
    overlayMode="all"
    shot("B_55_LABELS")
    local hidden=g.encounterView.squads[3].position
    local hx,hy=overlay.project(g.cam,V(hidden.x,0,hidden.z))
    assert(hx<=560 and hy<=340,"expected shield under original entry click guard")
    click("PANEL_GUARD_55",false,hidden.x,hidden.z)
    assert(b.selected==1 and b.orders==2,"panel guard allowed a map selection")
    activate("枪队2")
    assert(b.selected==2)
    shot("C_55_SPEAR_PANEL")
    activate("弓队1")
    assert(b.selected==1)
    zoomTo(g.cam,g:foot(),105)
    overlayMode="off"
    shot("D_105_BASE")
    overlayMode="all"
    shot("E_105_LABELS")
    local p=g.encounterView.squads[2].position
    if select(2,overlay.project(g.cam,V(p.x,0,p.z)))<=340 then
        panTo(g.cam,g:foot(),p.x,p.z)
    end
    click("PICK_SPEAR_105",false,p.x,p.z)
    assert(b.selected==2)
    shot("F_105_SPEAR_CLICK")
    zoomTo(g.cam,g:foot(),55)
    local destination=require("march")[3][3].points[1]
    local dx,dz=table.unpack(destination)
    panTo(g.cam,g:foot(),dx,dz)
    click("ORDER_WATER_55",true,dx,dz)
    assert(b.units[2].to==3 and b.units[2].eta>0 and b.orders==1)
    panTo(g.cam,g:foot(),p.x,p.z)
    activate("开始本波")
    assert(b.phase=="交战")
    shot("G_ROUTE_BEGIN")
    for _=1,24 do g:tick(.1,0,0) end
    g:tick(0,0,0)
    assert(math.abs(b.clock-2.4)<.00001 and b.units[2].eta>0)
    shot("H_ROUTE_MOVING")
    director:endGameCapture()
    stop()
end

D.thread(function()
    local width,height=__WIDTH__,__HEIGHT__
    D.App.winSize=D.Size(width,height)
    local limit=D.App.runningTime+5
    repeat D.sleep() until D.App.bufferSize.width==width and D.App.bufferSize.height==height or D.App.runningTime>limit
    assert(D.App.bufferSize.width==width and D.App.bufferSize.height==height,"requested test size unavailable")
    entry("play",capture,{onReady=test,checkpoint=D.Path(capture,"probe-save.txt")})
    print("[YCFULL] DONE 8")
    D.App:shutdown()
end)
