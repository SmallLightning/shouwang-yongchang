local D=require("Dora")
local Actors=require("APackActors")
local Grip=require("ProcessionGrip")
local Catalog=require("CatalogSceneModels")
local V=D.Vec3
local P={}
P.__index=P

local px,pz=69,71
local feastX,feastZ=73,78.5
local bodySegments=9
local dragonLength=bodySegments+2
local flagCount=4
local gripHeight=.285
local glyph={
 {-2.44,1.73},{-1.90,1.30},{-1.49,.84},{-1.06,.38},{-.62,-.09},{-.14,-.55},
 {.32,-.04},{.76,.48},{1.25,1.02},{1.81,1.53},{2.43,1.95},
}

local modelPaths={
 "stages/standard.glb","stages/dragonhead.glb","stages/dragon.glb",
 "stages/dragon-tail.glb","stages/dragon-link.glb","stages/table.glb","stages/feast-lantern.glb",
 Actors.paths.resident,Actors.paths.vendor,
}
local requesting=false

function P.prepareAssets()
 if requesting then return end
 local paths={}
 for _,path in ipairs(modelPaths) do
  if D.Cache:getLoadState(path)=="none" then paths[#paths+1]=path end
 end
 if #paths==0 then return end
 requesting=true
 D.thread(function()
  D.Cache:loadAsync(paths)
  requesting=false
 end)
end

function P.modelPending(path)
 local state=D.Cache:getLoadState(path)
 return state=="loading" or state=="none" and requesting
end

local function mesh(parent,name,beforeModel,x,z)
 local path="stages/"..name..".glb"
 if beforeModel then beforeModel(path) end
 local model=assert(D.Model3D(path),name)
 if name=="standard" then
  local fitted,spec=Catalog.fit(model,{id="folk-standard",path=path,pos={0,0,0},yaw=0,scale=1})
  if fitted~=model then
   local pivot=D.Node3D();parent:addChild(pivot);pivot:addChild(fitted)
   fitted.position=V(table.unpack(spec.pos));fitted.scale=V(spec.scale,spec.scale,spec.scale)
   fitted.angleY=spec.yaw
   return pivot,spec.path
  end
 end
 parent:addChild(model)
 model.position=V(x or 0,0,z or 0)
 return model,path
end

function P.new(root,map,beforeModel)
 local self=setmetatable({root=root,map=map,flags={},dragon={},links={},cast={},centres={},fixtures={}},P)
 self.feast=D.Node3D();root:addChild(self.feast)
 for i=1,flagCount+dragonLength do
  local id=i%2==0 and "vendor" or "resident"
  if beforeModel then beforeModel(Actors.paths[id]) end
  local actor=Actors.new(root,id)
  actor.model.speed=0
  self.cast[i]=actor
 end
 for i=1,flagCount do
  local node,path=mesh(root,"standard",beforeModel)
  self.flags[i]=node;self.flagPath=path
 end
 for i=1,dragonLength do
  self.dragon[i]=mesh(root,i==1 and "dragonhead" or i==dragonLength and "dragon-tail" or "dragon",beforeModel)
 end
 for i=1,bodySegments-1 do
  local yaw=D.Node3D();root:addChild(yaw)
  self.links[i]=mesh(yaw,"dragon-link",beforeModel)
 end
 for _,lamp in ipairs({{-2.28,-2.04,0},{-.78,-2.04,0},{.78,-3.15,180},{2.28,-3.15,180},
                         {-3.75,.54,90},{3.75,.54,-90}}) do
  local x,z=feastX+lamp[1],feastZ+lamp[2]
  local lantern=mesh(self.feast,"feast-lantern",beforeModel,x,z)
  lantern.angleY=lamp[3];self.fixtures[#self.fixtures+1]=lantern
 end
 -- The 3.20 H tabletop sections meet at a narrow 0.018 H seam.
 for _,dx in ipairs({-1.609,1.609}) do
  local x=feastX+dx
  local tableSection=mesh(self.feast,"table",beforeModel,x,feastZ)
  tableSection.angleY=dx<0 and 90 or -90
  self.fixtures[#self.fixtures+1]=tableSection
  if dx>0 then self.tableSection=tableSection end
 end
 local offering=Catalog.read("catalog_life/3D-CUL-005.glb")
 if offering then
  self.feast:addChild(offering);offering.scale=V(.52,.52,.52);self.offering=offering
 end
 self.feast.visible=false
 return self
end

function P:reset()
 for _,actor in ipairs(self.cast) do
  Actors.reset(actor)
  Actors.play(actor,"Idle",1,true)
 end
 for _,fixture in ipairs(self.fixtures) do fixture.y=self.map:elevation(fixture.x,fixture.z) end
 if self.offering then
  local tableTop=self.tableSection:getLocalBoundsMax().y+self.tableSection.y
  local bottom=self.offering:getLocalBoundsMin().y*.52
  self.offering.position=V(feastX+1.55,tableTop-bottom,feastZ)
 end
 self.phase=nil
end

local function smooth(t)
 t=math.max(0,math.min(1,t))
 return t*t*(3-2*t)
end

local function move(actor,map,x,z,dt,idle,reset)
 actor.root.position=V(x,map:elevation(x,z),z)
 if reset then Actors.reset(actor,x,z) end
 local dx,dz=Actors.locomotion(actor,dt,idle and "Idle" or nil)
 if dx then actor.root.angleY=math.deg(math.atan(dx,dz)) end
end

local function placeLink(model,a,b)
 local dx,dy,dz=b.x-a.x,b.y-a.y,b.z-a.z
 local horizontal=(dx*dx+dz*dz)^.5
 local span=(horizontal*horizontal+dy*dy)^.5
 model.parent.position=V((a.x+b.x)*.5,(a.y+b.y)*.5,(a.z+b.z)*.5)
 model.parent.angleY=math.deg(math.atan(dx,dz))
 model.scale=V(1,1,span)
 model.angleX=-math.deg(math.atan(dy,horizontal))
end

local function floorDistance(a,b)
 return ((a.x-b.x)^2+(a.z-b.z)^2)^.5
end

function P:update(t,phase,dt)
 local eating=phase==3
 if self.phase~=phase then
  self.feast.visible=eating
  for _,group in ipairs({self.flags,self.dragon,self.links}) do
   for _,model in ipairs(group) do model.visible=not eating end
  end
  for i,actor in ipairs(self.cast) do actor.root.visible=not eating or i<=12 end
 end
 if eating then
  for i=1,12 do
   local actor=self.cast[i]
   move(actor,self.map,feastX+((i-1)%6-2.5)*1.04,feastZ+(i>6 and 1.2 or -1.2),dt,true,self.phase~=phase)
   actor.root.angleY=i>6 and 180 or 0
  end
  self.phase=phase
  return {feastX+.8,6.65,feastZ+3.2,feastX,.7,feastZ}
 end

 local blend=smooth((t-7)/4)
 local scroll=.49*math.sin(math.min(t,8)*.75)
 for i=1,flagCount do
  local actor=self.cast[i]
  local x=px-1.26+(i-1)*.74+(1-blend)*scroll
  local z=pz-1.94+.18*math.sin(t*1.35-i*.28)*(1-blend)
  move(actor,self.map,x,z,dt,false,self.phase==nil)
  local grip=self.root:convertToNodeSpace(Grip.position(actor))
  local flag=self.flags[i]
  flag.position=V(grip.x,grip.y-.287,grip.z)
  flag.angleY=blend>=.98 and 30 or actor.root.angleY
 end
 for i=1,dragonLength do
  local actor=self.cast[i+flagCount]
  local offset=i-6
  local target=glyph[i]
  local x=px+(1-blend)*(offset*.51+scroll+.28)+blend*target[1]
  local z=pz+(1-blend)*(.58*math.sin(t*.97-offset*.50)+.275)+blend*target[2]
  move(actor,self.map,x,z,dt,false,self.phase==nil)
  local grip=self.root:convertToNodeSpace(Grip.position(actor))
  self.dragon[i].position=V(grip.x,grip.y-gripHeight,grip.z)
  self.centres[i]=V(grip.x,grip.y-gripHeight+1.184,grip.z)
 end
 for i,part in ipairs(self.dragon) do
  local ahead=self.centres[math.max(1,i-1)]
  local behind=self.centres[math.min(dragonLength,i+1)]
  local sign=i==dragonLength and -1 or 1
  part.angleY=math.deg(math.atan((ahead.x-behind.x)*sign,(ahead.z-behind.z)*sign))
  if i>1 and i<dragonLength then
   local centre=self.centres[i]
   -- Keep the rigid hoops clear in tight turns. The fabric between them stretches separately.
   part.scaleZ=math.min(1,.88*math.min(floorDistance(centre,ahead),floorDistance(centre,behind))/.492)
  end
 end
 -- The performers carry the end ornaments separately. Only the nine body
 -- lanterns are joined by the cloth sleeves, so they can bend into the stroke.
 for i,sleeve in ipairs(self.links) do placeLink(sleeve,self.centres[i+1],self.centres[i+2]) end
 self.phase=phase
 if phase==2 and t>9.2 then return {px+.12,8.3,pz+4.3,px,.79,pz+.22} end
 return {px+6-.1*t,3.3,pz+6.4,px,.94,pz}
end

return P
