local D=require("Dora")
local E=require("Estate")
local Layout=require("HomeLayout")
local M={}
M.groups={{"桌椅",{1,2,6,10}},{"灯笼",{5,13}},{"屏风木箱",{4,3}},{"茶案书架",{8,7}},{"庭院景观",{9,11,12}}}
local function clamp(n,a,b)return math.max(a,math.min(n,b)) end
function M.save(c)
 local ok,saved=pcall(c.g.save,c.g)
 if ok and saved then return true end
 if not ok then c.g.log(tostring(saved)) end
 c.estateScene.message="保存失败，请重试"
 return false
end

function M.furn(c,action)
 local h=c.estateScene;local s=c.g.story;local e=E.state(s);local i=h.cell
 local function canPlace(cell,id,rot,state,source)
  local clear,message=h:placementClear(cell,id,rot,state or e,source)
  if clear then return true end
  h.message=message
  return false
 end
 local before={}
 for key,value in pairs(e) do before[key]=value end
 local function finish(undo)
  if not M.save(c) then
   for key in pairs(e) do e[key]=nil end
   for key,value in pairs(before) do e[key]=value end
   return false
  end
  h.undoState,h.undoStory=undo,undo and s
  h.moveFrom,h.message=nil,nil
  return true
 end
 if action=="undo" then
  if not h.undoState or h.undoStory~=s then return false end
  for cell=1,#h.cells do
   local id=h.undoState["cell"..cell]
   local rot=h.undoState["rot"..cell] or 0
   if id and (id~=e["cell"..cell] or rot~=(e["rot"..cell] or 0))
    and not canPlace(cell,id,rot,h.undoState) then return false end
  end
  for k in pairs(e) do if k:match("^cell%d") or k:match("^rot%d") or k:match("^furn%d") then e[k]=nil end end
  for k,v in pairs(h.undoState) do e[k]=v end
  return finish(nil)
 end
 if action=="recover" then if not E.act(s,"recover",i) then return false end
 elseif h.moveFrom then
  local old=h.moveFrom;if e["cell"..i] and i~=old then return false end
  local piece=e["cell"..old];if not piece then h.moveFrom=nil;return false end
  if not canPlace(i,piece,h.rot,e,old) then return false end
  e["cell"..old]=nil;e["rot"..old]=nil;e["cell"..i]=piece;e["rot"..i]=h.rot
 elseif e["cell"..i] then h.moveFrom=i;h.piece=e["cell"..i];h.rot=e["rot"..i] or 0;return true
 elseif not canPlace(i,h.piece,h.rot) or not E.act(s,"place",i,{id=h.piece,rot=h.rot}) then return false end
 local undo={}
 for key,value in pairs(before) do if key:match("^cell%d") or key:match("^rot%d") or key:match("^furn%d") then undo[key]=value end end
 return finish(undo)
end
function M.cook(c,action,i)
 local h=c.estateScene;local e=E.state(c.g.story);local order=h.cooking
 if action=="ingredients" then local r=E.recipes[i]
  if not r or e.order~=i or (e["food"..r[2]] or 0)<1 or (e.rank or 0)<(r[5] or 0) or r[4] and (e[r[4]] or 0)<1 then h.message="先备齐客人点的食材";return false end
  h.cooking={id=i,stage="fire",elapsed=0};h.message=nil;return true
 elseif order and action=="fire" and order.stage=="fire" then
  order.gold=math.abs(math.sin(order.elapsed*2.35))<=.24;order.stage="plate"
  if order.gold then
   local p=h.stove:convertToWorldSpace(D.Vec3(0,.81,.053))
   c.fx:play("cook_golden",p.x,p.y,p.z)
  end
  return true
 elseif order and action=="serve" and order.stage=="plate" then
  if not E.act(c.g.story,"cook",order.id) then return false end
  if order.gold then e.coins=e.coins+E.recipes[order.id][3];e.special=(e.special or 0)+1;e.favor=(e.favor or 0)+1 end
  h.message=order.gold and ({"这火候，我在渡口就闻出来了。","好一道鲜味，下回带族人来。","橘香让我想起家里那棵树。","这灶火，比我的炉火还听话。","忙半天，盼的就是这一口。"})[order.guest or 1].." · 双份酬金" or "乡亲吃罢道谢，铜钱已入账。"
  h.cooking=nil;c.g:save();return true
 end
 return false
end
function M.tick(c,dt,i)
 local h=c.estateScene
 if c.homeMenu=="restaurant" and h.cooking and h.cooking.stage=="fire" then h.cooking.guest=E.state(c.g.story).guest;h.cooking.elapsed=h.cooking.elapsed+dt;if i.jump then M.cook(c,"fire") end end
 if c.homeMenu~="decor" then h.studio=nil;return end
 local v=D.App.visualSize;local m=h.studio
 if not m then m={x=h.x,z=h.z,yaw=.05,dist=17,pitch=.92,age=0,from=c.h.r.pose,down=i.left};h.studio=m end
 m.age=m.age+dt;local co,si=math.cos(m.yaw),math.sin(m.yaw)
 local cr=i.right or 0;local cf=i.forward or 0
 m.x=clamp(m.x+(cr*co-cf*si)*dt*7,h.x-8,h.x+8);m.z=clamp(m.z+(-cr*si-cf*co)*dt*7,h.z-7,h.z+7)
 local outside=(i.my or 0)/math.max(1,v.height)<.81
 if outside and i.drag then m.yaw=m.yaw-(i.dx or 0)*.006;m.pitch=clamp(m.pitch+(i.dy or 0)*.004,.46,1.32) end
 if outside then m.dist=clamp(m.dist*math.exp(-.14*(i.wheel or 0)),6,28) end
 if i.rotateBuild then h.rot=(h.rot+1)%4 end
 local sy,cy,sp,cp=math.sin(m.yaw),math.cos(m.yaw),math.sin(m.pitch),math.cos(m.pitch)
 local pose={m.x+m.dist*cp*sy,m.dist*sp,m.z+m.dist*cp*cy,m.x,0,m.z}
 if m.from and m.age<.4 then local u=m.age/.4;u=u*u*(3-2*u);for j=1,6 do pose[j]=m.from[j]+(pose[j]-m.from[j])*u end end
 c.h.r:look(pose)
 local cell
 if i.mx and i.my and outside and not i.drag and m.age>.4 then
  local f=math.tan(math.rad(D.View.fieldOfView)*.5);local nx=(2*i.mx/v.width-1)*f*v.width/v.height;local ny=(1-2*i.my/v.height)*f
  local dy=-sp+ny*cp
  if dy<-.01 then
   local tx,tz=-cp*sy+nx*cy-ny*sp*sy,-cp*cy-nx*sy-ny*sp*cy
   local yard=-pose[2]/dy
   local room=(Layout.villa.floor-pose[2])/dy
   local best=1.12
   for j,p in ipairs(h.cells) do
    local t=j<=32 and room or yard
    local d=(p[1]-pose[1]-t*tx)^2+(p[2]-pose[3]-t*tz)^2
    if d<best then best,cell=d,j end
   end
   if cell then h.cell=cell;if i.left and not m.down then M.furn(c,"place") end end
  end
 end
 h.previewOnCell=cell~=nil
 h:showFurniturePreview(h.previewOnCell)
 m.down=i.left
end
return M
