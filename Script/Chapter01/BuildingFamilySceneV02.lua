local Dora=require("Dora")
local Projection=require("Script.Chapter01.Projection")
local Model=require("Script.Chapter01.BuildingFamilyModelV02")
local View=require("Script.Chapter01.BuildingFamilyViewV02")
local Occlusion=require("Script.Chapter01.BuildingPartOcclusionV02")
local Follow=require("Script.Chapter01.FollowCamera")
local Actor=require("Script.Chapter01.WhiteboxViewV02")
local director=Dora.Director
local Vec,Rect,Color=Dora.Vec2,Dora.Rect,Dora.Color

local Scene={tag="YC-006A-building-families",uiTag="YC-006A-family-hud"}
local active

local function label(board,text,x,y,size,right,color)
    local n=assert(Dora.Label("sarasa-mono-sc-regular",size))
    n.anchor=Vec(right and 1 or 0,.5)
    n.text,n.position,n.color=text,Vec(x,y),Color(color or 0xff403c31)
    board:addChild(n,2)
    return n
end

function Scene.mount(data,options)
    if active then active.destroy() end
    local coefficients={}
    for k,v in pairs(data.projection) do coefficients[k]=v*data.unitsPerHeight end
    local projection=Projection.new(coefficients)
    local model=Model.new(data)
    local root,ui,board=Dora.Node(),Dora.AlignNode(true),Dora.Node()
    ui:addChild(board)
    local x0,y0,x1,y1=table.unpack(data.bounds)
    local edge={{x0,y0},{x1,y0},{x1,y1},{x0,y1}}
    local camera=Dora.Camera2D(Scene.tag)
    local rig=Follow.new({terrain=edge,zones={{polygon=edge}},roads={}},
        projection,{hud=51,edgeX=25,edgeY=54,detailSeconds=30})
    rig.overview.zoom=1.12
    local actor=Actor.player()

    local bar=Dora.DrawNode()
    bar:drawRect(Rect(0,669,1280,51),Color(0xffeee8d8),0)
    bar:drawSegment(Vec(24,669),Vec(1256,669),.57,Color(0xffb5a990))
    board:addChild(bar)
    label(board,"守望·永昌  /  建筑家族样板街",24,704,19,false)
    label(board,"独立比例提案 · 成年人物 1H",25,683,12,false,0xff786950)
    label(board,"WASD 移动   C 住宅档   H 宗祠档   R 转门   B 换脊   G 检视   V 总览   T 近景",1254,682,12,true)
    local line=label(board,"",1254,703,14,true)
    local debug=label(board,"",25,657,12,false,0xff533d28)
    debug.visible=false
    local behindMark=Dora.Node()
    behindMark.passOpacity=true
    board:addChild(behindMark,2)
    local chip=Dora.DrawNode()
    chip:drawRoundedRect(Rect(34,34,111,31),4,Color(0xffeee7d5),.56,Color(0xffad926a))
    behindMark:addChild(chip)
    label(behindMark,"屋后位置",61,50,12,false,0xff664e35)
    local pointer=Dora.DrawNode()
    behindMark:addChild(pointer,3)
    behindMark.opacity=0
    local hintAlpha=0
    local state={root=root,ui=ui,actor=actor,model=model,camera=camera,rig=rig,projection=projection,
        debug=false}

    local terrain,depth,meters
    local flag=true
    local function rebuild()
        if terrain then
            actor:removeFromParent(false)
            terrain:removeFromParent(true)
            depth:removeFromParent(true)
            meters:removeFromParent(true)
        end
        terrain,depth,meters=Dora.Node(),Dora.Node(),Dora.Node()
        root:addChild(terrain,0)
        root:addChild(depth,1)
        root:addChild(meters,2)
        depth:addChild(actor)
        state.world=View.build(projection,model,terrain,depth,meters)
        state.occlusion=Occlusion.new(state.world,actor)
        state.occlusion.enabled=flag
        rig.sites={}
        for _,b in ipairs(model.buildings) do
            local wx,wy=projection:gridToWorld(b.x,b.y)
            rig.sites[#rig.sites+1]={id=b.id,x=wx,y=wy+math.min(b.ridge*6,16)}
        end
    end

    local function sync()
        actor.position=Vec(projection:gridToWorld(model.x,model.y,model.z))
    end

    function state.layout(metrics)
        local size=metrics.logical
        if size.width<=0 or size.height<=0 then return end
        rig:resize(size.width,size.height)
        local scale=rig.scale
        board.position=Vec((size.width-1280*scale)/2,(size.height-720*scale)/2)
        board.scaleX,board.scaleY=scale,scale
    end

    function state.update(dt,snap)
        local x,y=projection:gridToWorld(model.x,model.y)
        rig:advance(dt,actor.x,actor.y,x,y,snap)
        camera.position,camera.zoom=Vec(rig.x,rig.y),rig.zoom*rig.scale
        state.occlusion:update(model.z,dt,snap)
        local obstructed=false
        if state.occlusion.enabled and rig.mode~="overview" then
            for _,m in ipairs(state.occlusion.list) do
                if m.active and m.coverage>=.56 and model.byId[m.owner] then
                    local b=model.byId[m.owner]
                    local u,v=model:localPoint(b,model.x,model.y)
                    if v<-b.depth/2 or math.abs(u)>b.width/2 then
                        obstructed=true
                        break
                    end
                end
            end
        end
        local target=obstructed and 1 or 0
        hintAlpha=snap and target or target+(hintAlpha-target)*math.exp(-dt*13)
        behindMark.opacity,behindMark.visible=hintAlpha,hintAlpha>.005
        if hintAlpha>.01 then
            local fx=640+(actor.x-camera.position.x)*rig.zoom
            local fy=360+(actor.y-camera.position.y)*rig.zoom
            local dx,dy=fx-48,fy-50
            local length=math.sqrt(dx*dx+dy*dy)
            if length>.1 then
                dx,dy=dx/length,dy/length
                local tip=Vec(48+dx*6,50+dy*6)
                local ink=Color(0xff957045)
                pointer:clear()
                pointer:drawSegment(Vec(48-dx*5,50-dy*5),tip,.92,ink)
                pointer:drawSegment(tip,Vec(tip.x-4*dx+3*dy,tip.y-4*dy-3*dx),.80,ink)
                pointer:drawSegment(tip,Vec(tip.x-4*dx-3*dy,tip.y-4*dy+3*dx),.80,ink)
            end
        end
        state.hintAlpha=hintAlpha
        local mode=({follow="跟随",overview="总览",detail="近景"})[rig.mode]
        local key=({"紧凑","均衡","宽裕"})[model.tier]
        local facing=({north="北",south="南",east="东",west="西"})[model.facing]
        local nextValue=("%s · 住宅%s · 宗祠%d · 样屋向%s(%s脊)"):format(mode,key,model.hallTier,facing,
            model.ridgeAxis=="across" and "横" or "纵")
        if line.text~=nextValue then line.text=nextValue end
        if state.debug then
            local b=model:closest(model.x,model.y)
            local meter=state.world.debugMeters[b.id]
            if state.debugMeter~=meter then
                if state.debugMeter then state.debugMeter.visible=false end
                state.debugMeter=meter
                meter.visible=true
            end
            local stateLine={}
            for _,mesh in ipairs(state.world.byId[b.id]) do
                if mesh.node.opacity<.985 and #stateLine<4 then
                    stateLine[#stateLine+1]=("%s #%d %.2f"):format(mesh.category,mesh.id,mesh.node.opacity)
                end
            end
            local title=("%s  门 %.2f × %.2fH  檐 %.2fH  脊 %.2fH  %s")
                :format(b.id,b.doorWidth,b.doorHeight,b.eave,b.ridge,table.concat(stateLine," / "))
            if debug.text~=title then debug.text=title end
        end
    end

    function state.setDebug(enabled)
        state.debug,debug.visible=enabled,enabled
        if state.debugMeter then state.debugMeter.visible=false; state.debugMeter=nil end
        if enabled then
            local b=model:closest(model.x,model.y)
            -- The meter used for captures is deliberately separate from the default game view.
            state.debugMeter=state.world.debugMeters[b.id]
            state.debugMeter.visible=true
        end
    end

    function state.setOcclusion(enabled)
        flag=enabled
        state.occlusion.enabled=enabled
    end

    function state.set(tier,hallTier,facing,ridge)
        if not model:set(tier,hallTier,facing,ridge) then return false end
        rebuild()
        sync()
        state.setDebug(state.debug)
        return true
    end

    function state.reset(x,y)
        model:reset(x,y)
        sync()
        state.update(0,true)
    end

    function state.step(dx,dy,dt)
        local x,y,z=model.x,model.y,model.z
        model:move(dx,dy,dt)
        if x~=model.x or y~=model.y or z~=model.z then sync() end
    end

    function state.input(dt)
        if options.automated then return end
        local k=Dora.Keyboard
        if k:isKeyDown("C") then state.set(model.tier%3+1,model.hallTier,model.facing,model.ridgeAxis) end
        if k:isKeyDown("H") then state.set(model.tier,model.hallTier%2+1,model.facing,model.ridgeAxis) end
        if k:isKeyDown("R") then
            local nextFacing=({east="south",south="west",west="north",north="east"})[model.facing]
            state.set(model.tier,model.hallTier,nextFacing,model.ridgeAxis)
        end
        if k:isKeyDown("B") then
            state.set(model.tier,model.hallTier,model.facing,model.ridgeAxis=="across" and "depth" or "across")
        end
        if k:isKeyDown("G") then state.setDebug(not state.debug) end
        if k:isKeyDown("V") then rig:setMode(rig.mode=="overview" and "follow" or "overview") end
        if k:isKeyDown("T") then
            if rig.mode=="detail" then rig:setMode("follow") else rig:enterDetail(actor.x,actor.y) end
        end
        local function axis(a,b) return (k:isKeyPressed(a) or k:isKeyPressed(b)) and 1 or 0 end
        state.step(axis("D","Right")-axis("A","Left"),axis("S","Down")-axis("W","Up"),dt)
    end
    rebuild()
    state.layout({logical=Dora.View.size})
    state.reset(table.unpack(data.spawn))
    director.entry:addChild(root,0,Scene.tag)
    director.ui:addChild(ui,0,Scene.uiTag)
    director:pushCamera(camera)
    local closed=false
    local function dispose()
        if closed then return end
        closed=true
        active=nil
        director:removeCamera(camera)
        ui:removeFromParent(true)
        if state.onDispose then state.onDispose() end
    end
    function state.destroy()
        dispose()
        if root.parent then root:removeFromParent(true) end
    end
    root:onExit(dispose)
    root:onCleanup(dispose)
    active=state
    return state
end

return Scene
