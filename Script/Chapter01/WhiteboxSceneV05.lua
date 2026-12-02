-- YC-004C-R2 owns its scene, its camera and its own HUD.
local Dora = require("Dora")
local Projection = require("Script.Chapter01.Projection")
local Layers = require("Script.Chapter01.RenderLayers")
local Model = require("Script.Chapter01.WhiteboxModel")
local View = require("Script.Chapter01.WhiteboxViewV04")
local Follow = require("Script.Chapter01.FollowCameraV02")
local Occlusion = require("Script.Chapter01.LocalOcclusionV02")

local Scene={tag="YC-004C-R2-whitebox",uiTag="YC-004C-R2-whitebox-ui"}
local Vec,Color,Rect,Director = Dora.Vec2,Dora.Color,Dora.Rect,Dora.Director
local active

local function label(parent,text,x,y,size,tint,endAlign)
    local n=assert(Dora.Label("sarasa-mono-sc-regular",size))
    n.anchor=Vec(endAlign and 1 or 0,.5)
    n.text,n.position,n.color=text,Vec(x,y),Color(tint or 0xff393b32)
    parent:addChild(n,2)
    return n
end

local function buildHud(board)
    local backdrop=Dora.DrawNode()
    backdrop:drawRect(Rect(0,668,1280,52),Color(0xffeee9d9),0)
    backdrop:drawSegment(Vec(25,668),Vec(1255,668),.55,Color(0xffb4aa91))
    board:addChild(backdrop)
    label(board,"守望·永昌   /   1556 水乡聚落",26,702,20)
    local mode=label(board,"",28,680,12,0xff6a604c)
    label(board,"WASD / 方向键移动    V 总览    T 局部近景    G 区域    P 规划    N 居民",1254,681,12,0xff5f5949,true)
    local status=label(board,"",1254,702,14,0xff504535,true)

    local plan=Dora.Node()
    board:addChild(plan,3)
    local paper=Dora.DrawNode()
    paper:drawRoundedRect(Rect(26,604,345,46),4,Color(0xffefe4cc),.75,Color(0xffad8755))
    plan:addChild(paper)
    label(plan,"未来规划 / 非1556实景 / 游戏化候选",37,634,15,0xff694e2f)
    label(plan,"运输口 A：平时运粮，战时可关闭或看守",38,616,12,0xff694e2f)
    plan.visible=false

    local legend=Dora.Node()
    local legendPaper=Dora.DrawNode()
    legendPaper:drawRoundedRect(Rect(680,25,570,28),4,Color(0xf3eee9d9),.55,Color(0xffb4aa91))
    legend:addChild(legendPaper)
    for i,item in ipairs({
        {"主街及桥面",0xffa67d47},{"军事支路",0xffa66550},{"生产支路",0xff8e8549},
        {"辅助环路",0xffa28697},{"河岸步道",0xff5f836f},{"次级路线",0xff86634e},
    }) do
        local x=690+(i-1)*92
        legendPaper:drawSegment(Vec(x,39),Vec(x+13,39),1.15,Color(item[2]))
        label(legend,item[1],x+18,39,11)
    end
    board:addChild(legend,3)
    legend.visible=false
    return status,plan,legend,mode
end

function Scene.mount(data,supplement,options)
    local projection=Projection.new(data.projection)
    local model=Model.new(data)
    local world=Dora.Node()
    local ui=Dora.AlignNode(true)
    local board=Dora.Node()
    ui:addChild(board)
    local status,planHeader,debugLegend,modeLabel=buildHud(board)

    local layers=Layers.new(world)
    local terrain=View.build(layers,data,projection,model,supplement)
    local actor=View.player()
    local camera=Dora.Camera2D(Scene.tag)
    local rig=Follow.new(data,projection,options.camera,terrain.occluders)
    local occlusion=Occlusion.new(board,terrain.occluders)

    local function layout(metrics)
        local size=metrics.logical
        if size.width<=0 or size.height<=0 then return end
        rig:resize(size.width,size.height)
        local scale=rig.scale
        board.scaleX,board.scaleY=scale,scale
        board.position=Vec((size.width-1280*scale)/2,(size.height-720*scale)/2)
        if rig.zoom then camera.zoom=rig.zoom*scale end
    end

    local function updateCamera(dt,snap)
        local gx,gy=projection:gridToWorld(model.x,model.y)
        rig:advance(dt,actor.position.x,actor.position.y,gx,gy,snap)
        camera.position,camera.zoom=Vec(rig.x,rig.y),rig.zoom*rig.scale
        local mode=rig.mode
        local name=mode=="overview" and "总览"
            or mode=="detail" and (rig.site.id=="dock" and "码头近景" or "宗祠近景")
            or "角色跟随"
        local title="镜头实验 · "..name
        if modeLabel.text~=title then modeLabel.text=title end
        local footX=640+(actor.position.x-camera.position.x)*rig.zoom
        local footY=360+(actor.position.y-camera.position.y)*rig.zoom
        occlusion:update(dt,actor,footX,footY,snap)
    end

    local function enterDetail()
        return rig:enterDetail(actor.position.x,actor.position.y)
    end

    local lastX,lastY
    local function sync()
        local _,height=model:bridgeAt(model.x,model.y)
        if lastX~=model.x or lastY~=model.y then
            local x,y=projection:gridToWorld(model.x,model.y,height)
            layers:place("whitebox-player",actor,Vec(x,y),"actor")
            layers:sortDepth()
            lastX,lastY=model.x,model.y
        end
        local area=model.zone and model.zone.name or "沿路 / 开放地面"
        local value=("%s    格坐标 %.1f, %.1f"):format(area,model.x,model.y)
        if status.text~=value then status.text=value end
    end

    local function step(dx,dy,dt)
        model:move(dx,dy,dt)
        if options.onRegion then
            for _, event in ipairs(model.events) do options.onRegion(event) end
        end
        sync()
    end
    local function setPlanning(enabled)
        terrain.planning.visible=enabled
        planHeader.visible=enabled
    end
    local npcsVisible=true
    local function setNpcs(enabled)
        for _,npc in ipairs(terrain.npcs) do npc.visible=enabled end
        npcsVisible=enabled
    end
    local function setDebug(enabled)
        terrain.outlines.visible,debugLegend.visible=enabled,enabled
    end
    local function input(dt)
        local keyboard=Dora.Keyboard
        if keyboard:isKeyDown("P") then
            setPlanning(not terrain.planning.visible)
            print("[YC-004C-R2 key] P="..tostring(terrain.planning.visible))
        end
        if keyboard:isKeyDown("G") then
            setDebug(not terrain.outlines.visible)
            print("[YC-004C-R2 key] G="..tostring(terrain.outlines.visible))
        end
        if keyboard:isKeyDown("N") then
            setNpcs(not npcsVisible)
            print("[YC-004C-R2 key] N="..tostring(npcsVisible))
        end
        local function is(a,b) return (keyboard:isKeyPressed(a) or keyboard:isKeyPressed(b)) and 1 or 0 end
        local x,y=is("D","Right")-is("A","Left"),is("S","Down")-is("W","Up")
        if keyboard:isKeyDown("V") then
            rig:setMode(rig.mode=="overview" and "follow" or "overview")
        end
        if keyboard:isKeyDown("T") then
            if rig.mode=="detail" then rig:setMode("follow") else enterDetail() end
        end
        if x~=0 or y~=0 then
            local beforeX,beforeY=model.x,model.y
            step(x,y,math.min(dt,.15))
            if options.onKeyboardStep and (model.x~=beforeX or model.y~=beforeY) then
                options.onKeyboardStep(x,y)
            end
        end
    end

    layout({logical=Dora.View.size})
    sync()
    updateCamera(0,true)
    if active then active.destroy() end
    Director.entry:addChild(world,0,Scene.tag)
    Director.ui:addChild(ui,0,Scene.uiTag)
    Director:pushCamera(camera)

    local closed=false
    local function dispose()
        if closed then return end
        closed=true
        active=nil
        Director:removeCamera(camera)
        occlusion:setEnabled(false)
        occlusion.hint:removeFromParent(true)
        if ui.parent then ui:removeFromParent(true) end
        if options.onDispose then options.onDispose() end
        print("[YC-004C-R2] scene, HUD and camera cleaned")
    end
    local function destroy()
        dispose()
        if world.parent then world:removeFromParent(true) end
    end
    world:onExit(dispose)
    world:onCleanup(dispose)
    active={root=world,ui=ui,camera=camera,projection=projection,actor=actor,data=data,model=model,terrain=terrain,
        status=status,planHeader=planHeader,rig=rig,occlusion=occlusion,layout=layout,updateCamera=updateCamera,
        step=step,input=input,enterDetail=enterDetail,
        reset=function(p)
            model:reset(p)
            sync()
            updateCamera(0,true)
        end,
        setPlanning=setPlanning,setDebug=setDebug,setNpcs=setNpcs,destroy=destroy}
    print(("[YC-004C-R2] Follow mounted: %d zones, %d roads; spawn=%.2f,%.2f; G/P off and residents visible")
        :format(#data.zones,#data.roads,model.x,model.y))
    return active
end

return Scene
