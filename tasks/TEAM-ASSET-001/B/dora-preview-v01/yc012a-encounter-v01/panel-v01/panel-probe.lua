local D=require("Dora")
local V=D.Vec3
local director=D.Director
local folder="D:/CodexData/tmp/yongchang-b-dora-v01/host/SmokeAssets/yc012a-panel-v01"
local root=D.Path(folder,"tasks","YC-012A")
local capture=D.Path(folder,"capture-v4")
local search=D.Content.searchPaths
table.insert(search,1,root)
D.Content.searchPaths=search

local actors={}
local matchEnv=setmetatable({PROBE_MODEL=function(n,i,j)
    if i<=3 then actors[i]=actors[i] or {}; actors[i][j]=n end
end},{__index=_G})
local matched=assert(load(assert(D.Content:load("matched_view.lua")),"@matched_view.lua","t",matchEnv))()
package.loaded.encounter_view=matched
local cfg=assert(load(assert(D.Content:load("GEAR_CONFIG.lua")),"@GEAR_CONFIG.lua"))()
local bows=assert(load(assert(D.Content:load("BOW_CONFIG.lua")),"@BOW_CONFIG.lua"))()
assert(bows[5].id=="C4")
local mounts={bows[5],cfg[2].fitted,cfg[3].fitted}
mounts[1].name="bow"
local function node(parent)
    local item=D.Node3D()
    parent:addChild(item)
    return item
end
local function attach(parent,actor,part)
    local start=node(parent)
    start.position,start.angleY,start.scale=actor.position,actor.angleY,actor.scale
    local pivot=node(start)
    pivot.position=V(table.unpack(part.location))
    local yaw=node(pivot)
    local pitch=node(yaw)
    local roll=node(pitch)
    local x,y,z,w=table.unpack(part.rotation)
    yaw.angleY=math.deg(math.atan(2*(x*z+w*y),1-2*(x*x+y*y)))
    pitch.angleX=math.deg(math.asin(math.max(-1,math.min(1,2*(w*x-y*z)))))
    roll.angleZ=math.deg(math.atan(2*(x*y+w*z),1-2*(x*x+z*z)))
    local equip=assert(D.Model3D("models/"..part.name..".glb"))
    assert(equip.materialCount>0)
    equip.scale=V(part.scale,part.scale,part.scale)
    roll:addChild(equip)
end

D.thread(function()
    local function note(line) print("[YCPANEL] GAME "..line) end
    local game=require("game").new(note,D.Path(folder,"probe-save.txt"))
    local s=game.story
    local story=require("story")
    local data=require("registry_data")
    s:advanceIntro(); s:advanceIntro(); s:advanceIntro("")
    for i=1,6 do
        assert(s:act(story.nodes[s.step][2]))
        assert(s:finishTalk())
    end
    assert(s.page=="演练" and s.step==6 and s.battle.phase=="部署")
    local b=s.battle
    assert(game.cam.commandZoom==55,"full game command zoom changed")
    local px,pz=table.unpack(data.targets.de.point)
    local map=game.map
    map.x,map.y,map.z=px,pz,map:elevation(px,pz)
    game.cam:switch("Command",game:foot())
    game.cam.cx,game.cam.cz=93,64
    game.cam:update(.7,game:foot())
    game:tick(0,0,0)
    for i,unit in ipairs(actors) do
        for _,actor in ipairs(unit) do attach(game.encounterView.squads[i],actor,mounts[i]) end
    end

    local pending,pressed=nil,nil
    local nativeUI=require("ImGui")
    local wrapped=setmetatable({Button=function(text,...)
        local native=nativeUI.Button(text,...)
        local activate=pending and string.find(text,pending,1,true)==1
        if activate then
            pressed=text
            pending=nil
            print("[YCPANEL] BUTTON "..text)
        end
        return native or activate
    end},{__index=nativeUI})
    local panelEnv=setmetatable({require=function(name)
        if name=="ImGui" then return wrapped end
        return require(name)
    end},{__index=_G})
    local draw=assert(load(assert(D.Content:load("panel.lua")),"@panel.lua","t",panelEnv))()(game)
    local host=D.Node()
    director.entry:addChild(host)
    host:schedule(function() draw();return false end)
    local function activate(prefix)
        pressed=nil
        pending=prefix
        local limit=D.App.runningTime+3
        repeat D.sleep() until pressed or D.App.runningTime>limit
        assert(pressed,"panel button unavailable: "..prefix)
    end

    local function cameraCoords(pos)
        local _,_,_,yaw,pitch=table.unpack(game.cam.pose)
        local forward={math.sin(yaw)*math.cos(pitch),math.sin(pitch),math.cos(yaw)*math.cos(pitch)}
        local right={-math.cos(yaw),0,math.sin(yaw)}
        local up={right[2]*forward[3]-right[3]*forward[2],
                  right[3]*forward[1]-right[1]*forward[3],
                  right[1]*forward[2]-right[2]*forward[1]}
        local eye=game.cam.node.position
        local q={pos.x-eye.x,pos.y-eye.y,pos.z-eye.z}
        local dot=function(a,b) return a[1]*b[1]+a[2]*b[2]+a[3]*b[3] end
        local size=D.View.size
        local focal=size.height/(2*math.tan(math.rad(D.View.fieldOfView/2)))
        return size.width/2+focal*dot(q,right)/dot(q,forward),
               size.height/2-focal*dot(q,up)/dot(q,forward)
    end
    local function selectWorld(i)
        local p=game.encounterView.squads[i].position
        local mx,my=cameraCoords(V(p.x,0,p.z))
        local size=D.View.size
        assert(mx>=0 and mx<=size.width and my>=0 and my<=size.height,"map ray outside viewport")
        local allowed=mx>560 or my>340
        local screen=D.Vec2(mx,size.height-my)
        local o,r=director.entry:getRayOrigin(screen),director.entry:getRayDirection(screen)
        assert(r.y<-.0001,"ground ray")
        local t=-o.y/r.y
        local x,z=o.x+t*r.x,o.z+t*r.z
        local err=math.sqrt((x-p.x)^2+(z-p.z)^2)
        print(string.format("[YCPANEL] RAY %d %.3f %.3f %.6f %.6f %.7f",i,mx,my,x,z,err))
        assert(err<.15,"ground-ray error")
        print(string.format("[YCPANEL] GUARD %d %s",i,tostring(allowed)))
        if not allowed then return false end
        b:ordersAt(x,z,true,game.encounterView)
        assert(b.selected==i,"map selection")
        return true
    end
    local function shot(tag)
        local p=game.encounterView.squads[3].position
        print(string.format("[YCPANEL] STATE %s %d %d %s %.5f %.6f %.6f %.6f",
            tag,b.selected,b.orders,b.phase,b.clock,b.units[3].eta,p.x,p.z))
        D.sleep(.13)
        local screen=D.Path(capture,tag.."_FULL.tga")
        D.App:saveScreenshot(screen)
        local limit=D.App.runningTime+4
        repeat D.sleep() until D.Content:exist(screen) or D.App.runningTime>limit
        assert(D.Content:exist(screen),"Full screenshot missing")
        local done=false
        assert(director:captureGameAsync(D.Path(capture,tag..".png"),function(ok,clock,size)
            assert(ok,tag)
            print(string.format("[YCPANEL] FRAME %s %.7f %dx%d",tag,clock,size.width,size.height))
            done=true
        end))
        repeat D.sleep() until done
    end

    local function panTo(x,z)
        for _=1,180 do
            local dx,dz=x-game.cam.cx,z-game.cam.cz
            local distance=math.sqrt(dx*dx+dz*dz)
            if distance<.001 then break end
            local dt=math.min(.1,distance/24)
            game.cam:input(dx/distance,dz/distance,0,dt)
            game.cam:update(dt,game:foot())
        end
        assert(math.abs(game.cam.cx-x)<.001 and math.abs(game.cam.cz-z)<.001,"pan target")
        print(string.format("[YCPANEL] PAN %.6f %.6f",game.cam.cx,game.cam.cz))
    end
    D.sleep(.7)
    assert(director:beginGameCapture())
    print("[YCPANEL] BOOT "..D.App.version.." GAME_ZOOM "..game.cam.commandZoom)
    shot("A_BOW_SELECTED")
    activate("枪队2")
    assert(b.selected==2)
    shot("B_SPEAR_BUTTON")
    assert(selectWorld(1),"bow map selection was blocked")
    if not selectWorld(3) then activate("刀盾队3") end
    assert(b.selected==3)
    shot("C_SHIELD_SELECTED")
    activate("枪队2")
    local shield=game.encounterView.squads[3].position
    panTo(shield.x,shield.z)
    assert(selectWorld(3),"shield map selection after pan")
    shot("D_SHIELD_CENTERED")
    panTo(93,64)
    activate("调往主陆路")
    assert(b.orders==1 and b.units[3].to==1 and b.units[3].eta>0 and b.phase=="部署")
    shot("E_SHIELD_ORDERED")
    activate("开始本波")
    assert(b.phase=="交战")
    for i=1,16 do game:tick(.1,0,0) end
    assert(math.abs(b.clock-1.6)<.00001)
    shot("F_SHIELD_MOVING")
    director:endGameCapture()
    host:removeFromParent()
    game:close()
    print("[YCPANEL] DONE 6")
    D.App:shutdown()
end)
