local Controller = {}
Controller.__index = Controller

local exits = {
    {time = 17 / 60, name = "Walk_Stop_A_DRAFT"},
    {time = 47 / 60, name = "Walk_Stop_B_DRAFT"},
}
local joinTolerance = .0007
local aborts = {
    {time = .18, name = "Start_Abort_Early_DRAFT"},
    {time = .40, name = "Start_Abort_Mid_DRAFT"},
    {time = .64, name = "Start_Abort_Late_DRAFT"},
}

local function startExit(elapsed)
    for _, exit in ipairs(aborts) do
        if elapsed <= exit.time + joinTolerance then return exit end
    end
    return aborts[#aborts]
end

local function speedForJoin(remaining, dt)
    return math.min(1, remaining / math.max(.024, dt * 1.4))
end

local function nextExit(elapsed)
    local phase = elapsed % 1
    local function untilExit(exit)
        local difference=exit.time-phase
        -- A source pose just past the cut is still within the splice tolerance.
        if math.abs(difference)<=joinTolerance then return difference end
        return difference%1
    end
    local first,second=untilExit(exits[1]),untilExit(exits[2])
    local index = first <= second and 1 or 2
    return exits[index], elapsed + math.min(first, second)
end

function Controller.new(model, tune, resumes, origin, place, event)
    local self = setmetatable({
        model = model, tune = tune, resumes=resumes, origin = origin, position = origin, anchor = origin,
        place = place, emit = event, wantsWalk = false, clock = 0,
    }, Controller)
    self:setState("Idle", "Idle", true)
    return self
end

function Controller:setState(state, clip, loop, spliceError)
    self.anchor = self.position
    self.target, self.targetTime = nil, nil
    self.state, self.clip = state, clip
    self.model.speed = 1
    self.duration = self.model:play(clip, loop)
    assert(self.duration > 0, "Missing animation " .. clip)
    self.emit("STATE", self.clock, state, clip, self.position, spliceError or 0)
end

function Controller:setIntent(active, observedAt)
    if self.wantsWalk == active then return end
    self.wantsWalk = active
    self.emit("INPUT", observedAt, self.state, active and "PRESS" or "RELEASE", self.position, self.model.elapsed)
end

function Controller:walkDistance(elapsed)
    local cycles = math.floor(elapsed)
    local progress = (elapsed - cycles) * self.tune.steps
    local index = math.floor(progress)
    local table = self.tune.walk
    local before = table[index + 1]
    local after = table[math.min(self.tune.steps, index + 1) + 1]
    return table[#table] * cycles + before + (after - before) * (progress - index)
end

local function resumeDistance(profile, time)
    local table = profile.forward
    local x = math.min(1, time/profile.duration)*(#table-1)
    local key = math.floor(x)+1
    return table[key]+(table[math.min(key+1,#table)]-table[key])*(x%1)
end

local function recoveryExit(plan, t)
    for _,candidate in ipairs(plan.exits) do
        if t <= candidate.time + joinTolerance then return candidate end
    end
end

function Controller:updateResume(t, dt)
    if self.wantsWalk then
        if self.target then self.emit("CANCEL", self.clock, self.state, self.target.name, self.position, t) end
        self.target=nil
        self.model.speed=1
    else
        local at=math.min(t,self.resume.duration)
        local candidate=recoveryExit(self.resume,at)
        if candidate then
            if not self.target or candidate.name~=self.target.name then
                self.target=candidate
                self.emit("TARGET",self.clock,self.state,candidate.name,self.position,candidate.time)
            end
            local remaining=candidate.time-at
            if remaining<=joinTolerance then
                self:setState(candidate.state,candidate.name,false,-remaining)
                return
            end
            self.model.speed=speedForJoin(remaining,dt)
        end
    end
    if not self.model.playing then self:setState("Walk","Walk",true) end
end

function Controller:updateBraking(t, dt)
    local resume=self.resumes[self.clip]
    if self.wantsWalk and resume and t<=resume.time+joinTolerance then
        if not self.target then
            self.target=resume
            self.emit("TARGET",self.clock,self.state,resume.name,self.position,resume.time)
        end
        local remaining=resume.time-t
        if remaining<=joinTolerance then
            self.resume=resume
            self:setState("Resume",resume.name,false,-remaining)
            return
        end
        self.model.speed=speedForJoin(remaining,dt)
    else
        if self.target and not self.wantsWalk then
            self.emit("CANCEL",self.clock,self.state,self.target.name,self.position,t)
        end
        self.target=nil
        self.model.speed=1
    end
    if not self.model.playing then self:setState("Idle","Idle",true) end
end

function Controller:tick(dt)
    self.clock = self.clock + dt
    local t = self.model.elapsed
    if self.state == "Start" then
        local amount = math.min(1, t / self.tune.startDuration)
        self.position = self.anchor + self.tune.startDistance * amount ^ self.tune.startExponent
    elseif self.state == "Resume" then
        self.position = self.anchor + resumeDistance(self.resume,t)
    elseif self.state == "Walk" then
        self.position = self.anchor + self:walkDistance(t)
    end
    self.place(self.position)

    if self.state == "Idle" then
        if self.wantsWalk then self:setState("Start", "Walk_Start_DRAFT", false) end
    elseif self.state == "Start" then
        if self.wantsWalk then
            if self.target then
                self.emit("CANCEL", self.clock, self.state, self.target.name, self.position, t)
            end
            self.target = nil
            self.model.speed = 1
            if not self.model.playing then self:setState("Walk", "Walk", true) end
        else
            local poseTime = math.min(t, self.tune.startDuration)
            if not self.target or poseTime > self.target.time + joinTolerance then
                self.target = startExit(poseTime)
                self.emit("TARGET", self.clock, self.state, self.target.name, self.position, self.target.time)
            end
            local remaining = self.target.time - poseTime
            if remaining <= joinTolerance then
                self:setState("Abort", self.target.name, false, -remaining)
            else
                self.model.speed = speedForJoin(remaining, dt)
            end
        end
    elseif self.state == "Resume" then
        self:updateResume(t,dt)
    elseif self.state == "Stop" or self.state == "Abort" then
        self:updateBraking(t,dt)
    elseif self.wantsWalk then
        if self.target then self.emit("CANCEL", self.clock, self.state, self.target.name, self.position, t) end
        self.target, self.targetTime = nil, nil
        self.model.speed = 1
    else
        if self.target == nil or t - self.targetTime > joinTolerance then
            self.target, self.targetTime = nextExit(t)
            self.emit("TARGET", self.clock, self.state, self.target.name, self.position, self.targetTime)
        end
        local remaining = self.targetTime - t
        if remaining <= joinTolerance then
            self:setState("Stop", self.target.name, false, -remaining)
        else
            self.model.speed = speedForJoin(remaining, dt)
        end
    end
end

return Controller
