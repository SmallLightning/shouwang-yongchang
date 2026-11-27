-- [ts]: init.ts
local ____exports = {} -- 1
local ____Dora = require("Dora") -- 2
local Camera2D = ____Dora.Camera2D -- 2
local Color = ____Dora.Color -- 2
local Director = ____Dora.Director -- 2
local DrawNode = ____Dora.DrawNode -- 2
local Node = ____Dora.Node -- 2
local Sprite = ____Dora.Sprite -- 2
local Vec2 = ____Dora.Vec2 -- 2
local sceneTag = "YC-000A" -- 4
local playerPosition = Vec2(36, -12) -- 5
local player = Sprite("assets/yc-000a-player.png") -- 7
if not player then -- 7
	error("YC-000A: could not load the player placeholder") -- 9
end -- 9
player.anchor = Vec2(0.5, 0) -- 11
player.position = playerPosition -- 12
player.filter = "Point" -- 13
player.scaleX = 3 -- 14
player.scaleY = 3 -- 15
local ground = DrawNode() -- 18
ground:drawPolygon( -- 19
	{ -- 19
		Vec2(-168, 0), -- 20
		Vec2(0, -84), -- 20
		Vec2(168, 0), -- 20
		Vec2(0, 84) -- 20
	}, -- 20
	Color(4285438068), -- 21
	2, -- 21
	Color(4281817416) -- 21
) -- 21
ground:drawEllipse( -- 22
	playerPosition, -- 22
	19, -- 22
	7, -- 22
	Color(4282739795) -- 22
) -- 22
local entry = Director.entry -- 24
if entry:getChildByTag(sceneTag) then -- 24
	entry:removeChildByTag(sceneTag, true) -- 26
end -- 26
local scene = Node() -- 28
scene:addChild(ground, 0) -- 29
scene:addChild(player, 1) -- 30
entry:addChild(scene, 0, sceneTag) -- 31
local camera = Camera2D(sceneTag) -- 33
camera.position = Vec2(0, 0) -- 34
camera.zoom = 1 -- 35
Director:pushCamera(camera) -- 36
scene:onCleanup(function() -- 37
	Director:removeCamera(camera) -- 38
	print("[YC-000A] scene cleaned") -- 39
end) -- 37
local sceneCount = 0 -- 42
entry:eachChild(function(child) -- 43
	if child.tag == sceneTag then -- 43
		sceneCount = sceneCount + 1 -- 45
	end -- 45
	return false -- 47
end) -- 43
local ____print_3 = print -- 49
local ____sceneCount_2 = sceneCount -- 49
local ____opt_0 = scene.children -- 49
____print_3((((("[YC-000A] roots=" .. tostring(____sceneCount_2)) .. ", children=") .. tostring(____opt_0 and ____opt_0.count)) .. ", camera=") .. Director.currentCamera.name) -- 49
return ____exports -- 49