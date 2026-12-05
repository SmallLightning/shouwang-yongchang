local D=require("Dora")
local V,director=D.Vec3,D.Director
local scene=director.entry.scene
local folder=D.Path(D.Content.assetPath,"SmokeAssets","blockbench-v03-attach-b")
local expected=assert(load(D.Content:load(D.Path(folder,"computed-markers.lua")),"markers"))()
local function model(path)
  local item=assert(D.Model3D(D.Path(folder,path)),path)
  return item
end
local subject=model("native-worn.glb")
subject.angleY=180
scene:addChild(subject)
local labels={"Chest","HandL"}
local offsets={V(0,.22,-.28),V(0,-.07,-.18)}
local attached={}
local rendered={}
for i,k in ipairs(labels) do
    local marker=model(k.."-marker.glb")
    marker.position=offsets[i]
    assert(subject:hasNode(k) and subject:attachToNode(k,marker),k)
    attached[i]=marker
    local ref=model(k.."-marker.glb")
    scene:addChild(ref)
    rendered[i]=ref
end
director.clearColor=D.Color(0xffeee9df)
local camera=D.Camera3D()
director:pushCamera(camera)
D.View.fieldOfView=34
camera:lookAt(V(-.20,1.62,3.91),V(0,1.10,0))
local light=D.DirectionalLight3D()
light.color,light.intensity=D.Color3(0xfffff5),.95
light.angleX,light.angleY=-44,28
scene:addChild(light)
scene:addChild(model("ground.glb"))
local tests={{"Idle",.25},{"Walk",.49},{"CrossArms",.231}}
local variants={"NONE","ATTACHED","EXPECTED"}
local i,j,active,wait,busy=1,1,false,nil,false
assert(director:beginGameCapture())
print("[ATTACH] VERSION "..D.App.version)
director.entry:schedule(function()
    if busy then return false end
    local test=tests[i]
    if not test then
        director:endGameCapture()
        print("[ATTACH] DONE 9")
        D.App:shutdown()
        return true
    end
    local action,t=test[1],test[2]
    if not active then
        assert(math.abs(subject:play(action,true)-1)<1e-4)
        active="play"
        return false
    end
    if active=="play" then
        if subject.elapsed<t then return false end
        subject:pause()
        active="freeze"
    end
    local mode=variants[j]
    if wait==nil then
        local q=subject.elapsed
        local k=math.max(0,math.min(239,q*240))
        local ix=math.floor(k)+1
        local blend=k+1-ix
        local lo,hi=expected[action][ix],expected[action][ix+1]
        for index=1,2 do
            attached[index].visible=mode=="ATTACHED"
            local a=(index-1)*3+1
            local x=lo[a]+(hi[a]-lo[a])*blend
            local y=lo[a+1]+(hi[a+1]-lo[a+1])*blend
            local z=lo[a+2]+(hi[a+2]-lo[a+2])*blend
            rendered[index].position=subject:convertToWorldSpace(V(x,y,z))
            rendered[index].visible=mode=="EXPECTED"
        end
        print(string.format("[ATTACH] POSE %s %s %.9f",action,mode,q))
        wait=2
        return false
    elseif wait>0 then
        wait=wait-1
        return false
    end
    busy=true
    local name=action.."_"..mode
    assert(director:captureGameAsync(D.Path(folder,name..".png"),function(ok,time,size)
        assert(ok,name)
        print(string.format("[ATTACH] FRAME %s %.7f %dx%d",name,time,size.width,size.height))
        j=j+1
        if j>#variants then i=i+1;j=1;active=false end
        wait=nil
        busy=false
    end))
    return false
end)
