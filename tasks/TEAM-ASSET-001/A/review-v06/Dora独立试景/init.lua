
local D = require("Dora")
local V, Director = D.Vec3, D.Director
local stage = Director.entry.scene
local camera = D.Camera3D()
Director:pushCamera(camera)
Director.clearColor = D.Color(0xffeee8db)

local root = debug.getinfo(1,"S").source:match("^@(.+[/\\])")
local function path(s) return (root or "") .. s end
local captureFlag=path("frames/capture.flag")
local capture=D.Content:exist(captureFlag)
local dst=capture and D.Content:load(captureFlag):match("^%s*(.-)%s*$")
local speed=capture and .30 or 1

local light=D.DirectionalLight3D()
light.color=D.Color3(0xfffaf0)
light.intensity=.85
light.angleX,light.angleY=-53,27
light.castShadow=true
stage:addChild(light)
stage:addChild(assert(D.Model3D(path("ground.glb"))))
local factor=16/33.52
local sections={
    hem={directory="衣装复装",tags={"003","004","004map"},space=.62},
    dress={directory="换装接地",tags={"field","merchant","smith","council"},space=.56},
    seat={directory="老人坐姿",tags={"elder_man","elder_woman"},space=.94},
}
local scenes={
    {"hem","before",2.40},{"hem","after",2.40},
    {"dress","before",4.95},{"dress","after",4.95},
    {"seat","front",4.60},{"seat","side",4.60},
}
local loaded={}
local seats={}
local function load3(file,x)
    local m=assert(D.Model3D(path(file)),file)
    m.scale=V(factor,factor,factor)
    m.angleY=180
    m.position=V(x,0,0)
    m.visible=false
    m.speed=speed
    stage:addChild(m)
    return m
end
for i,part in ipairs(scenes) do
    local kind,side=part[1],part[2]
    local c=sections[kind]
    if kind~="seat" or #seats==0 then
        local list={}
        for j,tag in ipairs(c.tags) do
            local x=(j-(#c.tags+1)*.5)*c.space
            local filename=c.directory.."/"..(kind=="seat" and "" or side.."/")..tag..".glb"
            local m=load3(filename,x)
            assert(m.materialCount==1,tag)
            list[j]={m=m,x=x,tag=tag}
            print(string.format("[END6] LOAD %s %s %s %s %.9f",kind,side,tag,D.App.version,m:getWorldBoundsMin().y))
            if kind=="seat" then seats[j]=load3(c.directory.."/stool.glb",x) end
        end
        loaded[i]=list
    else loaded[i]=loaded[i-1] end
end
local phase,age,clock,nextShot,index=0,0,0,.035,0
local busy=false
local actors
local function play(actors,name,loop)
    for _,e in ipairs(actors) do
        local du=e.m:play(name,loop)
        assert(du>0,e.tag.."/"..name)
        print(string.format("[END6] ACTION %d %s %s %.8f",phase,e.tag,name,du))
    end
end
local function start(i)
    if actors then for _,e in ipairs(actors) do e.m.visible=false end end
    for _,m in ipairs(seats) do m.visible=false end
    phase=i
    age=0
    nextShot=.025
    local kind,side=scenes[i][1],scenes[i][2]
    actors=loaded[i]
    for _,e in ipairs(actors) do
        e.m.position=V(e.x,0,0)
        e.m.visible=true
    end
    if kind=="hem" then
        camera:lookAt(V(2.8,1.50,-4.15),V(0,.46,0))
        D.View.fieldOfView=20
        play(actors,"BendKnee",false)
    elseif kind=="dress" then
        camera:lookAt(V(-.55,1.57,6.74),V(0,.43,.20))
        D.View.fieldOfView=15.0
        play(actors,"Walk",true)
    else
        for _,m in ipairs(seats) do m.visible=true end
        if side=="front" then
            camera:lookAt(V(-.65,1.44,5.13),V(0,.45,-.09))
            D.View.fieldOfView=18
        else
            camera:lookAt(V(4.1,1.30,3.38),V(0,.44,-.09))
            D.View.fieldOfView=17.5
        end
        play(actors,"SitDown",false)
    end
    print(string.format("[END6] SHOT %d %s %s",phase,kind,side))
end

local seated,standing,knee=false,false,false
if capture then assert(Director:beginGameCapture()) end
Director.entry:schedule(function(dt)
    clock=clock+dt*speed
    age=age+dt*speed
    if busy then return false end
    if phase==0 or age>=scenes[phase][3] then
        if phase==#scenes then
            if capture then Director:endGameCapture() end
            print(string.format("[END6] DONE %d %.8f",index,clock))
            return true
        end
        seated,standing,knee=false,false,false
        start(phase+1)
    end
    local k,side=scenes[phase][1],scenes[phase][2]
    if k=="dress" then
        for _,e in ipairs(actors) do e.m.position=V(e.x,0,.13*math.min(age,2.85)) end
        if not knee and age>=2.85 then knee=true;play(actors,"BendKnee",false) end
    elseif k=="seat" then
        if not seated and age>=1.20 then seated=true;play(actors,"SitIdle",true) end
        if not standing and age>=2.80 then standing=true;play(actors,"SitUp",false) end
    end
    if capture and age>=nextShot then
        local n,j,t=index,phase,age
        local samples={}
        for _,e in ipairs(actors) do samples[#samples+1]=string.format("%.6f",e.m.elapsed) end
        local clocks=table.concat(samples,",")
        if Director:captureGameAsync(string.format("%s/frame_%04d.png",dst,n),function(ok)
            busy=false
            assert(ok)
            print(string.format("[END6] FRAME %d %d %.8f %s",j,n,t,clocks))
        end) then
            busy=true
            index=index+1
            nextShot=age+1/32
        end
    end
    return false
end)
