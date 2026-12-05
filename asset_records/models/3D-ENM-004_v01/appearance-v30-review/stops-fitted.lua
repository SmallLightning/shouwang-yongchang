local D=require("Dora")
local V, director = D.Vec3, D.Director
local scene=director.entry.scene
local dir=D.Path(D.Content.assetPath,"SmokeAssets","enm004-transition-v30-fitted")
D.App.devMode=false
D.App.winSize=D.Size(720,576)
director.clearColor=D.Color(0xffeae3d7)
local camera=D.Camera3D()
director:pushCamera(camera)
camera:lookAt(V(3.40,1.00,.47),V(0,.49,0))
D.View.fieldOfView=27
local light=D.DirectionalLight3D()
light.color,light.intensity=D.Color3(0xfffff2),.92
light.angleX,light.angleY,light.castShadow=-47,29,false
scene:addChild(light)
scene:addChild(assert(D.Model3D(D.Path(dir,"ground.glb"))))
local m=assert(D.Model3D(D.Path(dir,"character.glb")))
local factor=16/33.585
m.scale=V(factor,factor,factor)
m.angleY=180
scene:addChild(m)
local names={"Hips","FootL","FootR","SkirtL","SkirtR","HandR"}
local probes={}
for _,id in ipairs(names) do
    local probe=D.Node3D()
    assert(m:attachToNode(id,probe),"missing probe "..id)
    probes[id]=probe
end
print(string.format("[SWITCH] BOOT Dora=%s modelScale=%.9f clipCount=%d",
    D.App.version,factor,m.animationCount))
for i=0,m.animationCount-1 do print("[SWITCH] CLIP "..m:getAnimationName(i)) end
for _, name in ipairs({"Walk_Stop_A_DRAFT","Walk_Stop_B_DRAFT"}) do
    print(string.format("[SWITCH] STOP_LOOKUP %s %.6f",name,m:play(name,false)))
end

local jobs={
    {id="BRIDGE_A", from="Walk", to="Walk_Stop_A_DRAFT", threshold=.275,request=.15,loop=true,toLoop=false,mid=true},
    {id="BRIDGE_B", from="Walk", to="Walk_Stop_B_DRAFT", threshold=.775,request=.73,loop=true,toLoop=false,mid=true},
    {id="END_A", from="Walk_Stop_A_DRAFT", to="Idle", finish=true,loop=false},
    {id="END_B", from="Walk_Stop_B_DRAFT", to="Idle", finish=true,loop=false},
}
local function log(j,step)
    local fields={}
    for _,id in ipairs(names) do
        local p=probes[id]:convertToWorldSpace(V(0,0,0))
        fields[#fields+1]=string.format("%s:%.8f,%.8f,%.8f",id,p.x,p.y,p.z)
    end
    print(string.format("[SWITCH] SAMPLE %s %s %.6f %s",j.id,step,m.elapsed,table.concat(fields," ")))
end
local number,phase,ticks=1,"prepare",0
local function capture(j,label,done)
    phase="waiting_capture"
    local file=j.id.."_"..label..".png"
    assert(director:captureGameAsync(D.Path(dir,"frames",file),function(ok,when,size)
        assert(ok)
        print(string.format("[SWITCH] FRAME %s %.6f %dx%d",file,m.elapsed,size.width,size.height))
        phase=done
    end))
end
assert(director:beginGameCapture())
director.entry:schedule(function()
    if number>#jobs then
        director:endGameCapture()
        print("[SWITCH] DONE jobs="..#jobs)
        D.App:shutdown()
        return true
    end
    local j=jobs[number]
    if phase=="prepare" then
        m:stop()
        assert(m:play(j.from,j.loop)>0)
        phase="approach"
    elseif phase=="approach" then
        if (j.finish and not m.playing) or (not j.finish and m.elapsed>=j.threshold) then
            if m.playing then m:pause() end
            log(j,"PRE")
            capture(j,"PRE","switch")
        end
    elseif phase=="switch" then
        print(string.format("[SWITCH] HANDOFF %s %s %s %.6f %.6f",j.id,j.from,j.to,m.elapsed,j.request or -1))
        assert(m:play(j.to,j.toLoop~=false)>0)
        if m.paused then m:resume() end
        log(j,"IMMEDIATE")
        ticks=0
        phase="post"
    elseif phase=="post" then
        ticks=ticks+1
        log(j,"AFTER_"..ticks)
        if ticks==1 then
            m:pause()
            capture(j,"POST","continue")
        elseif ticks>=7 then
            if j.mid then
                phase="middle"
            else
                number,phase=number+1,"prepare"
            end
        end
    elseif phase=="middle" then
        if m.elapsed>=.30 then
            m:pause()
            log(j,"MID")
            capture(j,"MID","next_job")
        end
    elseif phase=="next_job" then
        number,phase=number+1,"prepare"
    elseif phase=="continue" then
        m:resume()
        phase="post"
    end
    return false
end)
