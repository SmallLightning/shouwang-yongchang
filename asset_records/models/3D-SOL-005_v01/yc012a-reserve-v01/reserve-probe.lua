local D = require("Dora")
local V, director = D.Vec3, D.Director
local folder = assert(RESERVE_STAGE)
local root = D.Path(folder, "tasks", "YC-012A")
local capture = D.Path(folder, "capture")
local search = D.Content.searchPaths
table.insert(search, 1, root)
D.Content.searchPaths = search

local actors = {}
local environment = setmetatable({ PROBE_MODEL = function(node, team, slot)
    actors[team] = actors[team] or {}
    actors[team][slot] = node
end }, { __index = _G })
package.loaded.encounter_view = assert(load(assert(D.Content:load("matched_view.lua")), "@matched_view.lua", "t", environment))()

D.thread(function()
    local game = require("game").new(function(line) print("[RESERVE] GAME " .. line) end,
        D.Path(folder, "probe-save.txt"))
    local story = require("story")
    local march = require("march")
    local s = game.story
    s:advanceIntro()
    s:advanceIntro()
    s:advanceIntro("")
    for i = 1, 6 do
        assert(s:act(story.nodes[s.step][2]))
        assert(s:finishTalk())
    end
    for _, chapter in ipairs({{6, 12}, {12, 13}}) do
        assert(s.step == chapter[1] and s.page == "演练" and s.battle.waves == 1)
        local previous = s.battle
        if chapter[1] == 6 then assert(previous:order(4, 1)) end
        assert(previous:start())
        for count = 1, 181 do
            if s.battle ~= previous then break end
            game:tick(.1, 0, 0)
        end
        assert(not s.battle and s.step == chapter[1] + 1)
        local trialReserve = previous.units[4]
        if chapter[1] == 6 then assert(trialReserve.eta > 0 and trialReserve.zone == 4) end
        print(string.format("[RESERVE] PRIOR %d %.9f %.9f %d", chapter[1], previous.clock, trialReserve.eta, trialReserve.zone))
        for nextStep = chapter[1] + 1, chapter[2] do
            assert(s.step == nextStep and s:act(story.nodes[nextStep][2]) and s:finishTalk())
        end
    end
    local b = s.battle
    assert(s.page == "演练" and s.step == 13 and b.phase == "部署" and b.waves == 3 and game.cam.commandZoom == 55)
    local unit = b.units[4]
    assert(unit.kind == b.units[1].kind and b.types[unit.kind] == "弓队" and unit.zone == 4 and unit.count == 6)
    local targetData = require("registry_data")
    local px, pz = table.unpack(targetData.targets.de.point)
    local map = game.map
    map.x, map.y, map.z = px, pz, map:elevation(px, pz)
    game.cam:switch("Command", game:foot())
    game.cam.cx, game.cam.cz = 93, 64
    game.cam:update(.7, game:foot())
    game:tick(0, 0, 0)

    local squad = game.encounterView.squads[4]
    local candidates = {}
    for slot, control in ipairs(actors[4]) do
        local candidate = assert(D.Model3D("models/3D-SOL-001.glb"))
        local ordinary = actors[1][slot]
        local low, high = candidate:getLocalBoundsMin(), candidate:getLocalBoundsMax()
        assert(candidate.materialCount == ordinary.materialCount and candidate.animationCount == ordinary.animationCount)
        candidate.position, candidate.scale, candidate.angleY = ordinary.position, ordinary.scale, ordinary.angleY
        assert(candidate.position.x == control.position.x and candidate.position.z == control.position.z)
        assert(math.abs((high.y - low.y) * candidate.scale.y - .7) < .00001)
        assert(math.abs(low.y * candidate.scale.y + candidate.position.y) < .00001)
        candidate.visible = false
        squad:addChild(candidate)
        local candidateWorldLow, candidateWorldHigh = candidate:getWorldBoundsMin(), candidate:getWorldBoundsMax()
        local regularWorldLow, regularWorldHigh = ordinary:getWorldBoundsMin(), ordinary:getWorldBoundsMax()
        assert(math.abs(candidateWorldHigh.y - candidateWorldLow.y - .7) < .00001)
        assert(math.abs(regularWorldHigh.y - regularWorldLow.y - .7) < .00001)
        assert(math.abs(candidateWorldLow.y - squad.position.y) < .00001)
        candidates[slot] = candidate
        print(string.format("[RESERVE] SLOT %d %.6f %.6f %.6f %.9f %.6f %d", slot,
            candidate.position.x, candidate.position.y, candidate.position.z, candidate.scale.y, candidate.angleY, candidate.animationCount))
    end
    assert(#candidates == 3)

    local active, pressed, panelText = nil, nil, nil
    local native = require("ImGui")
    local wrapped = setmetatable({Button = function(text, ...)
        local clicked = native.Button(text, ...)
        if string.find(text, "弓队4", 1, true) == 1 then panelText = text end
        if active and string.find(text, active, 1, true) == 1 then
            pressed, active = text, nil
            print("[RESERVE] BUTTON " .. text)
            return true
        end
        return clicked
    end}, {__index = native})
    local panelEnv = setmetatable({require = function(name)
        if name == "ImGui" then return wrapped end
        return require(name)
    end}, {__index = _G})
    local draw = assert(load(assert(D.Content:load("panel.lua")), "@panel.lua", "t", panelEnv))()(game)
    local ui = D.Node()
    director.entry:addChild(ui)
    ui:schedule(function() panelText = nil; draw(); return false end)
    local function activate(prefix)
        active, pressed = prefix, nil
        local limit = D.App.runningTime + 5
        repeat D.sleep() until pressed or D.App.runningTime > limit
        assert(pressed, prefix)
        return pressed
    end
    local function center(x, z)
        game.cam.cx, game.cam.cz = x, z
        for i = 1, 30 do game.cam:update(.1, game:foot()) end
        assert(math.abs(game.cam.cx - x) < .001 and math.abs(game.cam.cz - z) < .001)
    end

    local function pose(clip)
        for _, model in ipairs(candidates) do assert(model:play(clip, true) > .26) end
        repeat D.sleep() until candidates[1].elapsed >= .25
        local phase = candidates[1].elapsed
        for _, model in ipairs(candidates) do
            assert(math.abs(model.elapsed - phase) < .0001)
            model:pause()
        end
        return phase
    end

    local shots = 0
    local function png(tag)
        local done = false
        assert(director:captureGameAsync(D.Path(capture, tag .. ".png"), function(ok, clock, size)
            assert(ok, tag)
            shots = shots + 1
            print(string.format("[RESERVE] FRAME %s %dx%d", tag, size.width, size.height))
            done = true
        end))
        repeat D.sleep() until done
    end

    local function state(tag, clip, sample, expectPanel)
        local initialX, initialZ = squad.position.x, squad.position.z
        for _, mode in ipairs({"BASE", "REUSE", "EMPTY", "AGAIN"}) do
            for i, model in ipairs(candidates) do
                model.visible = mode == "REUSE"
                actors[4][i].visible = mode == "BASE" or mode == "AGAIN"
            end
            assert(b.units[4] == unit and squad.position.x == initialX and squad.position.z == initialZ)
            print(string.format("[RESERVE] STATE %s_%s %s %d %d %d %d %d %.9f %.9f %.7f %.7f %.7f %s %.9f",
                tag, mode, b.phase, b.wave, b.selected, b.orders, unit.zone, unit.count, b.clock, unit.eta,
                squad.position.x, squad.position.y, squad.position.z, clip, sample))
            D.sleep(.12)
            png(tag .. "_" .. mode)
        end
        if expectPanel then
            assert(panelText and string.find(panelText, expectPanel, 1, true), tag)
            for i, model in ipairs(candidates) do
                model.visible = true
                actors[4][i].visible = false
            end
            D.sleep(.12)
            local filename = D.Path(capture, tag .. "_FULL.tga")
            D.App:saveScreenshot(filename)
            local timeout = D.App.runningTime + 5
            repeat D.sleep() until D.Content:exist(filename) or D.App.runningTime > timeout
            assert(D.Content:exist(filename), tag)
            print("[RESERVE] PANEL " .. tag .. " " .. panelText)
        end
    end

    local function step(seconds)
        local elapsed = 0
        while elapsed < seconds - .000001 do
            local dt = math.min(.1, seconds - elapsed)
            game:tick(dt, 0, 0)
            elapsed = elapsed + dt
        end
        game:tick(0, 0, 0)
    end

    D.sleep(.6)
    assert(director:beginGameCapture())
    print("[RESERVE] BOOT " .. D.App.version .. " ZOOM " .. game.cam.commandZoom)
    assert(string.find(activate("弓队4"), "预备", 1, true))
    local spawn = march[4][4].points[1]
    assert(math.abs(squad.position.x - spawn[1]) < .0001 and math.abs(squad.position.z - spawn[2]) < .0001)
    center(spawn[1], spawn[2])
    local idleSample = pose("Idle")
    state("A_DEPLOY", "Idle", idleSample, "预备")

    assert(activate("调往主陆路"))
    assert(b.orders == 1 and b.selected == 4 and unit.to == 1 and unit.eta > 0 and unit.zone == 4)
    local travelTime = unit.eta
    print(string.format("[RESERVE] PATH %.9f %.9f %d", unit.path.length, travelTime, #unit.path.points))
    state("B_ORDER", "Idle", idleSample, "行军")
    activate("弓队1")
    assert(b.selected == 1)
    activate("调往侧翼")
    assert(b.orders == 0 and b.units[1].to == 2 and b.units[1].eta > 0)
    activate("弓队4")
    assert(b.selected == 4 and unit.eta == travelTime)
    activate("开始本波")
    assert(b.phase == "交战")
    step(2.4)
    assert(unit.eta > 0 and math.abs(unit.eta - travelTime + 2.4) < .00001)
    center(squad.position.x, squad.position.z)
    state("C_MOVE", "Walk", pose("Walk"))

    local loops = 0
    while unit.eta > .000001 do
        loops = loops + 1
        assert(loops < 300, "arrival timeout")
        if b.phase == "间歇" then
            local hold = unit.eta
            step(.2)
            assert(unit.eta == hold)
            print(string.format("[RESERVE] PAUSED %d %.9f", b.wave, hold))
            activate("开始本波")
        end
        assert(b.phase == "交战", b.phase)
        step(.2)
    end
    local dest = march[1][1].points[1]
    assert(unit.eta == 0 and unit.zone == 1)
    assert(math.abs(squad.position.x - dest[1]) < .0001 and math.abs(squad.position.z - dest[2]) < .0001)
    center(squad.position.x, squad.position.z)
    state("D_ARRIVE", "Idle", pose("Idle"))
    director:endGameCapture()
    ui:removeFromParent()
    game:close()
    assert(shots == 16)
    print("[RESERVE] DONE 16")
    D.App:shutdown()
end)
