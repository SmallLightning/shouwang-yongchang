local D=require("Dora")
local E=require("Estate")
local M={}
M.groups={{"桌椅",{1,2,6,10}},{"灯笼",{5,13}},{"屏风木箱",{4,3}},{"茶案书架",{8,7}},{"庭院景观",{9,11,12}}}
local function clamp(n,a,b)return math.max(a,math.min(n,b)) end
function M.furn(c,action)
 local h=c.estateScene;local s=c.g.story;local e=E.state(s);local i=h.cell
 if action=="undo" then
  if not h.undoState then return false end
  for k in pairs(e) do if k:match("^cell%d") or k:match("^rot%d") or k:match("^furn%d") then e[k]=nil end end
  for k,v in pairs(h.undoState) do e[k]=v end;h.undoState=nil;h.moveFrom=nil;c.g:save();return true
 end
 local before={};for k,v in pairs(e) do if k:match("^cell%d") or k:match("^rot%d") or k:match("^furn%d") then before[k]=v end end
 if action=="recover" then if not E.act(s,"recover",i) then return false end;h.moveFrom=nil
 elseif h.moveFrom then
  local old=h.moveFrom;if e["cell"..i] and i~=old then return false end
  local piece=e["cell"..old];if not piece then h.moveFrom=nil;return false end
  e["cell"..old]=nil;e["rot"..old]=nil;e["cell"..i]=piece;e["rot"..i]=h.rot;h.moveFrom=nil
 elseif e["cell"..i] then h.moveFrom=i;h.piece=e["cell"..i];h.rot=e["rot"..i] or 0;return true
 elseif not E.act(s,"place",i,{id=h.piece,rot=h.rot}) then return false end
 h.undoState=before;c.g:save();return true
end
function M.cook(c,action,i)
 local h=c.estateScene;local e=E.state(c.g.story);local order=h.cooking
 if action=="ingredients" then local r=E.recipes[i]
  if not r or e.order~=i or (e["food"..r[2]] or 0)<1 or (e.rank or 0)<(r[5] or 0) or r[4] and (e[r[4]] or 0)<1 then h.message="先备齐客人点的食材";return false end
  h.cooking={id=i,stage="fire",elapsed=0};h.message=nil;return true
 elseif order and action=="fire" and order.stage=="fire" then
  order.gold=math.abs(math.sin(order.elapsed*2.35))<=.24;order.stage="plate";if order.gold then local p=h.restaurant;c.fx:play("cook_golden",p[1]-1.35,1.04,p[2]-.30) end;return true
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
 if i.mx and i.my and outside and not i.drag and m.age>.4 then
  local f=math.tan(math.rad(D.View.fieldOfView)*.5);local nx=(2*i.mx/v.width-1)*f*v.width/v.height;local ny=(1-2*i.my/v.height)*f
  local dy=-sp+ny*cp
  if dy<-.01 then local t=-pose[2]/dy
   local wx=pose[1]+t*(-cp*sy+nx*cy-ny*sp*sy);local wz=pose[3]+t*(-cp*cy-nx*sy-ny*sp*cy)
   local best,cell=1.12,nil;for j,p in ipairs(h.cells) do local d=(p[1]-wx)^2+(p[2]-wz)^2;if d<best then best=d;cell=j end end
   h.preview.visible=cell~=nil;if cell then h.cell=cell;if i.left and not m.down then M.furn(c,"place") end end
  end
 end;m.down=i.left
end
return M