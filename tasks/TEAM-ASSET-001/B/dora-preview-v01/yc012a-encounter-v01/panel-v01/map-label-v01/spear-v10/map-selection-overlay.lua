local D=require("Dora")
local UI=require("ImGui")
local windowFlags={"NoDecoration","NoInputs","NoNav","NoSavedSettings","NoMove","NoFocusOnAppearing","NoBringToFrontOnFocus"}
local M={}

function M.project(cam,pos)
    local _,_,_,yaw,pitch=table.unpack(cam.pose)
    local forward={math.sin(yaw)*math.cos(pitch),math.sin(pitch),math.cos(yaw)*math.cos(pitch)}
    local right={-math.cos(yaw),0,math.sin(yaw)}
    local up={right[2]*forward[3]-right[3]*forward[2],
              right[3]*forward[1]-right[1]*forward[3],
              right[1]*forward[2]-right[2]*forward[1]}
    local eye=cam.node.position
    local q={pos.x-eye.x,pos.y-eye.y,pos.z-eye.z}
    local function dot(a,b) return a[1]*b[1]+a[2]*b[2]+a[3]*b[3] end
    local size=D.View.size
    local depth=dot(q,forward)
    if depth<=0 then return nil end
    local f=size.height/(2*math.tan(math.rad(D.View.fieldOfView/2)))
    return size.width/2+f*dot(q,right)/depth,size.height/2-f*dot(q,up)/depth
end
local function intersects(a,b,gap)
    return a.x<b.x+b.w+gap and b.x<a.x+a.w+gap and a.y<b.y+b.h+gap and b.y<a.y+a.h+gap
end
local function clamp(x,lo,hi) return math.max(lo,math.min(x,hi)) end

function M.layout(game,mode,panel)
    local labels={}
    local b=game.story.battle
    if not b or game.cam.mode~="Command" or mode=="off" then return labels end
    local view,size=D.View.size,D.App.visualSize
    local order={b.selected}
    if mode=="all" then
        for i in ipairs(b.units) do if i~=b.selected then order[#order+1]=i end end
    end
    for _,i in ipairs(order) do
        local u=b.units[i]
        local squad=game.encounterView.squads[i]
        if u.count>0 and squad.visible then
            local p=squad.position
            local x,y=M.project(game.cam,D.Vec3(p.x,0,p.z))
            -- Projection is in render coordinates. ImGui windows use the logical visual size.
            if x then x,y=x*size.width/view.width,y*size.height/view.height end
            if x and x>=0 and x<size.width and y>=0 and y<size.height then
                local selected=i==b.selected
                local covered=panel and x>=panel.x and x<panel.x+panel.w and y>=panel.y and y<panel.y+panel.h
                if not covered or selected then
                    local text=b.types[u.kind]..i
                    local label={id=i,text=text,requested_x=x,requested_y=y,
                        selected=selected,kind=covered and "panel" or "anchor",w=112,h=29,side="above"}
                    local candidates={}
                    local function candidate(cx,cy,side)
                        candidates[#candidates+1]={
                            x=clamp(cx,5,size.width-label.w-5),
                            y=clamp(cy,5,size.height-label.h-5),side=side}
                    end
                    if covered then
                        label.text=label.text.." · 面板后"
                        label.w=192
                        candidate(panel.x+panel.w+9,y-14,"right")
                    else
                        candidate(x-label.w/2,y-38,"above")
                        candidate(x-label.w/2,y+7,"below")
                        candidate(x+10,y-14,"right")
                        candidate(x-label.w-10,y-14,"left")
                    end
                    for _,placement in ipairs(candidates) do
                        label.x,label.y,label.side=placement.x,placement.y,placement.side
                        local clear=not panel or not intersects(label,panel,2)
                        for _,other in ipairs(labels) do
                            if intersects(label,other,4) then clear=false end
                        end
                        if clear then labels[#labels+1]=label;break end
                    end
                end
            end
        end
    end
    return labels
end

function M.draw(labels)
    for _,label in ipairs(labels) do
        UI.SetNextWindowPos(D.Vec2(label.x,label.y),"Always",D.Vec2(0,0))
        UI.SetNextWindowSize(D.Vec2(label.w,label.h),"Always")
        local color=label.selected and D.Color(0xffffca72) or D.Color(0xfff5f1e7)
        UI.PushStyleColor("WindowBg",D.Color(0xed282522),function()
            UI.PushStyleVar("WindowRounding",5,function()
                UI.PushStyleVar("WindowPadding",D.Vec2(7,4),function()
                    UI.Begin("##probeSquad"..label.id,windowFlags,function()
                        local arrows={above="↓ ",below="↑ ",right="← ",left="→ "}
                        local prefix=label.kind=="panel" and "" or arrows[label.side]
                        local suffix=label.selected and " ◀" or ""
                        UI.TextColored(color,prefix..label.text..suffix)
                    end)
                end)
            end)
        end)
    end
end
return M
