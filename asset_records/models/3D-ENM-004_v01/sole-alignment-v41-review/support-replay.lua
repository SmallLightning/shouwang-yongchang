local D=require("Dora")
local V, director=D.Vec3,D.Director
local dir=D.Path(D.Content.assetPath,"SmokeAssets","enm004-sole-alignment-v41-r3")
local layout=dofile(D.Path(dir,"terrain-geometry.lua"))
D.App.devMode=false

local world, solids, case
local active, groupKey
local rays, batches=0,0

local function build(name)
    if world then world:removeFromParent() end
    world=D.PhysicsWorld3D()
    director.entry:addChild(world)
    solids={}
    for _,p in ipairs(assert(layout[name])) do
        local def=D.BodyDef3D()
        def.type=D.PhysicsWorld3D.Static
        assert(def:attach(D.FixtureDef3D:box(V(table.unpack(p.half)))))
        solids[p.name]=assert(D.Body3D(def,world,V(table.unpack(p.position)),V(table.unpack(p.angles))))
    end
    case=name
end

local function flush()
    if not active then return end
    local m=active
    print(string.format("[SHOE] SOLE %s %d %s %d %.9f %.9f %s %d %.9f %.9f %.9f %.9f",
        m.case,m.frame,m.foot,m.count,m.minimum,m.maximum,m.body,m.point,
        m.x,m.y,m.z,m.ground))
    if m.count==8 then print(string.format("[BAND] %s %d %s %d",m.case,m.frame,m.foot,m.inband)) end
    batches=batches+1
end

local function read(line)
    local id,name,frame,foot,j,x,y,z=line:match("^(%d+),([%w_]+),(%d+),(%w+),(%d+),([-0-9.]+),([-0-9.]+),([-0-9.]+)$")
    assert(id and name,"Malformed shoe point")
    id,frame,x,y,z=tonumber(id),tonumber(frame),tonumber(x),tonumber(y),tonumber(z)
    local key=name..":"..frame..":"..foot
    if groupKey~=key then
        flush()
        active={case=name,frame=frame,foot=foot,count=0,inband=0,minimum=math.huge,maximum=-math.huge}
        groupKey=key
    end
    if case~=name then build(name) end
    local hit=world:raycast(V(x,5,z),V(x,-1,z),function(body,point,normal)
        local gap=y-point.y
        if math.abs(gap)<=.01 then active.inband=active.inband+1 end
        if gap<active.minimum then
            local tag="unknown"
            for key,solid in pairs(solids) do if solid==body then tag=key end end
            assert(tag~="unknown")
            active.minimum,active.body,active.point=gap,tag,id
            active.x,active.y,active.z,active.ground=x,y,z,point.y
        end
        active.maximum=math.max(active.maximum,gap)
        active.count=active.count+1
        return true
    end)
    assert(hit,"Terrain ray returned no hit")
    rays=rays+1
end

print("[SHOE] BOOT "..D.App.version)
local chunk,lineIterator=0,nil
local function nextLine()
    if lineIterator then
        local line=lineIterator()
        if line then return line end
    end
    chunk=chunk+1
    if chunk>43 then return nil end
    local file=string.format("stance-points-%03d.csv",chunk)
    local data=assert(D.Content:load(D.Path(dir,file)))
    assert(type(data)=="string" and #data>0,"Content could not load shoe point chunk")
    lineIterator=data:gmatch("[^\r\n]+")
    return lineIterator()
end

local model=assert(D.Model3D(D.Path(dir,"character.glb")))
director.entry.scene:addChild(model)
assert(model.animationCount==27 and model.materialCount==1)
local clips={"Ramp_Stop_Sole_DRAFT","Ramp_Restart_Sole_DRAFT"}
local durations={1.7500035,3.6166778}
local index,lastTime,lastSample,samples=1,0,0,0
local function play()
    local duration=model:play(clips[index],false)
    assert(math.abs(duration-durations[index])<.00001,"Dora did not load candidate animation duration")
    print(string.format("[STANCE] PLAY %s %.8f",clips[index],duration))
end
local playbackDone=false
local warmup=0
local function playback()
    if warmup<12 then
        warmup=warmup+1
        if warmup==12 then play() end
        return false
    end
    if playbackDone then return true end
    local elapsed=model.elapsed
    if elapsed>lastTime and elapsed<(durations[index]-.000001) then
        assert(elapsed>=lastSample)
        lastSample=elapsed
        samples=samples+1
        print(string.format("[STANCE] FRAME %s %.8f",clips[index],elapsed))
    end
    if lastSample>durations[index]-.10 and (elapsed>=(durations[index]-.000001) or elapsed<lastTime) then
        assert(samples>=5,"Candidate elapsed time did not progress")
        print(string.format("[STANCE] END %s samples=%d last=%.8f elapsed=%.8f",clips[index],samples,lastSample,elapsed))
        index=index+1
        if index>#clips then
            playbackDone=true
            model:removeFromParent()
        else
            lastTime,lastSample,samples=0,0,0
            play()
        end
    else
        lastTime=elapsed
    end
    return false
end

director.entry:schedule(function()
    if not playback() then return false end
    for _=1,2400 do
        local line=nextLine()
        if line==nil then
            flush()
            print(string.format("[SHOE] DONE rays=%d pairs=%d",rays,batches))
            D.App:shutdown()
            return true
        end
        read(line)
    end
    return false
end)




