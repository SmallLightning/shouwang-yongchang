-- YC-004A owns its scene, its camera and its own HUD.
local Dora = require("Dora")
local Projection = require("Script.Chapter01.Projection")
local Layers = require("Script.Chapter01.RenderLayers")
local Model = require("Script.Chapter01.WhiteboxModel")
local View = require("Script.Chapter01.WhiteboxView")

local Scene={tag="YC-004A-whitebox",uiTag="YC-004A-whitebox-ui"}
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
    backdrop:drawRect(Rect(0,644,1280,76),Color(0xfff7f2e7),0)
    backdrop:drawSegment(Vec(28,644),Vec(1252,644),.6,Color(0xffb3a38b))
    board:addChild(backdrop)
    label(board,"守望·永昌  /  1556 水乡聚落",31,693,23)
    label(board,"YC-004A 白盒 v01   ·   MAP-003 v02",33,663,14,0xff665c4a)
    label(board,"WASD / 方向键移动   G 区域框   P 未来规划   N NPC 占位",1248,663,14,0xff665c4a,true)
    local status=label(board,"",1248,693,16,0xff504535,true)

    local plan=Dora.Node()
    board:addChild(plan,3)
    local paper=Dora.DrawNode()
    paper:drawRoundedRect(Rect(30,584,505,47),4,Color(0xffefe4cc),.75,Color(0xffad8755))
    plan:addChild(paper)
    label(plan,"未来规划 / 非1556实景 / 游戏化候选",41,614,16,0xff694e2f)
    label(plan,"运输口 A：平时运粮，战时可关闭或看守",42,595,13,0xff694e2f)
    plan.visible=false
    return status,plan
end

local function frame(projection,corners)
    local left,bottom,right,top=math.huge,math.huge,-math.huge,-math.huge
    for _, p in ipairs(corners) do
        local x,y=projection:gridToWorld(p[1],p[2])
        left,bottom,right,top=math.min(left,x),math.min(bottom,y),math.max(right,x),math.max(top,y)
    end
    local zoom=math.min(1210/(right-left),578/(top-bottom+36))
    return {x=(left+right)/2,y=(bottom+top)/2+32/zoom,zoom=zoom}
end

function Scene.mount(data,options)
    local projection=Projection.new(data.projection)
    local model=Model.new(data)
    local world=Dora.Node()
    local ui=Dora.AlignNode(true)
    local board=Dora.Node()
    ui:addChild(board)
    local status,planHeader=buildHud(board)

    local layers=Layers.new(world)
    local terrain=View.build(layers,data,projection,model)
    local actor=View.player()
    local camera=Dora.Camera2D(Scene.tag)
    local frames={overview=frame(projection,data.terrain)}
    local function detail(id,site,zoom)
        local x,y=projection:gridToWorld(site[1],site[2])
        frames[id]={x=x,y=y+22/zoom,zoom=zoom}
    end
    detail("dock",{39,40.2},1.78)
    detail("north",{73,25},1.83)
    local current="overview"
    local last=Dora.View.size
    local function layout(metrics)
        local s=metrics.logical
        if s.width<=0 or s.height<=0 then return end
        last=s
        local f=frames[current]
        local scale=math.min(s.width/1280,s.height/720)
        camera.position,camera.zoom=Vec(f.x,f.y),f.zoom*scale
        board.scaleX,board.scaleY=scale,scale
        board.position=Vec((s.width-1280*scale)/2,(s.height-720*scale)/2)
    end
    local function focus(id)
        assert(frames[id],"Unknown whitebox framing")
        current=id
        layout({logical=last})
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
    local function input(dt)
        local keyboard=Dora.Keyboard
        if keyboard:isKeyDown("P") then setPlanning(not terrain.planning.visible) end
        if keyboard:isKeyDown("G") then terrain.outlines.visible=not terrain.outlines.visible end
        if keyboard:isKeyDown("N") then terrain.npcs.visible=not terrain.npcs.visible end
        local function is(a,b) return (keyboard:isKeyPressed(a) or keyboard:isKeyPressed(b)) and 1 or 0 end
        local x,y=is("D","Right")-is("A","Left"),is("S","Down")-is("W","Up")
        if x~=0 or y~=0 then step(x,y,math.min(dt,.15)) end
    end

    layout({logical=last})
    sync()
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
        if ui.parent then ui:removeFromParent(true) end
        if options.onDispose then options.onDispose() end
        print("[YC-004A] scene, HUD and camera cleaned")
    end
    local function destroy()
        dispose()
        if world.parent then world:removeFromParent(true) end
    end
    world:onExit(dispose)
    world:onCleanup(dispose)
    active={root=world,ui=ui,camera=camera,projection=projection,actor=actor,data=data,model=model,terrain=terrain,
        status=status,planHeader=planHeader,layout=layout,focus=focus, step=step,input=input,
        reset=function(p) model:reset(p); sync() end,setPlanning=setPlanning,destroy=destroy}
    print(("[YC-004A] 1556 whitebox mounted: %d zones, %d roads; spawn=%.2f,%.2f; overlays off")
        :format(#data.zones,#data.roads,model.x,model.y))
    return active
end

return Scene
