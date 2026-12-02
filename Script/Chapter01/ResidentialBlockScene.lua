local Dora=require("Dora")
local Block=require("Script.Chapter01.ResidentialBlockModel")
local View=require("Script.Chapter01.ResidentialBlockView")
local Projection=require("Script.Chapter01.Projection")
local Layers=require("Script.Chapter01.RenderLayers")
local Follow=require("Script.Chapter01.FollowCamera")
local Actor=require("Script.Chapter01.WhiteboxViewV02")

local Scene={tag="YC-005B-residential-block",uiTag="YC-005B-residential-ui"}
local Vec,Color,Rect=Dora.Vec2,Dora.Color,Dora.Rect
local director=Dora.Director
local active

local function label(board,value,x,y,size,right,tint)
    local node=assert(Dora.Label("sarasa-mono-sc-regular",size))
    node.anchor=Vec(right and 1 or 0,.5)
    node.text,node.position,node.color=value,Vec(x,y),Color(tint or 0xff403d31)
    board:addChild(node,2)
    return node
end

function Scene.mount(data,options)
    if active then active.destroy() end
    local axes={}
    for key,value in pairs(data.projection) do axes[key]=value*data.unitsPerHeight end
    local projection=Projection.new(axes)
    local model=Block.new(data)
    local root,ui,board=Dora.Node(),Dora.AlignNode(true),Dora.Node()
    ui:addChild(board)
    local layers=Layers.new(root)
    local items,rowRoof=View.build(projection,model,layers)
    local actor=Actor.player()
    local camera=Dora.Camera2D(Scene.tag)
    local x0,y0,x1,y1=table.unpack(data.bounds)
    local corners={{x0,y0},{x1,y0},{x1,y1},{x0,y1}}
    local rig=Follow.new({terrain=corners,zones={{polygon=corners}},roads={}},projection,
        {hud=48,edgeX=17,edgeY=43,detailSeconds=10})
    rig.overview.zoom=1.72
    local function site(id,x,y)
        local wx,wy=projection:gridToWorld(x,y)
        return {id=id,x=wx,y=wy}
    end
    rig.sites={site("shops",-3.75,-1.35),site("court",.25,3.23),
        site("house",4.10,-1.42),site("bank",1.05,-3.5)}

    local paper=Dora.DrawNode()
    paper:drawRect(Rect(0,672,1280,48),Color(0xffeee8d8),0)
    paper:drawSegment(Vec(24,672),Vec(1256,672),.54,Color(0xffb4a991))
    board:addChild(paper)
    label(board,"守望·永昌  /  下岸街巷",25,704,19,false)
    label(board,"独立扩展样板 · 尚未回填 MAP-003",25,684,12,false,0xff766855)
    label(board,"WASD / 方向键移动   V 总览   T 近景   G 标尺",1254,684,12,true,0xff6e6250)
    local status=label(board,"",1254,703,15,true)

    local function area()
        if model.y>=data.court.bounds[2] and model.x>data.court.bounds[1] and model.x<data.court.bounds[3]
            then return "小院" end
        if model.y< -3.38 then return "临水步道" end
        if model.y>1.32 and math.abs(model.x-data.court.gate[1])<.66 then return "院口支巷" end
        if model.y<-.16 and model.x<-.87 then return "联排铺面" end
        if model.y<-.16 and model.x>2.88 then return "独栋门前" end
        return "石板主街"
    end

    local state={root=root,ui=ui,actor=actor,camera=camera,rig=rig,model=model,projection=projection,
        items=items,layers=layers,rowRoof=rowRoof,debug=false}
    local function sync()
        local x,y=projection:gridToWorld(model.x,model.y,model.z)
        layers:place("block-player",actor,Vec(x,y),"actor")
        layers:sortDepth()
    end

    function state.layout(metrics)
        local size=metrics.logical
        if size.width<=0 or size.height<=0 then return end
        rig:resize(size.width,size.height)
        local fit=rig.scale
        board.scaleX,board.scaleY=fit,fit
        board.position=Vec((size.width-1280*fit)/2,(size.height-720*fit)/2)
    end

    function state.update(dt,snap)
        local x,y=projection:gridToWorld(model.x,model.y)
        rig:advance(dt,actor.position.x,actor.position.y,x,y,snap)
        camera.position,camera.zoom=Vec(rig.x,rig.y),rig.zoom*rig.scale
        local modes={follow="跟随",detail="近景",overview="总览"}
        local line=modes[rig.mode].."  ·  "..area()
        if state.debug then line=line..("  %.2f, %.2fH"):format(model.x,model.y) end
        if line~=status.text then status.text=line end

        local inRow=false
        for _,b in ipairs(model.buildings) do
            local u,v=model:localPoint(b,model.x,model.y)
            local inside=math.abs(u)<b.width/2 and math.abs(v)<b.depth/2
            if b.group=="row" then
                inRow=inRow or inside
            else
                local item=items[b.id]
                local entrance=item.faces[1]
                local backing=state.debug and not entrance.visibleFromCamera
                    and math.abs(u)<b.doorWidth/2+.16 and v>=b.depth/2 and v<b.depth/2+.82
                local target=inside and .29 or (backing and .19 or 1)
                item.roof.opacity=snap and target or target+(item.roof.opacity-target)*math.exp(-dt*12)
                entrance.node.visible=entrance.visibleFromCamera or backing
                for _,face in ipairs(item.faces) do
                    face.node.opacity=backing and not face.entrance and .22 or 1
                end
            end
        end
        local alpha=inRow and .30 or 1
        rowRoof.opacity=snap and alpha or alpha+(rowRoof.opacity-alpha)*math.exp(-dt*12)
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

    function state.setDebug(enabled)
        state.debug=enabled
        for _,item in pairs(items) do item.debug.visible=enabled end
    end

    function state.input(dt)
        if options.automated then return end
        local k=Dora.Keyboard
        if k:isKeyDown("G") then state.setDebug(not state.debug) end
        if k:isKeyDown("V") then rig:setMode(rig.mode=="overview" and "follow" or "overview") end
        if k:isKeyDown("T") then
            if rig.mode=="detail" then rig:setMode("follow")
            else rig:enterDetail(actor.position.x,actor.position.y) end
        end
        local function axis(a,b) return (k:isKeyPressed(a) or k:isKeyPressed(b)) and 1 or 0 end
        state.step(axis("D","Right")-axis("A","Left"),axis("S","Down")-axis("W","Up"),dt)
    end

    state.layout({logical=Dora.View.size})
    sync()
    state.update(0,true)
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

