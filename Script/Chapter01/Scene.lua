local Dora = require("Dora")
local MapModel = require("Script.Chapter01.MapModel")
local MapState = require("Script.Chapter01.MapState")
local Projection = require("Script.Chapter01.Projection")
local Layers = require("Script.Chapter01.RenderLayers")
local DraftView = require("Script.Chapter01.DraftView")

local Scene = {tag="YC-003A-chapter01", uiTag="YC-003A-chapter01-ui"}
local director, Vec2 = Dora.Director, Dora.Vec2
local designWidth, designHeight = 1280, 720
local active

function Scene.mount(data, config)
    local map = MapModel.new(data)
    local state = MapState.initial(data)
    assert(MapState.validate(data,state))
    local projection = Projection.new(config.projection)

    local world = Dora.Node()
    local ui = Dora.AlignNode(true)
    local board = Dora.Node()
    ui:addChild(board)
    local layers = Layers.new(world)
    local frames = DraftView.map(layers,map,projection,config.debug ~= false)
    local setHint, demo = DraftView.hud(board,data)
    setHint(frames.visible)

    local camera = Dora.Camera2D(Scene.tag)
    local centerX, centerY = projection:gridToWorld(data.width/2,data.height/2)
    camera.position = Vec2(centerX,centerY)
    local function layout(metrics)
        local size = metrics.logical
        if size.width <= 0 or size.height <= 0 then return end
        local zoom = math.min(size.width/designWidth,size.height/designHeight)
        camera.zoom = zoom
        board.scaleX, board.scaleY = zoom, zoom
        board.position = Vec2((size.width-designWidth*zoom)/2,(size.height-designHeight*zoom)/2)
    end
    layout({logical=Dora.View.size})

    if active then active.destroy() end
    director.entry:addChild(world,0,Scene.tag)
    director.ui:addChild(ui,0,Scene.uiTag)
    director:pushCamera(camera)

    local closed = false
    local function dispose()
        if closed then return end
        closed = true
        active = nil
        director:removeCamera(camera)
        if ui.parent then ui:removeFromParent(true) end
        if config.onDispose then config.onDispose() end
        print("[YC-003A] scene, camera and overlay cleaned")
    end
    local function destroy()
        -- Detach companion resources immediately, even if Dora defers the node Cleanup event.
        dispose()
        if world.parent then world:removeFromParent(true) end
    end
    world:onExit(dispose)
    world:onCleanup(dispose)

    local function setDebug(visible)
        frames.visible = visible
        setHint(visible)
    end
    print(("[YC-003A] %d %s %dx%d spawn=(%d,%d)"):format(
        data.year,data.status,data.width,data.height,map.spawn.x,map.spawn.y))
    active = {
        root=world,ui=ui,camera=camera,board=board,map=map,mapState=state,projection=projection,
        layers=layers,frames=frames,demo=demo,layout=layout,setDebug=setDebug,
        destroy=destroy,
    }
    return active
end

return Scene
