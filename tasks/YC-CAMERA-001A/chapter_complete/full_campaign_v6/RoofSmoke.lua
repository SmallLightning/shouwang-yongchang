local D = require("Dora")
local V = D.Vec3
local RoofSmoke = {}

local LIFETIME, COUNT = 3.2, 8
local FULL_DETAIL_DISTANCE, FAR_DETAIL_DISTANCE = 28, 48
local chimneys = {
    -- Offsets in the roof models' local axes. Bases overlap the sampled tile slopes.
    {roof="market-row-01_roof", base=V(-.95, 2.39, 2.45), height=1.05},
    {roof="smith-main_roof", base=V(1.59596, 2.04, -1.30167), height=1.25},
}

local function model(name, parent)
    local node = assert(D.Model3D("v6models/" .. name .. ".glb"), name)
    node.visible = false
    parent:addChild(node)
    return node
end

function RoofSmoke.install(c, root)
    local sources = {}
    for i, spec in ipairs(chimneys) do
        local roof = assert(c.g.registry.items[spec.roof], spec.roof)
        local stack = model("roof-chimney", roof.node)
        stack.position = spec.base
        stack.scaleY = spec.height
        local source = {
            roof=roof, stack=stack, stackMaterial=stack:getMaterial(0), puffs={},
            mouth=V(spec.base.x, spec.base.y + spec.height, spec.base.z),
        }
        for j = 1, COUNT do
            local node = model("roof-smoke-puff", root)
            source.puffs[j] = {node=node, material=node:getMaterial(0)}
        end
        sources[i] = source
    end
    return setmetatable(sources, {__index=RoofSmoke})
end

function RoofSmoke:frame(elapsed, visible, eye)
    for i, source in ipairs(self) do
        local roof = source.roof
        local roofAlpha = roof.alpha or 1
        local active = visible and roof.node.visible and roofAlpha > .10
        local stack = source.stack
        stack.visible = active
        if active and source.lastRoofAlpha ~= roofAlpha then
            source.lastRoofAlpha = roofAlpha
            source.stackMaterial.alphaMode = roofAlpha < .999 and 2 or 0
            source.stackMaterial.baseColor = D.Color((math.floor(roofAlpha * 255) << 24) | 0xffffff)
        end
        local mouth = active and eye and roof.node:convertToWorldSpace(source.mouth)
        local distant = 0
        if mouth then
            local dx, dy, dz = eye[1] - mouth.x, eye[2] - mouth.y, eye[3] - mouth.z
            local distance2 = dx*dx + dy*dy + dz*dz
            if distance2 >= FAR_DETAIL_DISTANCE^2 then
                distant = 1
            elseif distance2 > FULL_DETAIL_DISTANCE^2 then
                local t = (math.sqrt(distance2) - FULL_DETAIL_DISTANCE) / (FAR_DETAIL_DISTANCE - FULL_DETAIL_DISTANCE)
                distant = t*t*(3 - 2*t)
            end
        end
        for j, puff in ipairs(source.puffs) do
            local node = puff.node
            local extra = j % 2 == 0
            local draw = mouth and (not extra or distant < 1)
            node.visible = not not draw
            if draw then
                local age = (elapsed / LIFETIME + (j - 1) / COUNT + (i - 1) * .17) % 1
                local drift = age * age
                local sway = drift * .15 * math.sin(j * 2.4 + age * 3)
                local x = mouth.x + .43 * drift + sway
                local y = mouth.y + .035 + 1.45 * age
                local z = mouth.z - .62 * drift + sway * .35
                node.position = V(x, y, z)
                node.angleY = math.deg(math.atan(eye[1] - x, eye[3] - z))
                node.angleZ = 12 * age * math.sin(j * 2.4)
                -- Crossfade alternate phases while keeping the distant plume filled out.
                local size = extra and 1 or 1 + .15 * distant
                node.scale = V((.16 + .91 * age^.82) * size, (.21 + .77 * age) * size, 1)
                local fadeIn = math.min(1, .38 + age * 14)
                local density = extra and (1 - distant) or (1 + .48 * distant)
                local alpha = math.floor(153 * fadeIn * (1 - age)^1.5 * roofAlpha^2 * density)
                puff.material.baseColor = D.Color((alpha << 24) | 0xdcd8cf)
            end
        end
    end
end

return RoofSmoke
