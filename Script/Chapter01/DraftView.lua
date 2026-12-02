-- Technical drawing sourced from Draft coordinates. No authored scene assets.
local Dora = require("Dora")
local Layers = require("Script.Chapter01.RenderLayers")
local Vec2, Color, Rect = Dora.Vec2, Dora.Color, Dora.Rect
local DraftView = {}

local colors = {
    background=0xff101c20, field=0xff203437, outline=0xff548079,
    grid=0xff2b4748, gridMajor=0xff385958, text=0xffe0e9da,
    muted=0xffa4bab2, gold=0xfff2c785, npc=0xffc1ddd2,
}
local accents = {0xff82c8b3,0xffa0bc95,0xff87b5d1,0xffcfaa84,0xffb5c881,0xffa4d4c7,0xffc6abb9}

local function label(parent, text, size, x, y, tint, align)
    local node = assert(Dora.Label("sarasa-mono-sc-regular",size))
    node.text, node.color = text, Color(tint)
    node.anchor, node.position = Vec2(align or 0,.5),Vec2(x,y)
    parent:addChild(node,5)
    return node
end

local function withDraw(parent, order)
    local node = Dora.DrawNode()
    parent:addChild(node,order or 0)
    return node
end

local function marker(draw, x, y, radius, tint)
    draw:drawPolygon({Vec2(x,y+radius),Vec2(x+radius,y),Vec2(x,y-radius),Vec2(x-radius,y)},
        Color(tint),.7,Color(0xff132321))
end

function DraftView.map(layers, map, projection, showRegions)
    local function project(x,y,height)
        local u,v = projection:gridToWorld(x,y,height)
        return Vec2(u,v)
    end
    local data = map.data
    local function corners(left,top,right,bottom)
        return {project(left,top),project(right,top),project(right,bottom),project(left,bottom)}
    end

    local background = withDraw(layers.ground,-1)
    background:drawRect(Rect(-5000,-5000,10000,10000),Color(colors.background))
    local grid = withDraw(layers.ground)
    grid:drawPolygon(corners(0,0,data.width,data.height),Color(colors.field),1.1,Color(colors.outline))
    for x=4,data.width-1,4 do
        grid:drawSegment(project(x,0),project(x,data.height),.45,Color(x%8 == 0 and colors.gridMajor or colors.grid))
    end
    for y=4,data.height-1,4 do
        grid:drawSegment(project(0,y),project(data.width,y),.45,Color(y%8 == 0 and colors.gridMajor or colors.grid))
    end

    for x=0,data.width,8 do
        local point = project(x,0)
        label(layers.debug,("%d"):format(x),12,point.x,point.y+14,colors.muted,.5)
    end
    for y=8,data.height,8 do
        local point = project(0,y)
        label(layers.debug,("%d"):format(y),12,point.x-13,point.y,colors.muted,1)
    end
    local frames = Dora.Node()
    layers.debug:addChild(frames,0,"regions")
    frames.visible = showRegions
    for index, region in ipairs(data.regions) do
        local accent = accents[(index-1)%#accents+1]
        local frame = Dora.Node()
        frames:addChild(frame,0,region.id)
        local mesh = withDraw(frame)
        mesh:drawPolygon(corners(region.left,region.top,region.right,region.bottom),
            Color(0x26000000 | (accent & 0x00ffffff)),1.1,Color(accent))

        local caption = project((region.left+region.right)/2,region.top+1.3)
        label(frame,region.name,16,caption.x,caption.y,accent,.5)
    end

    local annotations = Dora.Node()
    layers.debug:addChild(annotations,1,"actor-labels")
    for _, actor in ipairs(data.actors) do
        local spawn = actor == map.spawn
        local foot = project(actor.x,actor.y)
        local tint = spawn and colors.gold or colors.npc
        local symbol = Dora.DrawNode()
        marker(symbol,0,0,spawn and 6 or 3.5,tint)
        if spawn then symbol:drawRing(Vec2(0,0),7,9,Color(tint)) end
        layers:place(actor.id,symbol,foot,"actor")
        if spawn then
            label(annotations,("出生点 (%d,%d)"):format(actor.x,actor.y),16,
                foot.x-13,foot.y-5,tint,1)
        else
            label(annotations,actor.name,14,foot.x+8,foot.y+1,tint)
        end
    end
    layers:sortDepth()
    return frames
end

local function occlusionDemo(parent)
    local demo = Dora.Node()
    demo.position = Vec2(916,32)
    parent:addChild(demo,0,"occlusion-demo")
    local layers = Layers.new(demo)
    local panel = withDraw(layers.ground)
    panel:drawRect(Rect(0,0,318,102),Color(0xff18292c),.7,Color(0xff345452))
    label(layers.debug,"脚底排序示意",17,16,74,colors.text)
    label(layers.debug,"后方占位 → 前景 → 前方占位",13,16,49,colors.muted)
    label(layers.debug,"独立示意 · 无地图坐标",12,16,24,colors.muted)

    local rear, canopy, front = Dora.DrawNode(),Dora.DrawNode(),Dora.DrawNode()
    marker(rear,0,8,9,0xffa2bdbf)
    canopy:drawRect(Rect(-4,0,8,34),Color(0xffa69571))
    canopy:drawPolygon({Vec2(-26,29),Vec2(-25,50),Vec2(-14,68),Vec2(12,68),
        Vec2(23,53),Vec2(22,30)},Color(0xff6c9f83),1.1,Color(0xff93bda0))
    marker(front,0,11,7,colors.gold)
    layers:place("rear-sample",rear,Vec2(254,46),"actor")
    layers:place("canopy-sample",canopy,Vec2(265,19),"foreground")
    layers:place("front-sample",front,Vec2(276,12),"actor")
    layers:sortDepth()
    return {rear=rear,canopy=canopy,front=front}
end

function DraftView.hud(root, data)
    local header = withDraw(root)
    header:drawRect(Rect(46,617,1188,1),Color(0xff345452))
    label(root,"第一章 · 水乡场景骨架",31,46,677,colors.text)
    label(root,"逻辑网格 · 区域与角色占位",15,48,643,colors.muted)
    label(root,"DRAFT / 1556 · 未冻结",21,1234,676,colors.gold,1)
    label(root,("%d × %d 格"):format(data.width,data.height),15,1234,642,colors.muted,1)

    local guide = withDraw(root)
    guide:drawRect(Rect(46,80,790,1),Color(0xff345452))
    marker(guide,53,58,5,colors.gold)
    marker(guide,161,58,4,colors.npc)
    label(root,"主角出生点",14,65,58,colors.text)
    label(root,"NPC 占位",14,173,58,colors.text)
    local toggle = label(root,"",14,46,34,colors.muted)
    local function setDebug(visible)
        toggle.text = visible and "[G] 隐藏区域调试框" or "[G] 显示区域调试框"
    end
    return setDebug,occlusionDemo(root)
end

return DraftView
