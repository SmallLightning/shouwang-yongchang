local D = require("Dora")
local V, Director = D.Vec3, D.Director
local camera = D.Camera3D()
local stage = Director.entry.scene
Director:pushCamera(camera)
Director.clearColor = D.Color(0xffeee8db)

local function path(name)
    local folder = debug.getinfo(1, "S").source:match("^@(.+[/\\])")
    return folder and folder .. name or name
end

local flag=path("frames/capture.flag")
local capture=D.Content:exist(flag)
local folder=capture and D.Content:load(flag):match("^%s*(.-)%s*$")
local rate=capture and .37 or 1
local light=D.DirectionalLight3D()
light.color=D.Color3(0xfffaf0)
light.intensity=.86
light.angleX,light.angleY=-53,27
light.castShadow=true
stage:addChild(light)
stage:addChild(assert(D.Model3D(path("ground.glb"))))

local scale=16/33.52
local specs={
    {"004","npc-004_main",-.61},{"012","npc-012_bare",0},{"015","npc-015_main",.61},
    {"map","npc-004_spread_map",-.61},{"bag","npc-012_bag",0},
    {"field","npc-014_field",-.90},{"merchant","npc-014_merchant",-.30},
    {"council","npc-014_council",.30},{"smith","npc-014_smith",.90},
}
local actors={}
for _,e in ipairs(specs) do
    local actor=assert(D.Model3D(path(e[2]..".glb")),"Missing "..e[2])
    actors[e[1]]=actor
    stage:addChild(actor)
    actor.scale=V(scale,scale,scale)
    actor.position=V(e[3],0,0)
    actor.angleY=180
    actor.visible=false
    local sole=actor:getWorldBoundsMin().y
    local h=(actor:getLocalBoundsMax().y-actor:getLocalBoundsMin().y)*scale
    assert(math.abs(sole)<.0001 and actor.materialCount==1)
    print(string.format("[AEND] LOAD %s %s Dora=%s h=%.8f sole=%.8f yaw=180 material=%d",
          e[1],e[2],D.App.version,h,sole,actor.materialCount))
end

local function show(keys)
    for _,actor in pairs(actors) do actor.visible=false end
    for _,key in ipairs(keys) do actors[key].visible=true end
end

local function play(key,clip,loop)
    local actor=actors[key]
    actor.speed=rate
    local n=actor:play(clip,loop or false)
    assert(n>0,key.." missing "..clip)
    print(string.format("[AEND] PLAY %s %s %.6f",key,clip,n))
end

local fames={"field","merchant","council","smith"}
local function play_set(keys,clip,loop)
    for _,k in ipairs(keys) do play(k,clip,loop) end
end

local stamps={}
local elapsed,nextFrame,idx=0,0,0
local pending,phase=false,nil
local function cut(name,cameras,target,fov,keys,playback)
    if phase~=name then
        phase=name
        stamps[name]=elapsed
        print(string.format("[AEND] SHOT %s %.8f %d",name,elapsed,idx))
        show(keys)
        playback()
    end
    D.View.fieldOfView=fov
    camera:lookAt(V(cameras[1],cameras[2],cameras[3]),V(target[1],target[2],target[3]))
end

if capture then assert(Director:beginGameCapture()) end
Director.entry:schedule(function(dt)
    elapsed=elapsed+dt*rate
    if pending then return false end
    if elapsed<2.3 then
        cut("Stand",{-.56,1.53,5.24},{0,.48,0},15.3,{"004","012","015"},
            function() play_set({"004","012","015"},"Idle",true) end)
    elseif elapsed<5.5 then
        cut("Walk",{-.74,1.72,5.64},{0,.46,.21},14.1,{"004","012","015"},
            function()
                play("004","Walk",true)
                play("012","ShortStep",false)
                play("015","Walk",true)
            end)
        local t=elapsed-stamps["Walk"]
        actors["004"].position=V(-.61,0,.145*t)
        actors["015"].position=V(.61,0,.155*t)
    elseif elapsed<8.6 then
        cut("Action",{-.93,1.92,4.68},{-.01,.50,.07},16.7,{"map","bag","015"},
            function()
                actors["015"].position=V(.61,0,0)
                play("map","MapHeld",false)
                play("bag","BendKnee",false)
                play("015","LookBack",false)
            end)
        if elapsed-stamps["Action"]>1.70 and not stamps.Extra then
            stamps.Extra=elapsed
            play("bag","Wave",false)
            play("015","Talk",false)
        end
    elseif elapsed<10.7 then
        cut("Wardrobe",{-.35,1.63,6.90},{0,.52,0},14.3,fames,
            function() play_set(fames,"Idle",true) end)
    elseif elapsed<14.8 then
        cut("WardrobeMove",{-.55,1.73,6.97},{0,.46,.22},14.4,fames,
            function() play_set(fames,"Walk",true) end)
        local t=elapsed-stamps.WardrobeMove
        if t<2.45 then
            for _,e in ipairs(specs) do
                if e[1]=="field" or e[1]=="merchant" or e[1]=="council" or e[1]=="smith" then
                    actors[e[1]].position=V(e[3],0,t*.13)
                end
            end
        elseif not stamps.Bend then
            stamps.Bend=elapsed
            play_set(fames,"BendKnee",false)
        end
    else
        if capture then Director:endGameCapture() end
        print(string.format("[AEND] DONE frames=%d elapsed=%.8f",idx,elapsed))
        return true
    end
    if capture and elapsed>=nextFrame then
        local frame,t=idx,elapsed
        local dst=string.format("%s/frame_%04d.png",folder,frame)
        if Director:captureGameAsync(dst,function(ok)
            pending=false
            assert(ok,"capture failed")
            print(string.format("[AEND] FRAME %04d %.8f",frame,t))
        end) then
            pending=true
            idx=idx+1
            nextFrame=(math.floor(elapsed*24)+1)/24
        end
    end
    return false
end)
