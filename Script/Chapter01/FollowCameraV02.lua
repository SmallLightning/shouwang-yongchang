-- Only the dock target changes. Integration, smoothing, zoom and clamping stay in YC-004C.
local Base=require("Script.Chapter01.FollowCamera")
local Follow={}

local INNER,OUTER,TOP_MARGIN,DETAIL_DOWN=39,114,13,32

local function clamp(value,lo,hi)
    return math.min(hi,math.max(lo,value))
end

function Follow.new(data,projection,options,occluders)
    local rig=Base.new(data,projection,options)
    local dockX,dockY=projection:gridToWorld(data.spawn[1],data.spawn[2])
    local upper=-math.huge
    for _,item in ipairs(occluders) do
        if item.id:match("^housing_n_%d+$") or item.id=="visual-prop-1" then
            local bound=item.upperShape:worldBounds(item.root.position)
            upper=math.max(upper,bound.maxY)
        end
    end
    assert(upper>-math.huge,"Missing dock skyline bounds")
    upper=upper+1.5

    function rig:target(x,y)
        local tx,ty,zoom=Base.target(self,x,y)
        if self.mode=="follow" then
            local dx,dy=x-dockX,y-dockY
            local h=clamp((OUTER-math.sqrt(dx*dx+dy*dy))/(OUTER-INNER),0,1)
            if h>0 then
                local aim=upper+(self.config.hud+TOP_MARGIN-self.height/2)/zoom
                ty=ty+math.max(0,aim-ty)*h*h*(3-2*h)
                tx,ty=self:clampPosition(tx,ty,zoom)
            end
        elseif self.mode=="detail" and self.site.id=="dock" then
            local c=self.config
            -- Frame the near quay; keep the player inside the original Detail safe band.
            local halfH=self.height/(2*zoom)
            ty=clamp(self.site.y-DETAIL_DOWN+c.footBelowCenter/zoom,
                y-halfH+c.detailSafeTop/zoom,y+halfH-c.detailSafeBottom/zoom)
            tx,ty=self:clampPosition(tx,ty,zoom)
        end
        return tx,ty,zoom
    end

    return rig
end

return Follow
