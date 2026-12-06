local D = require("Dora")
local Startup = require("CampaignStartup")
local Doors = {}
Doors.__index = Doors

local assetRoot = "v6models/village-doors/"
local leafHalfDepth = .036
local hingeInset = .047
local duration = .52
local contactTimeout = .62 -- DoorTouch's contact is frame 17 at 30 fps.

local function angle(phase)
    return 90 * phase * phase * (3 - 2 * phase)
end

local function distanceSquared(door, u, v)
    local du = math.max(0, -u, u - door.width)
    local dv = math.max(0, math.abs(v) - door.halfDepth)
    return du * du + dv * dv
end

local function overlaps(door, x, z, radius, cosine, sine)
    local dx, dz = x - door.x, z - door.z
    local effHalf = (door.phase ~= nil and door.phase < .35) and math.max(door.halfDepth, .14) or door.halfDepth
    if dx * dx + dz * dz > (door.width + radius + effHalf)^2 then return false end
    local u, v = dx * cosine - dz * sine, dx * sine + dz * cosine
    local du = math.max(0, -u, u - door.width)
    local dv = math.max(0, math.abs(v) - effHalf)
    return du * du + dv * dv < radius * radius
end

local pi, tau = math.pi, 2 * math.pi
local function sweepOverlaps(door, x, z, radius, first, last)
    local dx, dz = x - door.x, z - door.z
    local reach = math.sqrt(dx * dx + dz * dz)
    if reach >= door.cornerRadius + radius then return false end

    -- In leaf-local space the actor follows a circular arc. Minima of its
    -- distance to the rectangle occur at endpoints, edge crossings or alignments
    -- with a face normal or corner. This also lets an opening leaf move away
    -- from a player standing against it without inflating the player's radius.
    local bearing = math.atan(dz, dx) + math.rad(door.yaw)
    local start = bearing + math.rad(angle(math.min(first, last)))
    local finish = bearing + math.rad(angle(math.max(first, last)))
    local radius2 = radius * radius
    local function overlapsAt(theta)
        return distanceSquared(door, reach * math.cos(theta), reach * math.sin(theta)) < radius2
    end
    if overlapsAt(start) or overlapsAt(finish) then return true end
    local function candidate(theta)
        return (theta - start) % tau < finish - start and overlapsAt(theta)
    end
    for _, theta in ipairs(door.sweepAngles) do
        if candidate(theta) then return true end
    end
    if reach >= door.width then
        local side = math.acos(door.width / reach)
        if candidate(side) or candidate(-side) then return true end
    end
    if reach >= door.halfDepth then
        local edge = math.asin(door.halfDepth / reach)
        if candidate(edge) or candidate(pi - edge) or candidate(-edge) or candidate(pi + edge) then
            return true
        end
    end
    return false
end

local function pose(door, phase)
    local turn = angle(phase)
    local yaw = door.yaw + turn
    door.phase = phase
    door.cosine, door.sine = math.cos(math.rad(yaw)), math.sin(math.rad(yaw))
    door.item.node.angleY = yaw + door.item.yaw
end

-- Closed-frame cross section from build_village_doors.frame.
local function frameColliders(x, y, z, yaw, c, s, width, height)
    local function collider(left, right, low, high, near, far)
        local v = (near + far) / 2
        return {
            x = x + left * c + v * s, z = z - left * s + v * c,
            y = y + (low + high) / 2, width = right - left, h = high - low,
            halfDepth = (far - near) / 2, cosine = c, sine = s, yaw = yaw,
        }
    end
    return {
        collider(-.005, .042, 0, height, .016, .064),
        collider(.041, .068, 0, height - .010, .039, .063),
        collider(width - .020, width + .011, 0, height - .010, .039, .080),
        collider(-.014, width + .014, height - .024, height + .016, .039, .079),
    }
end

function Doors.new(game)
    local self = setmetatable({game = game, byId = {}, frames = {}}, Doors)
    local registry = game.registry
    for _, building in ipairs(game.map.buildings) do
        local id = building.id
        local item = registry.items[id .. "_door"]
        local spec = registry.data.buildings[id]
        local framePath = assetRoot .. id .. "-frame.glb"
        if item or D.Content:exist(framePath) then
            local x, z = table.unpack(spec.hinge)
            local frame = assert(D.Model3D(framePath), framePath)
            frame.position = D.Vec3(x, spec.profile.plinth, z)
            frame.angleY = ({south = 0, east = 90, north = 180, west = -90})[spec.facing]
            game.root:addChild(frame)
            self.frames[id] = {node = frame, material = frame:getMaterial(0), alpha = 1}
            if item then
                local leafPath = assetRoot .. id .. "-leaf.glb"
                local leaf = assert(D.Model3D(leafPath), leafPath)
                local yaw = item.spec.yaw
                local cosine, sine = math.cos(math.rad(yaw)), math.sin(math.rad(yaw))
                local width, height = spec.opening[1] - hingeInset, spec.opening[2]
                local low, high = leaf:getLocalBoundsMin(), leaf:getLocalBoundsMax()
                assert(low.x >= -.001 and math.abs(high.x - width) < .012
                    and low.y >= -.001 and math.abs(high.y - height) < .012
                    and math.abs(low.z + leafHalfDepth) < .001 and math.abs(high.z - leafHalfDepth) < .001, leafPath)
                local hx, hz = x + hingeInset * cosine, z - hingeInset * sine
                leaf.position = D.Vec3(hx, spec.profile.plinth, hz)
                game.root:addChild(leaf)
                item.node:removeFromParent()
                item.node, item.path, item.lift, item.yaw = leaf, leafPath, 0, 0

                local corner = math.atan(leafHalfDepth, width)
                local door = {
                    id = id, item = item, x = hx, z = hz, base = spec.profile.plinth,
                    yaw = yaw, width = width, height = height, halfDepth = leafHalfDepth,
                    target = 0, lockedCue = false, blocked = false,
                    cornerRadius = math.sqrt(width * width + leafHalfDepth * leafHalfDepth),
                    sweepAngles = {0, pi / 2, pi, 3 * pi / 2, corner, -corner, pi + corner, pi - corner},
                    frame = frameColliders(x, spec.profile.plinth, z, yaw, cosine, sine, spec.opening[1], height),
                }
                self.byId[id] = door
                pose(door, 0)
            end
        end
        Startup.checkpoint()
    end
    return self
end

function Doors:installJambs(native)
    for _, door in pairs(self.byId) do
        local parts = {}
        for _, piece in ipairs(door.frame) do
            parts[#parts + 1] = {
                x = piece.x + piece.width / 2 * piece.cosine, y = piece.y,
                z = piece.z - piece.width / 2 * piece.sine,
                w = piece.width, h = piece.h, d = 2 * piece.halfDepth, yaw = piece.yaw,
            }
        end
        native:compound(door.x, door.base, door.z, door.yaw, parts)
    end
end

function Doors:reset(state)
    for id, door in pairs(self.byId) do
        door.target, door.wait, door.lockedCue, door.blocked = state[id] and 1 or 0, nil, false, false
        pose(door, door.target)
    end
end

function Doors:request(id, waitForHand)
    local door = assert(self.byId[id])
    local resting = door.phase == door.target
    door.target = 1 - door.target
    door.wait = resting and waitForHand and contactTimeout or nil
    door.lockedCue, door.blocked = false, false
    return door.target == 1, door.wait ~= nil
end

function Doors:actionLabel(id)
    local door = assert(self.byId[id])
    if door.phase == door.target then
        return door.phase == 1 and "关门" or "开门"
    end
    if door.target == 1 then
        return door.blocked and "开门受阻 · 关门" or "开门中 · 关门"
    end
    return door.blocked and "关门受阻 · 开门" or "关门中 · 开门"
end

function Doors:contact(id)
    local door = self.byId[id]
    if door then door.wait = nil end
end

function Doors:update(dt)
    if dt <= 0 then return end
    local game = self.game
    local x, z, radius = game.map.x, game.map.y, game.map.data.actor.radius
    for _, door in pairs(self.byId) do
        if door.wait then
            door.wait = door.wait - dt
            if door.wait <= 0 then door.wait = nil end
        end
        if door.phase ~= door.target and not door.wait then
            local first = door.phase
            local difference = door.target - first
            local change = math.min(math.abs(difference), dt / duration)
            if difference < 0 then change = -change end
            local steps = math.max(1, math.ceil(135 * math.abs(change) / 2))
            door.blocked = false
            for index = 1, steps do
                local nextPhase = first + change * index / steps
                if sweepOverlaps(door, x, z, radius, door.phase, nextPhase) then
                    door.blocked = true
                    break
                end
                pose(door, nextPhase)
            end
            if not door.blocked and math.abs(door.phase - door.target) < 1e-8 then
                pose(door, door.target)
            end
            if self.onCue and not door.lockedCue and door.phase ~= first
                and (door.target == 1 or door.phase == 0) then
                door.lockedCue = true
                self.onCue(door.target == 1, door.x, door.z)
            end
        end
    end
end

function Doors:blocks(x, z, radius)
    for _, door in pairs(self.byId) do
        if overlaps(door, x, z, radius, door.cosine, door.sine) then return true end
        for index = 1, 3 do
            local jamb = door.frame[index]
            if overlaps(jamb, x, z, radius, jamb.cosine, jamb.sine) then return true end
        end
    end
    return false
end

local function clip(begin, delta, lo, hi, near, far)
    if math.abs(delta) < 1e-8 then
        if begin >= lo and begin <= hi then return near, far end
        return
    end
    local a, b = (lo - begin) / delta, (hi - begin) / delta
    near, far = math.max(near, math.min(a, b)), math.min(far, math.max(a, b))
    if near <= far then return near, far end
end

function Doors:trace(ax, ay, az, bx, by, bz, onlyId)
    local left, right = math.min(ax,bx), math.max(ax,bx)
    local rear, front = math.min(az,bz), math.max(az,bz)
    local closest
    local function traceDoor(door)
        local radius=door.width+leafHalfDepth
        if left<=door.x+radius and right>=door.x-radius and rear<=door.z+radius and front>=door.z-radius then
            local near, far = clip(ay, by - ay, door.base, door.base + door.height, 0, 1)
            if near then
                local c, s = door.cosine, door.sine
                local x, z = ax - door.x, az - door.z
                local dx, dz = bx - ax, bz - az
                near, far = clip(x*c-z*s, dx*c-dz*s, 0, door.width, near, far)
                if near then
                    local hit = clip(x*s+z*c, dx*s+dz*c, -leafHalfDepth, leafHalfDepth, near, far)
                    if hit and (not closest or hit<closest) then closest=hit end
                end
            end
        end
    end
    if onlyId then
        local door=self.byId[onlyId]
        if door then traceDoor(door) end
    else
        for _,door in pairs(self.byId) do traceDoor(door) end
    end
    return closest
end

function Doors:hit(...)
    return self:trace(...)~=nil
end

function Doors:checkpoint(x, z)
    local state, radius = {}, self.game.map.data.actor.radius
    for id, door in pairs(self.byId) do
        local target = door.target
        local yaw = math.rad(door.yaw + target * 90)
        -- Store an endpoint the player can load into, even if the leaf is halfway there.
        if overlaps(door, x, z, radius, math.cos(yaw), math.sin(yaw)) then
            target = 1 - target
            yaw = math.rad(door.yaw + target * 90)
            if overlaps(door, x, z, radius, math.cos(yaw), math.sin(yaw)) then return end
        end
        if target == 1 then state[id] = true end
    end
    return state
end

function Doors:fadeFrame(id, alpha, visible)
    local frame = self.frames[id]
    if not frame then return end
    frame.node.visible = visible
    if frame.alpha ~= alpha then
        frame.material.alphaMode = alpha < .999 and 2 or 0
        frame.material.baseColor = D.Color((math.floor(alpha * 255) << 24) | 0xffffff)
        frame.alpha = alpha
    end
end

return Doors
