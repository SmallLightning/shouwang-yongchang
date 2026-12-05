local D=require("Dora")
local V=D.Vec3

local function mount(parent)
    local anchor=D.Node3D()
    local pitch=D.Node3D()
    local tip=D.Node3D()
    parent:addChild(anchor)
    anchor:addChild(pitch)
    pitch:addChild(tip)
    return {anchor=anchor,pitch=pitch,tip=tip}
end

local function pose(handle,rows,t,rate)
    local cursor=math.max(0,math.min(#rows-1,t*rate))
    local i=math.min(math.floor(cursor)+1,#rows-1)
    local part=cursor-(i-1)
    local a,b=rows[i],rows[i+1]
    local function blend(k) return a[k]+(b[k]-a[k])*part end
    local x,y,z,w=blend(4),blend(5),blend(6),blend(7)
    local norm=math.sqrt(x*x+y*y+z*z+w*w)
    x,y,z,w=x/norm,y/norm,z/norm,w/norm
    handle.anchor.position=V(blend(1),blend(2),blend(3))
    handle.anchor.angleY=math.deg(math.atan(2*(x*z+w*y),1-2*(x*x+y*y)))
    handle.pitch.angleX=math.deg(math.asin(math.max(-1,math.min(1,2*(w*x-y*z)))))
    handle.tip.angleZ=math.deg(math.atan(2*(x*y+w*z),1-2*(x*x+z*z)))
end

return function(actor,folder,data)
    local mounts={Chest=mount(actor),HandL=mount(actor)}
    local function own(file,parent)
        local part=assert(D.Model3D(D.Path(folder,file)),file)
        assert(part.materialCount>0,file)
        parent:addChild(part)
        return part
    end
    local bag=own("live-bag.glb",mounts.Chest.tip)
    local bow=own("live-c4.glb",mounts.HandL.tip)
    local arrows={}
    for i=1,5 do
        arrows[i]=own("live-arrow-"..i..".glb",mounts.Chest.tip)
    end
    local rig={actor=actor,bag=bag,mounts=mounts,bow=bow,arrows=arrows}
    function rig:setArrowPresent(i,present)
        assert(type(i)=="number" and i%1==0 and i>=1 and i<=#arrows,"invalid arrow slot")
        assert(type(present)=="boolean","arrow presence must be boolean")
        arrows[i].visible=present
    end
    function rig:setArrowMask(mask)
        assert(type(mask)=="number" and mask%1==0 and mask>=0 and mask<=31,"invalid arrow mask")
        for i=1,5 do self:setArrowPresent(i,mask & (1 << (i-1))~=0) end
    end
    function rig:arrowMask()
        local mask=0
        for i=1,5 do
            if arrows[i].visible then mask=mask | (1 << (i-1)) end
        end
        return mask
    end
    function rig:update(clip)
        local t=actor.elapsed
        for _,name in ipairs({"Chest","HandL"}) do
            pose(mounts[name],assert(data.bones[name][clip],clip),t,data.rate)
        end
        bow.visible=(clip=="Idle" or clip=="Walk")
        return t
    end
    return rig
end
