local D=require("Dora")
local M={}
local arch=D.Content:exist("catalog_arch/bindings.lua") and require("catalog_arch.bindings") or {}
local life=D.Content:exist("catalog_life/bindings.lua") and require("catalog_life.bindings") or {}
local visual={
 ["folding-screen"]="catalog_arch/parts/DET-009-panel.glb",
 ["B-SHELF"]="catalog_arch/3D-FUR-006.glb",
 ["worksite-scaffold"]="catalog_arch/parts/FRT-008-frame.glb",
 ["water-jar"]={"3D-DAY-002"},
 ["A-JAR"]={"3D-DAY-002"},
 ["basket"]={"3D-DAY-003",.46},
 ["A-BASKET"]={"3D-DAY-003",.46},
 ["sack"]={"3D-DAY-006",.44},
 ["E-SACK"]={"3D-DAY-006",.44},
 ["well"]={"parts/LIF-003-masonry",.53},
 ["anvil"]={"3D-TOL-004"},
 ["cart-frame"]={"3D-TRN-007",.46,90},
 ["canopy-tree"]={"3D-VEG-002"},
 ["willow-tree"]={"3D-VEG-001"},
 ["shrub"]={"3D-VEG-006",.45},
 ["D-SHRUB"]={"3D-VEG-006",.45},
 ["lotus"]={"3D-VEG-008"},
 ["yard-target"]={"3D-TOL-009",.50},
 ["folk-standard"]={"3D-CUL-004",.55,0,.24}
}

function M.isCatalog(path)
 return path and (path:find("^catalog_arch/") or path:find("^catalog_life/"))~=nil
end

local function renderPath(path)
 if path and path:sub(-4)==".glb" then
  local packed=path:sub(1,-5)..".render.glb"
  if D.Content:exist(packed) then return packed end
 end
 return path
end

function M.binding(id)
 local path=arch[id] or life[id]
 return path and D.Content:exist(path) and path or nil
end

local function read(path)
 if not path or not D.Content:exist(path) then return end
 local packed=renderPath(path)
 local ok,node=pcall(D.Model3D,packed)
 if packed~=path and (not ok or not node) then ok,node=pcall(D.Model3D,path) end
 if ok then return node end
end

M.read=read

function M.fit(old,spec)
 local entry=visual[spec.id]
 local path=type(entry)=="table" and ("catalog_life/"..entry[1]..".glb") or entry
 local minimum=type(entry)=="table" and entry[2] or .55
 local turn=type(entry)=="table" and entry[3] or 0
 local depth=type(entry)=="table" and entry[4] or nil
 local candidate=read(path)
 if not candidate then return old,spec end
 local low,high=old:getLocalBoundsMin(),old:getLocalBoundsMax()
 local min,max=candidate:getLocalBoundsMin(),candidate:getLocalBoundsMax()
 local w,h,d=high.x-low.x,high.y-low.y,high.z-low.z
 local cw,ch,cd=max.x-min.x,max.y-min.y,max.z-min.z
 local cx,cz=(min.x+max.x)*.5,(min.z+max.z)*.5
 if turn==90 then cw,cd=cd,cw;cx,cz=cz,-cx end
 d=math.max(d,depth or 0)
 if math.min(w,h,d,cw,ch,cd)<=.001 then
  candidate.visible=false;candidate:cleanup();return old,spec
 end
 local ratio=math.min(w/cw,h/ch,d/cd)
 if math.min(cw*ratio/w,ch*ratio/h,cd*ratio/d)<minimum then
  candidate.visible=false;candidate:cleanup();return old,spec
 end
 local scale=spec.scale
 local dx=scale*((low.x+high.x)*.5-cx*ratio)
 local dz=scale*((low.z+high.z)*.5-cz*ratio)
 local x,y,z=table.unpack(spec.pos)
 local yaw=math.rad(spec.yaw)
 local fitted={}
 for key,value in pairs(spec) do fitted[key]=value end
 fitted.path=path
 fitted.scale=scale*ratio
 fitted.yaw=spec.yaw+turn
 fitted.pos={x+dx*math.cos(yaw)+dz*math.sin(yaw),y+scale*(low.y-ratio*min.y),z-dx*math.sin(yaw)+dz*math.cos(yaw)}
 -- SceneCollision continues to receive the original survey and collision frame.
 fitted.collisionSpec=spec
 old.visible=false;old:cleanup()
 return candidate,fitted
end

return M
