local D = require("Dora")
local V, director = D.Vec3, D.Director
local stage = director.entry.scene
local folder = D.Path(D.Content.assetPath,"SmokeAssets","attachment-probe-v01","axis-fixture")
local track = assert(load(D.Content:load(D.Path(folder,"axis_track.lua")),"axis_track"))()
local function model(name) return assert(D.Model3D(D.Path(folder,name))) end

D.App.devMode = false
D.App.winSize = D.Size(960,720)
director.clearColor = D.Color(0xffe6e0d7)
local camera = D.Camera3D()
director:pushCamera(camera)
camera:lookAt(V(0,1.06,4.3),V(0,1.06,0))
D.View.fieldOfView = 35
local lamp = D.DirectionalLight3D()
lamp.color, lamp.intensity = D.Color3(0xffffff),1
lamp.angleX,lamp.angleY = -42,28
stage:addChild(lamp)

local actor = model("axis-reference.glb")
stage:addChild(actor)
actor.angleY = 180
local pivot, yaw, pitch, roll = D.Node3D(),D.Node3D(),D.Node3D(),D.Node3D()
local external = model("axis-external.glb")
stage:addChild(pivot)
pivot:addChild(yaw)
yaw:addChild(pitch)
pitch:addChild(roll)
roll:addChild(external)
local points = {{.11,-.06,-.09},{-.015,-.29,-.27}}
local offsetX = -.27

local function sample(elapsed)
    local frames = track.frames
    local n = math.max(0,math.min(#frames-1,elapsed*track.rate))
    local index = math.min(math.floor(n)+1,#frames-1)
    local weight = n+1-index
    local a,b = frames[index],frames[index+1]
    local p = {}
    for i = 1,7 do p[i]=a[i]+(b[i]-a[i])*weight end
    local qlen = math.sqrt(p[4]^2+p[5]^2+p[6]^2+p[7]^2)
    for i = 4,7 do p[i]=p[i]/qlen end
    return table.unpack(p)
end

local function drive(t, measure)
    local px,py,pz,x,y,z,w = sample(t)
    local wp = actor:convertToWorldSpace(V(px,py,pz))
    pivot.position = V(wp.x+offsetX,wp.y,wp.z)
    pivot.angleY = actor.angleY
    pitch.angleX = math.deg(math.asin(math.max(-1,math.min(1,2*(w*x-y*z)))))
    yaw.angleY = math.deg(math.atan(2*(x*z+w*y),1-2*(x*x+y*y)))
    roll.angleZ = math.deg(math.atan(2*(x*y+w*z),1-2*(x*x+z*z)))
    if not measure then return end
    local maxError = 0
    for id,point in ipairs(points) do
        local a,b,c = table.unpack(point)
        local u,v,s = 2*(y*c-z*b),2*(z*a-x*c),2*(x*b-y*a)
        local expected = actor:convertToWorldSpace(V(
            px+a+w*u+y*s-z*v, py+b+w*v+z*u-x*s, pz+c+w*s+x*v-y*u))
        local actual = external:convertToWorldSpace(V(a,b,c))
        local error = math.sqrt((actual.x-expected.x-offsetX)^2+(actual.y-expected.y)^2+(actual.z-expected.z)^2)
        maxError = math.max(maxError,error)
        print(string.format("[BAXIS] POINT %d %.7f %.7f %.7f %.8f",id,expected.x,expected.y,expected.z,error))
    end
    assert(maxError<0.0003,"Dora prop axes differed from the authored targets")
end

local frames={{name="FRONT_01",at=.13},{name="FRONT_02",at=.32},{name="FRONT_03",at=.55,pause=true},
    {name="TURN_03",at=.55,turn=true},{name="TURN_04",at=.73},{name="TURN_05",at=.87}}
local index,pending=1,false
assert(math.abs(actor:play("Walk",true)-1)<1e-4,"unexpected Walk duration")
print("[BAXIS] BOOT " .. D.App.version)
assert(director:beginGameCapture(),"capture unavailable")
director.entry:schedule(function()
    if index>#frames then
        director:endGameCapture()
        print("[BAXIS] DONE")
        D.App:shutdown()
        return true
    end
    if pending then return false end
    local frame = frames[index]
    local t=actor.elapsed
    if t<frame.at then
        drive(t,false)
        return false
    end
    pending=true
    actor:pause()
    if frame.turn then actor.angleY=135 end
    t=actor.elapsed
    print(string.format("[BAXIS] POSE %s %.6f %d",frame.name,t,actor.angleY))
    drive(t,true)
    assert(director:captureGameAsync(D.Path(folder,frame.name .. ".png"),function(ok,clock,size)
        assert(ok,"capture failed: " .. frame.name)
        print(string.format("[BAXIS] FRAME %s %.6f %.6f %dx%d",frame.name,t,clock,size.width,size.height))
        if not frame.pause then actor:resume() end
        index=index+1
        pending=false
    end))
    return false
end)
