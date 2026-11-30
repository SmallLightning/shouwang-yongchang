local D = require("Dora")
local Director,V = D.Director,D.Vec3
local stage=Director.entry.scene
local camera=D.Camera3D()
Director:pushCamera(camera)
Director.clearColor=D.Color(0xffeee8db)
local folder=debug.getinfo(1,"S").source:match("^@(.+[/\\])")
local function path(name) return (folder or "")..name end
local flag=path("frames/capture.flag")
local capture=D.Content:exist(flag)
local where=capture and D.Content:load(flag):match("^%s*(.-)%s*$")
local rate=capture and .35 or 1
local light=D.DirectionalLight3D()
light.color=D.Color3(0xfffaf0)
light.intensity=.85
light.angleX,light.angleY=-53,27
light.castShadow=true
stage:addChild(light)
stage:addChild(assert(D.Model3D(path("ground.glb"))))
local SCALE=16/33.52
local changed={"001","002","003","005","004map"}
local actors={before={},after={},control={}}
local function add(side,key)
    local m=assert(D.Model3D(path(side.."/"..key..".glb")))
    m.scale=V(SCALE,SCALE,SCALE)
    m.angleY=180
    m.visible=false
    m.speed=rate
    stage:addChild(m)
    assert(math.abs(m:getWorldBoundsMin().y)<.0001 and m.materialCount==1)
    actors[side][key]=m
    local walk=m:play("Walk",true)
    assert(walk>0)
    local hold=key=="004map" and m:play("MapHeld",true) or 0
    if key=="004map" then assert(hold>0) end
    print(string.format("[WFIX] LOAD %s %s %s %.9f %.9f %.9f",side,key,D.App.version,m:getWorldBoundsMin().y,walk,hold))
end
for _,side in ipairs({"before","after"}) do
    for _,key in ipairs(changed) do add(side,key) end
end
add("control","004")
add("control","015")

local timeline={
    {"history","before",2.36},{"history","after",2.36},
    {"special","before",2.36},{"special","after",2.36},
    {"hold","before",1.08},{"hold","after",1.08},
}
local tracks={
    history={{"001","Walk"},{"002","Walk"},{"003","Walk"},{"005","Walk"},{"004","Walk","control"}},
    special={{"004map","Walk"},{"015","Idle","control"}},
    hold={{"004map","MapHeld"},{"015","Idle","control"}}
}
local cuts={0}
for i,seg in ipairs(timeline) do cuts[i+1]=cuts[i]+seg[3] end
local run=0
local elapsed=0
local nextFrame=0
local waiting=false
local idx=0
local started=0
local active={}
local function cut(n)
    local chapter,side=timeline[n][1],timeline[n][2]
    for _,group in pairs(actors) do
        for _,m in pairs(group) do m.visible=false end
    end
    local specs=tracks[chapter]
    local width=#specs
    local spacing=width==5 and .55 or .82
    if width==5 then
        camera:lookAt(V(-.43,1.65,7.18),V(0,.47,0))
        D.View.fieldOfView=15.4
    else
        camera:lookAt(V(-.7,1.65,4.70),V(0,.47,0))
        D.View.fieldOfView=17.5
    end
    active={}
    for i,t in ipairs(specs) do
        local m=actors[t[3] or side][t[1]]
        m.position=V((i-(width+1)*.5)*spacing,0,0)
        m.visible=true
        assert(m:play(t[2],true)>0)
        active[i]=m
    end
    print(string.format("[WFIX] SHOT %s %s %d %.8f",chapter,side,idx,elapsed))
end

if capture then assert(Director:beginGameCapture()) end
Director.entry:schedule(function(dt)
    elapsed=elapsed+dt*rate
    if waiting then return false end
    if elapsed>=cuts[#cuts] then
        if capture then Director:endGameCapture() end
        print(string.format("[WFIX] DONE %d %.8f",idx,elapsed))
        return true
    end
    if run==0 or elapsed>=cuts[run+1] then
        run=run+1
        cut(run)
        started=elapsed
        nextFrame=elapsed+.065
    end
    if capture and elapsed>=nextFrame then
        local chapter,side=timeline[run][1],timeline[run][2]
        local n,t=idx,elapsed-started
        local phases={}
        for i,m in ipairs(active) do phases[i]=string.format("%.8f",m.elapsed) end
        local dst=string.format("%s/frame_%04d.png",where,n)
        if Director:captureGameAsync(dst,function(ok)
            waiting=false
            assert(ok,dst)
            print(string.format("[WFIX] FRAME %s %s %d %.8f %s",chapter,side,n,t,table.concat(phases,",")))
        end) then
            waiting=true
            idx=idx+1
            nextFrame=elapsed+1/40
        end
    end
    return false
end)
