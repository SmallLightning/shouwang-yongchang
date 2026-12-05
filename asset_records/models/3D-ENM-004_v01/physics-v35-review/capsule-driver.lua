local Driver={}
Driver.__index=Driver

local function wrap(degrees)
    return (degrees+180)%360-180
end

function Driver.new(D, capsule, carrier, model, controller, signal)
    return setmetatable({V=D.Vec3, capsule=capsule, carrier=carrier, model=model,
        controller=controller, signal=signal, heading=0, previous=carrier.position,
        lastDistance=0, commandedX=0, commandedZ=1, commandedStep=0,
        holdFrames=0, blocked=false},Driver)
end

function Driver:setCommand(heading)
    if heading==nil or self.requested==nil or math.abs(wrap(heading-self.requested))>=15 then
        self.blocked=false
        self.holdFrames=0
    end
    self.requested=heading
end

function Driver:tick(dt)
    local position=self.carrier.position
    local along=(position.x-self.previous.x)*self.commandedX+(position.z-self.previous.z)*self.commandedZ
    self.previous=position
    if self.requested~=nil and self.commandedStep>.002 and along<=self.commandedStep*.10 then
        self.holdFrames=self.holdFrames+1
        if self.holdFrames>=6 and not self.blocked then
            self.blocked=true
            self.signal(self.controller.clock+dt,position,along)
        end
    else
        self.holdFrames=0
    end
    if self.requested~=nil then
        local turn=wrap(self.requested-self.heading)
        local bound=300*dt
        self.heading=self.heading+math.min(bound,math.max(-bound,turn))
    end
    self.model.angleY=180+self.heading
    self.controller:setIntent(self.requested~=nil and not self.blocked,self.controller.clock+dt)
    self.controller:tick(dt)
    local distance=self.controller.position
    local delta=math.max(0,distance-self.lastDistance)
    self.lastDistance=distance
    self.commandedStep=self.blocked and 0 or delta
    self.commandedX=math.sin(math.rad(self.heading))
    self.commandedZ=math.cos(math.rad(self.heading))
    local speed=self.commandedStep/math.max(dt,.001)
    self.capsule.desiredVelocity=self.V(self.commandedX*speed,0,self.commandedZ*speed)
    return position,along,speed
end

return Driver
