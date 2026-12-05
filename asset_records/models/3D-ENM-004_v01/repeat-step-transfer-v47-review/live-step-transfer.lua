local Transfer={}
local rearmDistance = .06
local headingTolerance = 3
Transfer.__index=Transfer

local function circularError(a,b)
    return math.abs((a-b+.5)%1-.5)
end

function Transfer.new(D,world,static,source,step,profile,signal)
    local self=setmetatable({V=D.Vec3,world=world,static=static,source=source,step=step,
        profile=profile,signal=signal,active=false},Transfer)
    step.visible=false
    return self
end

function Transfer:readHeight(p,s,c,front,side)
    local x,z=p.x+s*front+c*side,p.z+c*front-s*side
    local y,body
    self.world:raycast(self.V(x,p.y+.17,z),self.V(x,p.y-.10,z),function(target,hit,normal)
        if not self.static[target] then return false end
        if normal.y>=.995 then y,body=hit.y,target end
        return true
    end)
    return y,body
end

function Transfer:locate(p,s,c)
    local low,a=self:readHeight(p,s,c,.24,0)
    local high,b=self:readHeight(p,s,c,.32,0)
    if not low or not high or a==b or math.abs(high-low-self.profile.stepHeight)>.015 then return end
    local lo,hi=.24,.32
    for _=1,6 do
        local mid=(lo+hi)*.5
        local h,body=self:readHeight(p,s,c,mid,0)
        if not h then return end
        if body==a then lo=mid
        elseif body==b then hi=mid
        else return end
    end
    local distance=(lo+hi)*.5
    for _,offset in ipairs({-.08,.08}) do
        local bottom,lower=self:readHeight(p,s,c,distance-.014,offset)
        local top,upper=self:readHeight(p,s,c,distance+.014,offset)
        if not bottom or not top or lower~=a or upper~=b
            or math.abs(bottom-low)>.004 or math.abs(top-high)>.004 then return end
    end
    return distance,high-low,a,b
end

function Transfer:reference(t)
    local rows=self.profile.rows
    local f=math.max(0,math.min(1,t/self.profile.duration))*(#rows-1)
    local i=math.min(#rows-1,math.floor(f)+1)
    local p=f-i+1
    return rows[i][2]+p*(rows[i+1][2]-rows[i][2]),
           rows[i][3]+p*(rows[i+1][3]-rows[i][3]),
           rows[i][4]+p*(rows[i+1][4]-rows[i][4])
end

function Transfer:finish(reason)
    self.signal(reason,self.step.elapsed,self.source.elapsed,0,0)
    self.active=false
    self.step:stop()
    self.step.visible=false
    self.source.visible=true
end

function Transfer:tick(p,heading,requested,state,clip,speed,grounded,dt)
    local phase=self.source.elapsed%1
    if self.attempt and not self.active and not self.armed then
        local dx,dz=p.x-self.attempt.position.x,p.z-self.attempt.position.z
        if dx*dx + dz*dz > rearmDistance*rearmDistance then
            self.attempt=nil
        end
    end
    if self.active then
        local t=self.step.elapsed
        if not grounded or requested==nil or state~="Walk" or clip~="Walk" then
            self:finish("INTERRUPT")
        else
            local localX,localY,localZ=self:reference(t)
            local dx,dz=p.x-self.origin.x,p.z-self.origin.z
            local x,z=dx*self.cosine-dz*self.sine,dx*self.sine+dz*self.cosine
            local horizontal=math.sqrt((x-localX)^2+(z-localZ)^2)
            local vertical=math.abs(p.y-self.origin.y-localY)
            if horizontal>.022 or vertical>.020 or math.abs((heading-self.heading+180)%360-180)>headingTolerance
                or circularError(phase,(self.profile.entryPhase+t)%1)>.004 then
                self.signal("PATH_ERROR",t,phase,horizontal,vertical)
                self:finish("DEVIATION")
            elseif t>=self.profile.duration-.000002 then
                self:finish("COMPLETE")
            end
        end
    elseif self.armed then
        self.armed=false
        local distance,height,lower,upper=self:locate(p,self.sine,self.cosine)
        if grounded and requested~=nil and state=="Walk" and clip=="Walk"
            and math.abs((heading-self.heading+180)%360-180)<=headingTolerance
            and lower==self.attempt.lower and upper==self.attempt.upper
            and self.step.elapsed<.004 and circularError(phase,self.profile.entryPhase)<.004
            and distance and math.abs(distance-self.profile.entryDistance)<.012 then
            self.origin=p
            self.step.position=self.V(0,0,0)
            self.active=true
            self.source.visible=false
            self.signal("BEGIN",self.step.elapsed,phase,distance,height)
        else
            self:finish("MISSED_SYNC")
        end
    elseif grounded and requested~=nil and state=="Walk" and clip=="Walk"
        and math.abs(speed-self.profile.entrySpeed)<.12 and circularError((phase+dt)%1,self.profile.entryPhase)<.004 then
        local s,c=math.sin(math.rad(heading)),math.cos(math.rad(heading))
        local nextP=self.V(p.x+s*speed*dt,p.y,p.z+c*speed*dt)
        local distance,height,lower,upper=self:locate(nextP,s,c)
        local sameAttempt=self.attempt and lower==self.attempt.lower and upper==self.attempt.upper
        if distance and not sameAttempt and math.abs(distance-self.profile.entryDistance)<.012 then
            self.heading,self.sine,self.cosine=heading,s,c
            self.step.angleY=180+heading
            self.step.position=self.V(0,-32,0)
            self.step.visible=true
            assert(math.abs(self.step:play(self.profile.clip,false)-self.profile.duration)<.00001)
            self.attempt={position=nextP,lower=lower,upper=upper}
            self.armed=true
            self.signal("ARM",self.step.elapsed,phase,distance,height)
        end
    end
    if self.active then
        return self.profile.clip,self.step.elapsed,0,1
    end
    return clip,self.source.elapsed,self.source.position.y,0
end

return Transfer


