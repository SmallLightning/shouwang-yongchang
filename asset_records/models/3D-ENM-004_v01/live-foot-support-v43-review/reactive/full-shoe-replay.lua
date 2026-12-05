local D=require("Dora")
local V, director=D.Vec3,D.Director
local dir=D.Path(D.Content.assetPath,"SmokeAssets","enm004-live-shoe-current-v43-r2")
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
    batches=batches+1
end

local function read(line)
    local id,name,frame,foot,j,x,y,z=line:match("^(%d+),([%w_]+),(%d+),(%w+),(%d+),([-0-9.]+),([-0-9.]+),([-0-9.]+)$")
    assert(id and name,"Malformed shoe point")
    id,frame,x,y,z=tonumber(id),tonumber(frame),tonumber(x),tonumber(y),tonumber(z)
    local key=name..":"..frame..":"..foot
    if groupKey~=key then
        flush()
        active={case=name,frame=frame,foot=foot,count=0,minimum=math.huge,maximum=-math.huge}
        groupKey=key
    end
    if case~=name then build(name) end
    local hit=world:raycast(V(x,5,z),V(x,-1,z),function(body,point,normal)
        local gap=y-point.y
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
    if chunk>78 then return nil end
    local file=string.format("stance-points-%03d.csv",chunk)
    local data=assert(D.Content:load(D.Path(dir,file)))
    assert(type(data)=="string" and #data>0,"Content could not load shoe point chunk")
    lineIterator=data:gmatch("[^\r\n]+")
    return lineIterator()
end

local settle=0
director.entry:schedule(function()
    if settle>0 then
        settle=settle-1
        if settle==0 then D.App:shutdown(); return true end
        return false
    end
    for _=1,7200 do
        local line=nextLine()
        if line==nil then
            flush()
            print(string.format("[SHOE] DONE rays=%d pairs=%d",rays,batches))
            settle=12
            return false
        end
        read(line)
    end
    return false
end)

