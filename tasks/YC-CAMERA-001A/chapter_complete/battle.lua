-- Abstract three-zone encounter. Decisions affect local loss and rescue; shared by every camera.
local March=require("march")
local B={};B.__index=B
B.zones={"主陆路","侧翼","水岸"}
B.types={"弓队","枪队","刀盾队"}
function B.new(waves)
    local self=setmetatable({wave=1,waves=waves,phase="部署",orders=2,loss=0,aid=0,wounded=0,suppliesLost=0,rescued=0,selected=1,
        units={},clock=0,cooldown=0,pressure={0,0,0}},B)
    for i=1,4 do self.units[i]={kind=(i-1)%3+1,zone=i,count=6,morale=1,eta=0} end
    return self
end
function B:order(i,z)
    local u=self.units[i]
    if self.phase=="交战" or self.phase=="结束" or self.orders<=0 or not u or not self.zones[z] or u.zone==z or u.eta>0 or u.count<=0 then return false end
    u.to=z;u.path=March[u.zone][z];u.duration=u.path.length/2.45;u.eta=u.duration;self.orders=self.orders-1
    return true
end
function B:ordersAt(x,z,selectUnit,view)
    if selectUnit then
        local best=3.2^2
        for i,p in ipairs(view.squads) do
            local d=(p.x-x)^2+(p.z-z)^2
            if d<best then best=d;self.selected=i end
        end
    else
        for i=1,3 do local p=March[i][i].points[1]
            if (p[1]-x)^2+(p[2]-z)^2<16 then return self:order(self.selected,i) end
        end
    end
end
function B:start()
    if self.phase~="部署" and self.phase~="间歇" then return false end
    self.phase="交战";self.clock=0;self.lastContact={}
    for z=1,3 do self.pressure[z]=4+self.wave*1.4+((z+self.wave)%3)*1.3 end
    return true
end
function B:forecast()
    local z=(4-self.wave)%3+1
    return ({"主陆路集结","侧翼有动静","水岸有船影"})[z]
end
function B:threat()
    local k=1
    for i=2,3 do if self.pressure[i]>self.pressure[k] then k=i end end
    return k
end
function B:intent(zone)
    if self.phase~="交战" or self.cooldown>0 or self.pressure[zone]<=0 then return false end
    self.pressure[zone]=math.max(0,self.pressure[zone]-.8);self.cooldown=.8;self.aid=self.aid+1;return true
end
function B:tick(dt)
    if self.phase~="交战" then return end
    local before=math.floor(self.clock/3);self.clock=self.clock+dt
    self.cooldown=math.max(0,self.cooldown-dt)
    local force={0,0,0};local hits={0,0,0};self.lastContact=self.lastContact or {}
    for index,u in ipairs(self.units) do
        if u.eta>0 then
            u.eta=math.max(0,u.eta-dt);if u.eta==0 then u.zone=u.to end
        elseif u.zone<=3 then
            local rate=u.morale*(u.kind==((self.wave+u.zone)%3+1) and .25 or .18)
            force[u.zone]=force[u.zone]+u.count*rate
            -- Each living slot has a separate contact phase; preserve original rate per second.
            for soldier=1,u.count do
                local offset=(soldier-1)/6+(index-1)/24
                local contacts=math.floor(self.clock+offset)-math.floor(self.clock-dt+offset)
                if contacts>0 and self.pressure[u.zone]>0 then
                    hits[u.zone]=hits[u.zone]+contacts*rate
                    self.lastContact[index]={slot=soldier,zone=u.zone,time=self.clock}
                end
            end
        end
    end
    self.force=force
    local live=false
    for i=1,3 do
        self.pressure[i]=math.max(0,self.pressure[i]-hits[i])
        if self.pressure[i]>0 then
            live=true
            if math.floor(self.clock/3)>before then
                if force[i]<.2 then self.loss=self.loss+2;self.suppliesLost=self.suppliesLost+2
                else
                    for _,u in ipairs(self.units) do
                        if u.zone==i and u.eta==0 and u.count>0 then u.count=u.count-1;u.morale=math.max(.45,u.morale-.05);self.loss=self.loss+1;self.wounded=self.wounded+1;break end
                    end
                end
            end
        end
    end
    if not live or self.clock>=18 then
        for _,v in ipairs(self.pressure) do
            self.loss=self.loss+math.ceil(v);self.suppliesLost=self.suppliesLost+math.ceil(v)
            if v==0 then self.rescued=self.rescued+1 end
        end
        if self.wave>=self.waves then self.phase="结束"
        else self.wave=self.wave+1;self.phase="间歇";self.orders=2 end
    end
end
return B