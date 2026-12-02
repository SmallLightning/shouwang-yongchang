-- Pure Lua 5.3+ geometry. The drawing helpers load Dora SSR on demand.
local ui = {}
local colors = {
    ink = 0xFF352D28, wood = 0xFFB78958,
    stone = 0xFF75776C, water = 0xFF517F80,
}

local function nameLength(name)
    assert(type(name) == "string", "name must be a UTF-8 string")
    local count = assert(utf8.len(name), "invalid UTF-8 name")
    assert(count <= 12, "name exceeds 12 characters")
    return math.max(1, count)
end

function ui.nameplateWidth(name)
    local count = nameLength(name)
    return count * 44 + (count - 1) * 3
end

function ui.verticalNameplateHeight(name, isHero)
    assert(isHero == nil or type(isHero) == "boolean", "isHero must be boolean")
    local count = nameLength(name)
    return count * 54 + (count - 1) * 6 + (isHero ~= false and 32 or 0)
end

local function gridDimensions(cols, rows, u)
    u = math.tointeger(u or 8)
    cols, rows = math.tointeger(cols), math.tointeger(rows)
    assert(u and u > 0 and cols and cols > 0 and rows and rows > 0, "invalid grid")
    assert(math.max(cols, rows) <= math.maxinteger // u, "panel exceeds integer coordinates")
    return cols, rows, u
end

-- Emit occupied rectangles as (x, y, width, height) in local pixels.
-- The origin is the bottom-left corner. No allocation per grid cell.
function ui.forEachBand(cols, rows, u, emit)
    cols, rows, u = gridDimensions(cols, rows, u)
    local y = 0
    while y < rows do
        local trim = math.max(0, 2 - math.min(y, rows - 1 - y))
        local height = trim == 0 and rows - 2 - y or 1
        local width = cols - 2 * trim
        if width > 0 then
            emit(trim * u, y * u, width * u, height * u)
        end
        y = y + height
    end
end

-- Dora integration: DrawNode:drawPolygon takes a boundary-ordered Vec2 list
-- and a fill Color. The caller positions and attaches the returned node.
local function newPanel(mat)
    local Dora = require("Dora")
    local rgba = assert(colors[mat], "unknown panel material")
    local node = Dora.DrawNode()
    local fill = Dora.Color(rgba)
    local vec = Dora.Vec2
    local function rect(x, y, w, h, color)
        node:drawPolygon({vec(x, y), vec(x + w, y), vec(x + w, y + h), vec(x, y + h)},
            color and Dora.Color(color) or fill)
    end
    return node, rect
end

function ui.drawPanel(cols, rows, u, mat)
    local node, rect = newPanel(mat)
    ui.forEachBand(cols, rows, u, rect)
    return node
end

-- An open lower rail with a detached end tile leaves the text area clear.
function ui.drawRail(cols, rows, u, mat)
    cols, rows, u = gridDimensions(cols, rows, u)
    assert(cols >= 4 and rows >= 3, "rail needs at least a 4 x 3 grid")
    local node, rect = newPanel(mat)
    local width = cols * u
    local face = math.max(1, u // 2)
    rect(0, 0, width - 2 * u, face, 0xFF513D30)
    rect(0, face, width - 2 * u, u)
    rect(width - u, face, u, face)
    return node
end

-- (0, 0) is the lower left of the top surface. Its front wall extends down.
function ui.drawPlatform25d(cols, rows, u, mat)
    cols, rows, u = gridDimensions(cols, rows, u)
    assert(cols >= 4 and rows >= 3, "platform needs at least a 4 x 3 grid")
    local node, rect = newPanel(mat)
    local width, height = cols * u, rows * u
    local padX, padY = 2 * u, u
    rect(0, -16, width, 16, 0xFF49392F)
    rect(0, 0, width, height)
    if width > 2 * padX then
        rect(padX, padY, width - 2 * padX, height - 2 * padY, 0xFF26211C)
    end
    return node
end

return ui
