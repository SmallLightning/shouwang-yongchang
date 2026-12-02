local Dora=require("Dora")
local Projection=require("Script.Chapter01.Projection")
local Layers=require("Script.Chapter01.RenderLayers")
local Follow=require("Script.Chapter01.FollowCamera")
local LegacyView=require("Script.Chapter01.WhiteboxViewV02")
local Model=require("Script.Chapter01.BuildingScaleModel")
local View=require("Script.Chapter01.BuildingScaleView")

local Scene={tag="YC-005A-scale-lab",uiTag="YC-005A-scale-ui"}
local Vec,Color,Rect=Dora.Vec2,Dora.Color,Dora.Rect
local director=Dora.Director
local active

local function label(board,content,x,y,size,right)
    local n=assert(Dora.Label("sarasa-mono-sc-regular",size))
    n.anchor=Vec(right and 1 or 0,.5)
    n.position,n.text,n.color=Vec(x,y),content,Color(0xff45463a)
    board:addChild(n,2)
    return n
end

function Scene.mount(data)
    if active then active.destroy() end
    local config={}
    for k,v in pairs(data.oldProjection) do config[k]=v*data.unitsPerHeight end
    local projection=Projection.new(config)
    local model=Model.new(data)
    local world,layers=Dora.Node()
    layers=Layers.new(world)
    layers.ground:addChild(View.layout(projection,data))
    local actor=LegacyView.player()
    local camera=Dora.Camera2D(Scene.tag)
    local x0,y0,x1,y1=table.unpack(data.bounds)
    local bounds={{x0,y0},{x1,y0},{x1,y1},{x0,y1}}
    local rig=Follow.new({terrain=bounds,zones={{polygon={{-8.2,-5},{7.7,-5},{7.7,3.3},{-8.2,3.3}}}},roads={}},
        projection,{detailSeconds=8})
    local function site(id,x,y)
        local wx,wy=projection:gridToWorld(x,y)
        return {id=id,x=wx,y=wy}
    end
    rig.sites={site("house",1.55,.95),site("rotating",4.3,-.25),site("hall",-4.1,-4.1)}
    local ui,board=Dora.AlignNode(true),Dora.Node()
    ui:addChild(board)
    local paper=Dora.DrawNode()
    paper:drawRect(Rect(0,668,1280,52),Color(0xffeee9da),0)
    paper:drawSegment(Vec(24,668),Vec(1256,668),.6,Color(0xffbcb298))
    board:addChild(paper)
    label(board,"守望·永昌  /  建筑尺度与朝向试验",25,701,20)
    label(board,"WASD 移动   C 比例   R 转向   B 屋脊   G 标尺   V 总览   T 近景",1252,680,12,true)
    local status=label(board,"",1252,700,14,true)
    local debugNote=label(board,"人物 1H   金：门洞   灰绿：檐口   深褐：屋脊   背向入口剖视",25,680,12)

    local ruler=Dora.DrawNode()
    local h=config.elevation
    local ink=Color(0xff6d7858)
    ruler:drawSegment(Vec(-12,0),Vec(-12,h),.61,ink)
    ruler:drawSegment(Vec(-14,0),Vec(-10,0),.55,ink)
    ruler:drawSegment(Vec(-14,h),Vec(-10,h),.55,ink)
    layers.debug:addChild(ruler)
    local rulerText=assert(Dora.Label("sarasa-mono-sc-regular",10))
    rulerText.text,rulerText.color,rulerText.position="1H",ink,Vec(-20,h*.5)
    ruler:addChild(rulerText)
    local state={root=world,ui=ui,actor=actor,camera=camera,rig=rig,model=model,projection=projection,
        items={},debug=false,keyboard=true}
    local function rebuild()
        for id,item in pairs(state.items) do
            for _,face in ipairs(item.faces) do
                face.node:removeFromParent(true)
                layers.entries[id.."-"..face.id]=nil
            end
            item.roof:removeFromParent(true)
            item.base.parent:removeFromParent(true)
            item.debug:removeFromParent(true)
            item.meter:removeFromParent(true)
            layers.entries[id.."-roof"]=nil
        end
        state.items={}
        for _,building in ipairs(model.buildings) do
            local item=View.build(projection,model,building,layers)
            item.debug.visible=state.debug
            state.items[building.id]=item
        end
        layers:sortDepth()
    end
    local function sync()
        local x,y=projection:gridToWorld(model.x,model.y,model.z)
        layers:place("lab-player",actor,Vec(x,y),"actor")
        ruler.position=actor.position
        layers:sortDepth()
    end
    local function update(dt,snap)
        local x,y=projection:gridToWorld(model.x,model.y)
        rig:advance(dt,actor.position.x,actor.position.y,x,y,snap)
        camera.zoom,camera.position=rig.zoom*rig.scale,Vec(rig.x,rig.y)
        local preset=data.presets[model.index]
        local mode=({follow="跟随",overview="总览",detail="近景"})[rig.mode]
        local name=({north="北",east="东",south="南",west="西"})[model.facing]
        local value=("%s   %s  %.2fH   门 %.2f × %.2fH   样屋朝%s · %s脊"):format(mode,
            ({"低档","中档","高档"})[model.index],preset.ridge,model.buildings[2].doorWidth,preset.doorHeight,name,model.ridgeAxis=="across" and "横" or "纵")
        if value~=status.text then status.text=value end
        for _,item in pairs(state.items) do
            local u,v=model:localPoint(item.spec,model.x,model.y)
            local inside=math.abs(u)<item.spec.width/2 and math.abs(v)<item.spec.depth/2
            local entry=item.faces[1]
            local rearStudy=state.debug and not entry.visibleFromCamera
                and math.abs(u)<item.spec.doorWidth/2+.15
                and v>=item.spec.depth/2 and v<=model:apron(item.spec)+.08
            local target=rearStudy and .14 or (inside and .28 or 1)
            item.roof.opacity=snap and target or target+(item.roof.opacity-target)*math.exp(-dt*12)
            for _,face in ipairs(item.faces) do
                if face.node.visible or face.entrance then
                    face.node.opacity=rearStudy and not face.entrance and .19 or 1
                end
            end
            entry.node.visible=entry.visibleFromCamera or rearStudy
        end
    end
    function state.layout(metrics)
        local size=metrics.logical
        if size.width<=0 or size.height<=0 then return end
        rig:resize(size.width,size.height)
        local scale=rig.scale
        board.scaleX,board.scaleY=scale,scale
        board.position=Vec((size.width-1280*scale)/2,(size.height-720*scale)/2)
        if rig.zoom then camera.zoom=rig.zoom*scale end
    end
    function state.setDebug(enabled)
        state.debug,debugNote.visible,ruler.visible=enabled,enabled,enabled
        for _,item in pairs(state.items) do item.debug.visible=enabled end
    end
    function state.set(index,facing,ridgeAxis)
        if not model:set(index,facing,ridgeAxis) then return false end
        rebuild()
        sync()
        return true
    end
    function state.reset(x,y)
        model:reset(x,y)
        sync()
        update(0,true)
    end
    function state.step(dx,dy,dt)
        local x,y,z=model.x,model.y,model.z
        model:move(dx,dy,dt)
        if x~=model.x or y~=model.y or z~=model.z then sync() end
    end
    function state.input(dt)
        if not state.keyboard then return end
        local keys=Dora.Keyboard
        if keys:isKeyDown("G") then state.setDebug(not state.debug) end
        if keys:isKeyDown("C") then state.set(model.index%#data.presets+1,model.facing) end
        if keys:isKeyDown("R") then
            local index=({north=1,east=2,south=3,west=4})[model.facing]
            state.set(model.index,data.facings[index%#data.facings+1])
        end
        if keys:isKeyDown("B") then
            state.set(model.index,model.facing,model.ridgeAxis=="across" and "depth" or "across")
        end
        if keys:isKeyDown("V") then rig:setMode(rig.mode=="overview" and "follow" or "overview") end
        if keys:isKeyDown("T") then
            if rig.mode=="detail" then rig:setMode("follow") else
                rig:enterDetail(actor.position.x,actor.position.y)
            end
        end
        local function axis(a,b) return (keys:isKeyPressed(a) or keys:isKeyPressed(b)) and 1 or 0 end
        state.step(axis("D","Right")-axis("A","Left"),axis("S","Down")-axis("W","Up"),dt)
    end
    state.update=update
    state.layers=layers
    rebuild()
    state.setDebug(false)
    state.layout({logical=Dora.View.size})
    sync()
    update(0,true)
    director.entry:addChild(world,0,Scene.tag)
    director.ui:addChild(ui,0,Scene.uiTag)
    director:pushCamera(camera)
    local closed=false
    local function dispose()
        if closed then return end
        closed=true
        active=nil
        director:removeCamera(camera)
        if ui.parent then ui:removeFromParent(true) end
        if state.onDispose then state.onDispose() end
    end
    function state.destroy()
        dispose()
        if world.parent then world:removeFromParent(true) end
    end
    world:onExit(dispose)
    world:onCleanup(dispose)
    active=state
    return state
end

return Scene
