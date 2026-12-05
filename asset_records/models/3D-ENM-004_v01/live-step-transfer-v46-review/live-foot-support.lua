local Support={}
Support.__index=Support

local function clamp(x,a,b)
    return math.max(a,math.min(b,x))
end

local function smoothstep(x)
    x=clamp(x,0,1)
    return x*x*(3-2*x)
end

function Support.new(D,world,profiles,static)
    return setmetatable({app=D.App,V=D.Vec3,world=world,profiles=profiles,static=static,
        lift=0,stepHold=0,airTime=0,airStart=0,wasGrounded=false},Support)
end

function Support:probe(origin,heading,clip,phase,loop,horizon,speed,vertical)
    local profile=assert(self.profiles[clip],"Missing live foot profile for "..clip)
    local localPhase=phase+horizon
    if loop then
        localPhase=localPhase%profile.duration
    else
        localPhase=math.min(localPhase,profile.duration)
    end
    local frame=localPhase/profile.duration*profile.steps
    local index=math.min(profile.steps-1,math.floor(frame))
    local a,b=profile.rows[index+1],profile.rows[index+2]
    local part=frame-index
    local s,c=math.sin(math.rad(heading)),math.cos(math.rad(heading))
    local travel=horizon*speed
    local ox,oy,oz=origin.x+travel*s,origin.y+vertical*horizon,origin.z+travel*c
    local lowest=math.huge
    local slope=false
    local lowLevel,highLevel=math.huge,-math.huge
    local lowBody,highBody
    for j=1,#a,3 do
        local x=a[j]+(b[j]-a[j])*part
        local y=a[j+1]+(b[j+1]-a[j+1])*part+oy
        local z=a[j+2]+(b[j+2]-a[j+2])*part
        local wx,wz=ox-c*x-s*z,oz+s*x-c*z
        self.world:raycast(self.V(wx,y+.19,wz),self.V(wx,y-.26,wz),function(body,hit,up)
            if not self.static[body] then return false end
            local gap=y-hit.y
            if up.y>.70 and gap>=-.10 then
                lowest=math.min(lowest,gap)
                if up.y<.995 and gap<.115 then slope=true end
                if up.y>=.995 and gap<=.17 then
                    if hit.y<lowLevel then lowLevel,lowBody=hit.y,body end
                    if hit.y>highLevel then highLevel,highBody=hit.y,body end
                end
            end
            return true
        end)
    end
    local difference=highLevel-lowLevel
    local step=lowBody~=highBody and difference>=.035 and difference<=.21
    return lowest,slope,step
end

function Support:tick(dt,origin,heading,clip,phase,loop,speed,grounded)
    local vertical=0
    if self.wasGrounded and self.previousY then
        vertical=clamp((origin.y-self.previousY)/math.max(dt,.001),-.8,.8)
    end
    self.previousY=origin.y
    if not grounded then
        if self.wasGrounded then
            self.airStart,self.airTime=self.lift,0
        else
            self.airTime=self.airTime+dt
        end
        self.wasGrounded=false
        self.lift=self.airStart*(1-smoothstep(self.airTime/.10))
        self.stepHold=0
        return self.lift,0,false,"AIR",0,0,0
    end
    self.wasGrounded=true
    local started=self.app.runningTime
    local gap,slope,step=self:probe(origin,heading,clip,phase,loop,0,speed,0)
    self.stepHold=step and .09 or math.max(0,self.stepHold-dt)
    local target,mode,rays=0,"LEVEL",78
    if gap<math.huge then
        if slope then
            target,mode=clamp(-gap,0,.075),"SLOPE"
        elseif self.stepHold>0 then
            target,mode=clamp(-gap,-.065,.065),"STEP"
            if speed>.05 and target<0 then
                for _,h in ipairs({1/60,2/60,3/60}) do
                    local ahead=self:probe(origin,heading,clip,phase,loop,h,speed,vertical)
                    if ahead<math.huge then target=math.max(target,math.min(0,-ahead-.7*h)) end
                    rays=rays+78
                end
            end
        end
    end
    local rise=mode=="STEP" and 1.0 or .70
    self.lift=self.lift+clamp(target-self.lift,-.68*dt,rise*dt)
    return self.lift,target,slope,mode,gap<math.huge and gap or 0,self.app.runningTime-started,rays
end

return Support


