local D=require("Dora")
local V=D.Vec3
local director=D.Director
D.App.devMode=false
local s=director.entry.scene
local w=D.PhysicsWorld3D()
assert(w,"No 3D world")
director.entry:addChild(w)
w.gravity=V(0,-9.81,0)
local function box(px,py,pz,hx,hy,hz)
    local d=D.BodyDef3D()
    d.type=D.PhysicsWorld3D.Static
    assert(d:attach(D.FixtureDef3D:box(V(hx,hy,hz))))
    return assert(D.Body3D(d,w,V(px,py,pz)))
end
local floor=box(0,-.1,0,4,.1,4)
local wall=box(0,.5,1.1,2,.5,.1)
local node=D.Node3D()
node.position=V(0,.8,0)
s:addChild(node)
local c=assert(w:createCharacter(node,.33,.17,45,.20))
print("[PILOT] BOOT "..D.App.version)
local ray=w:raycast(V(0,.3,0),V(0,-.3,0),function(body,point,normal)
    print(string.format("[PILOT] RAY %.6f %.6f",point.y,normal.y))
    return true
end)
assert(ray)
local t=0
director.entry:schedule(function(dt)
    t=t+1
    if t==45 or t==75 or t==150 then
        local p=node.position
        local v=c.velocity
        print(string.format("[PILOT] STEP %d %.7f %.7f %.7f %s %.7f %.7f %.7f",
            t,p.x,p.y,p.z,tostring(c.grounded),c.groundNormal.y,v.y,v.z))
    end
    if t==45 then c.desiredVelocity=V(0,0,1.0) end
    if t>=150 then
        print("[PILOT] DONE")
        D.App:shutdown()
        return true
    end
    return false
end)
