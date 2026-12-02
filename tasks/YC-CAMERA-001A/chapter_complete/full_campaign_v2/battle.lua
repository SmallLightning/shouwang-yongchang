local People=require("CombatPeople")
-- Abstract three-zone encounter. Decisions affect local loss and rescue; shared by every camera.
local March=require("march")
local B={};B.__index=B
B.zones={"主陆路","侧翼","水岸"}
B.types={"弓队","枪队","刀盾队"}
function B.new(waves,story)
    local self=setmetatable({wave=1,waves=waves,phase="部署",orders=2,loss=0,aid=0,wounded=0,suppliesLost=0,rescued=0,selected=1,
        units={},clock=0,cooldown=0,pressure={0,0,0}},B)
    for i=1,4 do self.units[i]={kind=(i-1)%3+1,zone=i,count=(story and (story.day>=8 and 12 or story.day>=6 and 10 or story.day>=4 and 8 or 6) or 6)+(story and story.estate and story.estate["train"..i] or 0),morale=1,eta=0} end
    People.init(self)
    return self
end
function B:order(i,z)
    local u=self.units[i]
    if self.phase=="交战" or self.phase=="结束" or self.orders<=0 or not u or not self.zones[z] or u.zone==z or u.eta>0 or u.count<=0 then return false end
    People.capture(self)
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
    People.start(self)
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
B.intent=People.aid
B.tick=People.tick
return B
