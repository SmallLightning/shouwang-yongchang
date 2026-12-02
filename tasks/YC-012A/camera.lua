local D=require("Dora")
local V=D.Vec3
local clamp=function(v,a,b)return math.max(a,math.min(b,v))end
local function blend(a,b,t)return a+(b-a)*t end
local function wrap(r)return (r+math.pi)%(2*math.pi)-math.pi end
local isoPitch=math.asin(1/math.sqrt(3))
local Camera={}
Camera.__index=Camera
function Camera.new()
    local self=setmetatable({mode="Explore",duration=.5,exploreFov=18,elevation=37,zoom=9,commandZoom=18,cx=0,cz=0,
        yaw=-3*math.pi/4,pitch=-.08,node=D.Camera3D("YC-012A"),t=1},Camera)
    D.Director:pushCamera(self.node)
    return self
end
function Camera:switch(mode,player)
    if mode==self.mode then return end
    self.start=self.pose
    self.mode,self.t=mode,0
    if mode=="Command" then self.cx,self.cz=player.x,player.z end
    D.Mouse.relativeMode=mode=="FirstPerson"
end
function Camera:input(dx,dy,wheel,dt)
    if self.mode=="FirstPerson" then
        self.yaw=wrap(self.yaw-dx*.0025)
        self.pitch=clamp(self.pitch-dy*.0025,-1.36,1.36)
    elseif self.mode=="Command" then
        local n=math.max(1,math.sqrt(dx*dx+dy*dy))
        self.cx=clamp(self.cx+dx/n*24*dt,0,170.35519)
        self.cz=clamp(self.cz+dy/n*24*dt,0,111.61202)
        self.commandZoom=clamp(self.commandZoom*math.exp(-wheel*.12),8,210)
    else
        self.zoom=clamp(self.zoom*math.exp(-wheel*.12),6,20)
    end
end
function Camera:update(dt,p)
    local yaw,pitch,distance,span,fx,fy,fz
    if self.mode=="FirstPerson" then
        yaw,pitch=self.yaw,self.pitch
        distance=.65;span=2*distance*math.tan(math.rad(62)/2)
        fx=p.x+distance*math.sin(yaw)*math.cos(pitch)
        fy=p.y+.84+distance*math.sin(pitch)
        fz=p.z+distance*math.cos(yaw)*math.cos(pitch)
    else
        yaw,pitch=-3*math.pi/4,self.mode=="Explore" and -math.rad(self.elevation) or -isoPitch
        span=self.mode=="Explore" and self.zoom or self.commandZoom
        distance=span/(2*math.tan(math.rad(self.mode=="Explore" and self.exploreFov or 16)/2))
        fx,fy,fz=p.x,p.y+.4,p.z
        if self.mode=="Command" then fx,fy,fz=self.cx,0,self.cz end
    end
    local target={fx,fy,fz,yaw,pitch,distance,span}
    self.t=math.min(1,self.t+dt/self.duration)
    if self.t<1 and self.start then
        local k=self.t*self.t*(3-2*self.t)
        for i=1,7 do
            if i==4 then target[i]=self.start[i]+wrap(target[i]-self.start[i])*k
            elseif i>=6 then target[i]=math.exp(blend(math.log(self.start[i]),math.log(target[i]),k))
            else target[i]=blend(self.start[i],target[i],k) end
        end
    end
    self.pose=target
    fx,fy,fz,yaw,pitch,distance,span=table.unpack(target)
    local ex=fx-distance*math.sin(yaw)*math.cos(pitch)
    local ey=fy-distance*math.sin(pitch)
    local ez=fz-distance*math.cos(yaw)*math.cos(pitch)
    D.View.fieldOfView=math.deg(2*math.atan(span/(2*distance)))
    self.node:lookAt(V(ex,ey,ez),V(fx,fy,fz),V(0,1,0))
end
return Camera
