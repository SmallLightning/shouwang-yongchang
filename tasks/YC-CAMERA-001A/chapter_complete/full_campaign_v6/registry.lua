local D=require("Dora")
local data=require("registry_data")
local R={};R.__index=R
local axes={"x","y","z"}
function R.new(root,log)
    local self=setmetatable({data=data,root=root,items={},log=log,count=0},R)
    local bindings=require("visual_bindings")
    for _,i in ipairs(data.instances) do
        self.items[i.id]={spec=i}
        local replacement=bindings[i.asset_id] and bindings[i.asset_id][i.variant]
        self:replace(i.id,replacement and replacement.path or data.variants[i.variant].candidate,replacement)
    end
    local configured=0
    for _,item in pairs(self.items) do if item.path==data.variants[item.spec.variant].gray then configured=configured+1 end end
    log(("registry: %d visuals, %d using locally generated gray assets; overrides by catalog ID and variant"):format(self.count,configured))
    return self
end
function R:replace(id,path,correction,fallback)
    local item=assert(self.items[id]);local i=item.spec;local v=data.variants[i.variant]
    local n,scale,lift,yaw
    if path then
        local ok,why=pcall(function()
            assert(D.Content:exist(path),"missing")
            local catalog=package.loaded.CatalogSceneModels
            if catalog and catalog.isCatalog(path) then n=catalog.read(path)
            else n=D.Model3D(path) end
            assert(n,"decode")
            local lo,hi=n:getLocalBoundsMin(),n:getLocalBoundsMax()
            scale,lift,yaw=1,0,0
            if id=="player" and path==v.candidate then
                scale,lift,yaw=v.candidateScale,v.candidateLift,v.candidateYaw
                assert(math.abs((hi.y-lo.y)*scale-1)<.015,"actor height")
            else
                correction=correction or {};scale=correction.scale or 1;lift=correction.lift or 0;yaw=correction.yaw or 0
                assert(scale>0 and scale<100 and yaw%90==0,"unsupported correction")
                local mins={math.huge,math.huge,math.huge};local maxs={-math.huge,-math.huge,-math.huge}
                local c,s=math.cos(math.rad(yaw)),math.sin(math.rad(yaw))
                for _,x in ipairs({lo.x,hi.x}) do for _,y in ipairs({lo.y,hi.y}) do for _,z in ipairs({lo.z,hi.z}) do
                    local p={(c*x+s*z)*scale,y*scale+lift,(-s*x+c*z)*scale}
                    for a=1,3 do mins[a]=math.min(mins[a],p[a]);maxs[a]=math.max(maxs[a],p[a]) end
                end end end
                local bounds=correction.visualBounds or v.bounds
                for a,k in ipairs(axes) do
                    local low,high=bounds[1][a],bounds[2][a]
                    local v6Roof=i.id:match("^market%-row%-0[1-3]_roof$")
                        and package.loaded.V6Scene~=nil
                    if v6Roof and k=="x" then low,high=-1.709,1.709 end
                    if v6Roof and k=="y" then low=low-.033 end
                    assert(math.abs(mins[a]-low)<.012 and math.abs(maxs[a]-high)<.012,"bounds or pivot "..k)
                end
            end
        end)
        if not ok then
            if n then
                n.visible=false
                if n.parent then n:removeFromParent() end
            end
            self.log("FALLBACK "..id.." "..path.." "..tostring(why))
            n=nil
        end
    end
    if not n and fallback then return self:replace(id,fallback.path,fallback) end
    if not n then n=assert(D.Model3D(v.gray),v.gray);path=v.gray;scale,lift,yaw=1,0,0 end
    if not item.node then self.count=self.count+1 end
    if self.beforeReplace then self.beforeReplace(id) end
    local old=item.node
    n.position=D.Vec3(i.position[1],i.position[2]+lift,i.position[3]);n.angleY=i.yaw+yaw;n.scale=D.Vec3(scale,scale,scale)
    self.root:addChild(n)
    if old then
        local p=old.position;n.position=D.Vec3(p.x,p.y-(item.lift or 0)+lift,p.z)
        n.visible=old.visible;n.angleY=old.angleY-(item.yaw or 0)+yaw;old:removeFromParent();item.alpha=nil
    end
    item.node,item.path,item.lift,item.yaw=n,path,lift,yaw
    return path
end
return R
