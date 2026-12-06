local D=require("Dora")
local Q=require("CatalogSceneModels")
local Track=require("RiverTrack")
local V=D.Vec3
local M={}
local residents={
 {"3D-NPC-010","merchant",1.00,{{-3.6,.9},{3.7,-1.2},{.5,3.65}}},
 {"parts/NPC-011-elder-woman","pei",.92,{{-3.3,2.1},{3.2,1.65},{-2.9,2.8}}},
 {"3D-NPC-012","farmer",.70,{{-3.4,1.65},{2.7,2.8},{-2.2,3.75}}},
}
local function path(id) return "catalog_life/"..id..".glb" end

local function shoreline(x,z)
 local closest,bx,bz=math.huge,0,1
 for i=2,#Track do
  local a,b=Track[i-1],Track[i]
  local dx,dz=b[1]-a[1],b[2]-a[2]
  local length=dx*dx+dz*dz
  if length>0 then
   local t=math.max(0,math.min(1,((x-a[1])*dx+(z-a[2])*dz)/length))
   local d=(x-a[1]-dx*t)^2+(z-a[2]-dz*t)^2
   if d<closest then closest,bx,bz=d,dx/length^.5,dz/length^.5 end
  end
 end
 return closest,bx,bz
end

local function findBerth(map,width,length)
 local anchor=require("DockBerth").skiff
 for _,off in ipairs({{-6,-3},{-7,-3},{-7,0},{-9,0},{-9,-2},{-11,-2},{-9,4},{-12,4},{-12,0},{-11,-4}}) do
  local x,z=anchor[1]+off[1],anchor[3]+off[2]
  local _,dx,dz=shoreline(x,z)
  local safe=true
  for _,u in ipairs({-length*.5,0,length*.5}) do for _,r in ipairs({-width*.5,0,width*.5}) do
   local ax,az=x+dx*u+dz*r,z+dz*u-dx*r
   local clear=shoreline(ax,az)
   safe=safe and clear>1.7^2 and map:waterAt(ax,az)
  end end
  if safe then return x,z,math.deg(math.atan(dx,dz)) end
 end
end

local function boat(scene,parent,map)
 local id="3D-TRN-002"
 local n=Q.read(path(id))
 if not n then return end
 local low,hi=n:getLocalBoundsMin(),n:getLocalBoundsMax()
 local scale=.88
 local x,z,yaw=findBerth(map,(hi.x-low.x)*scale,(hi.z-low.z)*scale)
 if not x then n.visible=false;n:cleanup();return end
 local heading=math.rad(yaw)
 local cx,cz=scale*(low.x+hi.x)*.5,scale*(low.z+hi.z)*.5
 n.scale=V(scale,scale,scale);n.angleY=yaw
 n.position=V(x-cx*math.cos(heading)-cz*math.sin(heading),-.155-scale*low.y,
              z+cx*math.sin(heading)-cz*math.cos(heading))
 parent:addChild(n)
 scene.boat={node=n,id=id,x=x,z=z,scale=scale}
end

local function dwelling(parent,g,spec)
 local id,target,height,spots=table.unpack(spec)
 local point=g:target(target).point
 for _,p in ipairs(spots) do
  local x,z=point[1]+p[1],point[2]+p[2]
  local foot=g.map:elevation(x,z)
  if g.map:clear(x,z,foot) and not g.map:waterAt(x,z) then
   local n=Q.read(path(id))
   if not n then return end
   local low,hi=n:getLocalBoundsMin(),n:getLocalBoundsMax()
   local scale=height/math.max(.001,hi.y-low.y)
   n.position=V(x,foot-low.y*scale,z)
   n.angleY=math.deg(math.atan(point[1]-x,point[2]-z))+180
   n.scale=V(scale,scale,scale);parent:addChild(n)
   local idle=n:play("Idle",true)>0
   return {node=n,id=id,x=x,z=z,scale=scale,foot=foot,idle=idle}
  end
 end
end

function M.new(parent,g)
 local scene={residents={}}
 boat(scene,parent,g.map)
 for _,spec in ipairs(residents) do
  local actor=dwelling(parent,g,spec)
  if actor then scene.residents[#scene.residents+1]=actor end
 end
 return scene
end

function M.update(scene,eye,visible)
 for _,actor in ipairs(scene.residents) do
  local show=visible and (eye.x-actor.x)^2+(eye.z-actor.z)^2+eye.y^2<19^2
  if actor.node.visible~=show then
   actor.node.visible=show
   if actor.idle then actor.node.speed=show and 1 or 0 end
  end
 end
end

return M
