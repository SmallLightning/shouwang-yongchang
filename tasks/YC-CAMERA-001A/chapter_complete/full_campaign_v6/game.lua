local D=require("Dora")
local V=D.Vec3
local C=require("registry_data")
local Stops=require("Rendezvous")
local Paths=require("paths")
local Story=require("story")
local Map=require("village_model")
local Game={};Game.__index=Game
local function dist(x,z,a,b)return math.sqrt((x-a)^2+(z-b)^2)end
function Game.new(log,savePath)
    local self=setmetatable({root=D.Node3D(),log=log,savePath=savePath,story=Story.new(),doors={},windows={},vx=0,vz=0,angle=0,ticks=0,motion={speed=0,intent=false,pivot=false}},Game)
    D.View.nearPlaneDistance=.04;D.View.farPlaneDistance=1100;D.Director.clearColor=D.Color(0xffd9d5bf)
    D.Director.entry:addChild(self.root)
    self.map=Map.new(require("village_data"),{radius=.27,height=1,speed=2.45,stepHeight=.19})
    self.cam=require("camera").new();self.registry=require("CampaignRegistry").new(self.root,log)
    self.native=require("native_collision").new(self.root,self.registry);log("native static collision bodies="..self.native.count)
    self.cam.commandZoom=55
    local light=D.DirectionalLight3D();self.daylight=light;light.angles=V(-55,-32,0);light.intensity=1.6;light.castShadow=false;self.root:addChild(light)
    self.map.waterStride=true
    local map=self.map;local baseClear=map.clear
    function map.clear(m,x,z)
        if not baseClear(m,x,z) then return false end
        local cargo=self.registry.items["cargo-crate"].spec.position
        local function rect(u,v,x0,z0,x1,z1)
            local dx=math.max(x0-u,0,u-x1);local dz=math.max(z0-v,0,v-z1);return dx*dx+dz*dz<.27^2
        end
        if rect(x,z,cargo[1]-.31,cargo[3]-.22,cargo[1]+.31,cargo[3]+.22) then return false end
        for _,b in ipairs(m.buildings) do
            if math.abs(x-b.x)<=b.width+b.depth and math.abs(z-b.y)<=b.width+b.depth then
                local ground=m:elevation(x,z)
                if not self.native:headroom(x,ground,z,1) then return false end
                break
            end
        end
        for _,b in ipairs(m.buildings) do
            if self.registry.items[b.id.."_door"] and math.abs(x-b.x)<8 and math.abs(z-b.y)<8 then
                local u,v=m:localPoint(b,x,z);local hw=b.doorWidth/2;local front=b.depth/2
                if self.doors[b.id] then
                    if rect(u,v,-hw-.027,front-b.doorWidth,-hw+.027,front) then return false end
                elseif rect(u,v,-hw,front-.027,hw,front+.027) then return false end
            end
        end
        return true
    end
    self.encounterView=require("encounter_view").new(self.root)
    self.marker=D.Model3D("models/marker.glb");self.root:addChild(self.marker)
    self.hands=D.Node3D();self.root:addChild(self.hands);self.pitchRig=D.Node3D();self.hands:addChild(self.pitchRig)
    for _,k in ipairs({"support_hand_v2","blade_hand_v2"}) do self.pitchRig:addChild(assert(D.Model3D("models/"..k..".glb"))) end
    self.pitchRig.scale=V(.35,.35,.35)
    self:tick(0,0,0)
    return self
end
local function openIds(state)
    local ids={};for id,opened in pairs(state) do if opened then ids[#ids+1]=id end end
    table.sort(ids);return table.concat(ids,",")
end
function Game:setOpenParts(doors,windows)
    for id in pairs(self.doors) do if not doors[id] then self.native:setDoor(id,false) end end
    for id in pairs(doors) do self.native:setDoor(id,true) end
    self.doors,self.windows=doors,windows
end
function Game:save()
    if self.story.name=="" or self.story.reviewPending then return end
    if self.savePath:match("campaign%-v5%-slot%d%.sav$") then require("Estate").state(self.story).savedat=os.time() end
    local txt=self.story:encode(self.map.x,self.map.y).."\nCH1OPEN1|"..openIds(self.doors).."|"..openIds(self.windows)
    assert(D.Content:save(self.savePath,txt),"checkpoint")
end
function Game:restore()
    if not D.Content:exist(self.savePath) then return false end
    local raw=D.Content:load(self.savePath) or ""
    local line,extra=raw:match("^([^\n]*)\n?(.*)$")
    local s,x,z=Story.decode(line);if not s then return false end
    local doors,windows={},{}
    if extra~="" then
        local ds,ws=extra:match("^CH1OPEN1|([^|]*)|([^|]*)$")
        if not ds then return false end
        for id in ds:gmatch("[^,]+") do if not self.registry.items[id.."_door"] then return false end;doors[id]=true end
        for id in ws:gmatch("[^,]+") do if not self.registry.items[id.."_window"] then return false end;windows[id]=true end
    end
    local prevD,prevW=self.doors,self.windows;self:setOpenParts(doors,windows)
    local previous=self.story;self.story=s
    if not self.map:clear(x,z) then self.story=previous;self:setOpenParts(prevD,prevW);return false end
    self.story=s;self.map.x,self.map.y,self.map.z=x,z,self.map:elevation(x,z);self.route=nil
    self.vx,self.vz=0,0
    return true
end
function Game:restart()
    for id in pairs(self.doors) do self.native:setDoor(id,false) end
    self.story=Story.new();self.doors={};self.windows={};self.route=nil;self.vx,self.vz=0,0
    self.map.x,self.map.y=table.unpack(C.spawn);self.map.z=self.map:elevation(self.map.x,self.map.y)
    self.cam:switch("Explore",self:foot());D.Content:save(self.savePath,"")
end
function Game:foot() return V(self.map.x,self.map.z+(self.footOffset or 0),self.map.y) end
function Game:target(id)
 local host=self.chapterHost
 if id=="boat" and host then
  local a=host.h.s.actors.boatman;return {name=C.targets.boat.name,point={a.x,a.z}}
 end
 if self.story.step>=15 then
  local p=C.targets[id]
  if id=="uncle" and (self.story.step==19 or self.story.step==20 or self.story.step==21 or self.story.step==30) then
   return {name=p.name,point=C.targets.pei.point}
  end
  return p
 end
 return Stops.target(self.story.step,id)
end
function Game:nearest()
    local key,best=nil,math.huge
    local fallen=require("CampaignBook").wangFallen(self.story)
    for id in pairs(C.targets) do
        if not (fallen and (id=="pei" or id=="de")) then
            local p=self:target(id).point;local d=dist(self.map.x,self.map.y,p[1],p[2])
            if d<best then key,best=id,d end
        end
    end
    return key,best
end
function Game:operate(feature)
    local m=self.map;local b=m:closest(m.x,m.y)
    if not b or not self.registry.items[b.id.."_"..feature] then return false end
    local ax,az=m:entry(b);if dist(m.x,m.y,ax,az)>2.4 then return false end
    local state=feature=="door" and self.doors or self.windows
    state[b.id]=not state[b.id]
    if feature=="door" then
        self.native:setDoor(b.id,state[b.id])
        if not m:clear(m.x,m.y) then state[b.id]=not state[b.id];self.native:setDoor(b.id,state[b.id]);return false end
    end
    return true
end
function Game:interact()
    local s=self.story
    if s.page=="交谈" then
        s:finishTalk()

        self:save();return true
    end
    local who,d=self:nearest()
    if s.page=="探索" and d<=1.65 and s:act(who) then self.route=nil;return true end
    return false
end
function Game:guide(destination)
    local node=Story.nodes[self.story.step];if not node or self.story.page~="探索" then return false end
    local id=destination or node[2]
    local m=self.map;local target=self:target(id).point
    local path=require("VillagePath")
    if id=="scout" and self.story.step==10 then
        local _,bridge=m:bridgeHeight(m.x,m.y)
        if bridge=="main_bridge" and dist(m.x,m.y,target[1],target[2])<1.15 then self.route=nil;return true end
        local points=path.bridgeContact(m,target)
        self.route=points and {points=points,i=1}
        return self.route~=nil
    end
    if dist(m.x,m.y,target[1],target[2])<1.15 then self.route=nil;return true end
    local stop=self.story.step<=14 and Stops.key(self.story.step,id)
    if self.story.step>=15 and id=="uncle" and target==C.targets.pei.point then id="pei" end
    local direct=path.walkingSegment
    if direct(m,m.x,m.y,target[1],target[2]) then self.route={points={target},i=1};return true end
    if stop then
        local authored=Stops.guide(m,stop)
        self.route=authored and path.walkingRoute(m,authored.points,authored.i) or path.walkingRoute(m,{target})
        return self.route~=nil
    end
    local best,cost
    for _,routes in pairs(Paths) do
        local path=routes[id] or {}
        if id=="boat" and self.story.step==1 then
            path={table.unpack(routes.spawn)}
            path[#path+1]=target
        elseif id=="boat" and #path>0 then
            path={table.unpack(path)};path[#path+1]=target
        end
        local remaining=0
        for i=#path,1,-1 do
            local a=path[i];if i<#path then remaining=remaining+dist(a[1],a[2],path[i+1][1],path[i+1][2]) end
            local d=dist(m.x,m.y,a[1],a[2])
            if d<14 and (not cost or d+remaining<cost) and direct(m,m.x,m.y,a[1],a[2]) then
                cost=d+remaining;best={points=path,i=i}
            end
        end
    end
    self.route=best and path.walkingRoute(m,best.points,best.i) or path.walkingRoute(m,{target})
    return self.route~=nil
end
function Game:tick(dt,dx,dz)
    local m,s=self.map,self.story;self.ticks=self.ticks+1
    if dx~=0 or dz~=0 then self.route=nil end
    if self.route then
        local r=self.route;local a=r.points[r.i];local distance=dist(m.x,m.y,a[1],a[2])
        local nextPoint=r.points[r.i+1]
        local bypass=nextPoint and distance<.83 and m.waypointOccupied and m:waypointOccupied(a[1],a[2])
            and require("VillagePath").walkingSegment(m,m.x,m.y,nextPoint[1],nextPoint[2])
        if bypass or distance<(nextPoint and .10 or 1.08) then r.i=r.i+1;if r.i>#r.points then self.route=nil end
        else dx,dz=(a[1]-m.x)/distance,(a[2]-m.y)/distance end
    end
    if s.page~="探索" and s.page~="演练" then dx,dz=0,0 end
    local mag=math.max(1,dist(dx,dz,0,0))
    local speedLimit=self.sprinting and not self.route and 5.0 or 2.45
    local ax,az=dx/mag*speedLimit-self.vx,dz/mag*speedLimit-self.vz
    local k=math.min(1,dt*(mag==1 and dx==0 and dz==0 and 16 or 12)/math.max(.000001,dist(ax,az,0,0)))
    self.vx,self.vz=self.vx+ax*k,self.vz+az*k
    local speed=dist(self.vx,self.vz,0,0);m.data.actor.speed=speed
    local beforeX,beforeZ=m.x,m.y
    if (self.dashTime or 0)>0 and s.page=="探索" then m:move(self.dashX*10.2,self.dashZ*10.2,dt) else m:move(self.vx,self.vz,dt) end
    local p=self:foot()
    local item=self.registry.items.player;local player=item.node
    local stepX,stepZ=m.x-beforeX,m.y-beforeZ
    local motion=self.motion
    motion.speed=dt>0 and dist(stepX,stepZ,0,0)/dt or 0
    motion.intent=dx~=0 or dz~=0
    motion.pivot=false
    if s.page=="探索" then
        local target
        if motion.speed>.06 then target=math.atan(stepX,stepZ)
        elseif motion.intent then target=math.atan(dx,dz) end
        if target then
            local difference=(target-self.angle+math.pi)%(2*math.pi)-math.pi
            motion.pivot=motion.intent and motion.speed<.16 and math.abs(difference)>=math.rad(30)
            self.angle=self.angle+difference*(1-math.exp(-18*dt))
        end
    elseif speed>.03 then
        local target=math.atan(self.vx,self.vz)
        self.angle=self.angle+((target-self.angle+math.pi)%(2*math.pi)-math.pi)*(1-math.exp(-12*dt))
    end
    player.position=V(p.x,p.y+item.lift,p.z);player.angleY=item.yaw+math.deg(self.angle)
    local clip=speed>.10 and "Walk" or "Grip"
    if self.clip~=clip and player.animationCount>0 then player:play(clip,clip=="Walk");if clip=="Grip" then player:pause() end;self.clip=clip end
    self.cam:update(dt,V(p.x,m.z,p.z));local cam=self.cam;local fp=cam.mode=="FirstPerson" and cam.t>.85
    player.visible=not fp;self.hands.visible=fp
    if fp then self.hands.position=cam.node.position;self.hands.angleY=180+math.deg(cam.pose[4]);self.pitchRig.angleX=math.deg(cam.pose[5]) end
    self.encounterView:update(s.battle,p.x,p.z)
    local target=Story.nodes[s.step]
    self.marker.visible=target~=nil and s.page=="探索" and not (self.uiState and self.uiState.roadText)
    if target then local a=self:target(target[2]).point;self.marker.position=V(a[1],1.27+.045*math.sin(self.ticks*.05),a[2]) end
    self.inside=nil
    for _,b in ipairs(m.buildings) do
        local u,v=m:localPoint(b,m.x,m.y)
        local inside=math.abs(u)<b.width/2 and math.abs(v)<b.depth/2
        if inside then self.inside=b.id end
        local cx,cz=m:localPoint(b,cam.node.position.x,cam.node.position.z)
        -- Follow ray against the projected footprint at several actual body heights.
        local hidden=inside
        if not hidden and math.abs(u)<b.width/2+5 and math.abs(v)<b.depth/2+5 then
            for i=1,18 do
                local ratio=i*.014
                local px,pz=u+(cx-u)*ratio,v+(cz-v)*ratio
                local y=p.y+.64+(cam.node.position.y-p.y-.64)*ratio
                if y<b.ridge and math.abs(px)<b.width/2 and math.abs(pz)<b.depth/2 then hidden=true;break end
            end
        end
        for _,role in ipairs({"roof","front","rear","left","right","door","window"}) do
            local part=self.registry.items[b.id.."_"..role]
            if part then
                local near=role=="roof" or (role=="front" or role=="door" or role=="window") and cz>0 or role=="rear" and cz<0 or role=="left" and cx<0 or role=="right" and cx>0
                local goal=hidden and near and (inside and .08 or .22) or 1
                local a=(part.alpha or 1)+(goal-(part.alpha or 1))*(1-math.exp(-dt*14))
                if math.abs(a-goal)<.005 then a=goal end
                part.node.visible=true
                if part.alpha~=a then local mat=part.node:getMaterial(0);mat.alphaMode=a<.999 and 2 or 0;mat.baseColor=D.Color((math.floor(a*255)<<24)|0xffffff);part.alpha=a end
                if role=="door" or role=="window" then
                    local opened=(role=="door" and self.doors or self.windows)[b.id]
                    part.node.angleY=part.spec.yaw+part.yaw+(opened and 90 or 0)
                end
            end
        end
    end
    local old=s.page;s:tick(dt);if old=="演练" and s.page~="演练" then self:save() end
end
function Game:close()
    D.Mouse.relativeMode=false;D.Director:removeCamera(self.cam.node);self.root:removeFromParent();self.native.world:removeFromParent()
end
return Game