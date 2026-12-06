local D = require("Dora")
local V = D.Vec3
local RoofSmoke = {}

local LIFETIME, COUNT = 3.2, 8
local FULL_DETAIL_DISTANCE, FAR_DETAIL_DISTANCE = 28, 48
local PLUME_FADE_DISTANCE, PLUME_CUTOFF_DISTANCE = 65, 84
local chimneys = {
    -- Keep the measured centers used to cut the tiled roof openings.
    {roof="market-row-01_roof", model="market", base=V(-.95, 2.39, 2.45)},
    {roof="smith-main_roof", model="smith", fixture="smith-main-forge", outlet=V(-.188,1.92,-.504)},
}

local function model(path, parent)
    local node = assert(D.Model3D(path), path)
    node.visible = false
    parent:addChild(node)
    return node
end

function RoofSmoke.install(c, root)
    local sources = {distant=c.dressing.distant}
    for i, spec in ipairs(chimneys) do
        local roof = assert(c.g.registry.items[spec.roof], spec.roof)
        local base=spec.base
        if spec.fixture then
            local fixture=assert(c.g.registry.items[spec.fixture],spec.fixture)
            base=roof.node:convertToNodeSpace(fixture.node:convertToWorldSpace(spec.outlet))
        end
        -- The stack is also visible over the distant roof batch. Attach it to
        -- the weather root so swapping the roof layer cannot hide the stack.
        local stack = model("scene_new/props_r04/" .. spec.model .. "-roof-flue.glb", root)
        stack.position = root:convertToNodeSpace(roof.node:convertToWorldSpace(base))
        stack.angleY = roof.node.angleY
        local source = {
            roof=roof, roofId=spec.roof, stack=stack, stackMaterial=stack:getMaterial(0), puffs={},
            mouth=stack:convertToWorldSpace(V(0,stack:getLocalBoundsMax().y,0)),
        }
        for j = 1, COUNT do
            local node = model("v6models/roof-smoke-puff.glb", root)
            source.puffs[j] = {node=node, material=node:getMaterial(0)}
        end
        sources[i] = source
    end
    return setmetatable(sources, {__index=RoofSmoke})
end

function RoofSmoke:frame(elapsed, visible, eye)
    for i, source in ipairs(self) do
        local roof = source.roof
        local proxy = visible and not roof.node.visible and self.distant:shows(source.roofId)
        local roofAlpha = proxy and 1 or roof.alpha or 1
        local active = visible and (roof.node.visible or proxy) and roofAlpha > .10
        local stack = source.stack
        stack.visible = active
        if active and source.lastRoofAlpha ~= roofAlpha then
            source.lastRoofAlpha = roofAlpha
            source.stackMaterial.alphaMode = roofAlpha < .999 and 2 or 0
            source.stackMaterial.baseColor = D.Color((math.floor(roofAlpha * 255) << 24) | 0xffffff)
        end
        local mouth = active and eye and source.mouth
        local distant = 0
        local farFade = 1
        if mouth then
            local dx, dy, dz = eye[1] - mouth.x, eye[2] - mouth.y, eye[3] - mouth.z
            local distance2 = dx*dx + dy*dy + dz*dz
            if distance2 >= FAR_DETAIL_DISTANCE^2 then
                distant = 1
            elseif distance2 > FULL_DETAIL_DISTANCE^2 then
                local t = (math.sqrt(distance2) - FULL_DETAIL_DISTANCE) / (FAR_DETAIL_DISTANCE - FULL_DETAIL_DISTANCE)
                distant = t*t*(3 - 2*t)
            end
            if distance2 >= PLUME_CUTOFF_DISTANCE^2 then
                farFade = 0
            elseif distance2 > PLUME_FADE_DISTANCE^2 then
                local t = (math.sqrt(distance2) - PLUME_FADE_DISTANCE) / (PLUME_CUTOFF_DISTANCE - PLUME_FADE_DISTANCE)
                farFade = 1-t*t*(3-2*t)
            end
        end
        for j, puff in ipairs(source.puffs) do
            local node = puff.node
            local extra = j % 2 == 0
            local draw = mouth and farFade > 0 and (not extra or distant < 1)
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
                local alpha = math.floor(153 * fadeIn * (1 - age)^1.5 * roofAlpha^2 * density * farFade)
                puff.material.baseColor = D.Color((alpha << 24) | 0xdcd8cf)
            end
        end
    end
end

return RoofSmoke
