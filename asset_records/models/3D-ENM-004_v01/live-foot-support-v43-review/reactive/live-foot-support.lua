local Support={}
Support.__index=Support

local function clamp(x,a,b)
    return math.max(a,math.min(b,x))
end

function Support.new(D,world,profiles,static,predictive)
    return setmetatable({D=D,V=D.Vec3,world=world,profiles=profiles,static=static,predictive=predictive,lift=0},Support)
end

function Support:probe(origin,heading,clip,phase,loop,step_time,speed,normal,grounded)
    local profile=assert(self.profiles[clip], "Missing live foot profile for "..clip)
    local duration=profile.duration
    local local_phase=phase+step_time
    if loop then local_phase=local_phase%duration else local_phase=math.min(local_phase,duration) end
    local frame=local_phase/duration*profile.steps
    local floor=math.min(profile.steps-1,math.floor(frame))
    local a,b=profile.rows[floor+1],profile.rows[floor+2]
    local fraction=frame-floor
    local s,c=math.sin(math.rad(heading)),math.cos(math.rad(heading))
    local travel=step_time*speed
    local ox,oz=origin.x+travel*s,origin.z+travel*c
    local oy=origin.y
    if grounded and normal.y>.70 then
        oy=oy-travel*(normal.x*s+normal.z*c)/normal.y
    end
    local lowest=math.huge
    local slope=false
    for j=1,#a,3 do
        local x=a[j]+(b[j]-a[j])*fraction
        local y=a[j+1]+(b[j+1]-a[j+1])*fraction+oy
        local z=a[j+2]+(b[j+2]-a[j+2])*fraction
        local wx,wz=ox-c*x-s*z,oz+s*x-c*z
        self.world:raycast(self.V(wx,y+.19,wz),self.V(wx,y-.26,wz),function(body,hit,up)
            if not self.static[body] then return false end
            local gap=y-hit.y
            if up.y>.70 and gap>=-.10 then
                lowest=math.min(lowest,gap)
                if up.y<.995 and gap<.115 then slope=true end
            end
            return true
        end)
    end
    return lowest,slope
end

function Support:tick(dt,origin,heading,clip,phase,loop,speed,normal,grounded)
    if not grounded then
        self.lift=0
        return 0,0,false,false,0,0
    end
    local started=self.D.App.runningTime
    local gap,near=self:probe(origin,heading,clip,phase,loop,0,speed,normal,grounded)
    local forecast,predicted=gap,near
    if self.predictive and speed>.04 then
        for _,t in ipairs({.025,.05,.075}) do
            local value,slope=self:probe(origin,heading,clip,phase,loop,t,speed,normal,grounded)
            if slope then
                predicted=true
                forecast=math.min(forecast,value)
            end
        end
    end
    local target=0
    if (near or predicted) and gap<math.huge then
        local floor=math.max(0,-gap)
        local ceiling=math.max(floor,.007-gap)
        target=math.min(.075,clamp(-forecast,floor,ceiling))
    end
    self.lift=self.lift+clamp(target-self.lift,-.68*dt,.70*dt)
    return self.lift,target,near,predicted,gap<math.huge and gap or 0,self.D.App.runningTime-started
end

return Support



