local D=require("Dora")
local B={};B.__index=B
function B.new(root)
 return setmetatable({root=root,last=os.time()*1000},B)
end
function B:poll(h)
 local f=D.Path(self.root,"ui-events.txt")
 if D.Content:exist(f) then
  for seq,action,page,s,m,z,inv,auto in (D.Content:load(f) or ""):gmatch("(%d+) (%w+) (%w+) (%d+) (%d+) (%d+) (%d+) (%d+)") do
   local id=tonumber(seq)
   if id>self.last then
    self.last=id
    if action=="page" then h.ui:setPage(page)
    elseif action=="skip" and h.dir.active then h.dir:finish("ui skip");h.ui:flush()
    elseif action=="reset" and h.r.mode=="explore" then h.r.goal.yaw=h.s.hero.heading+math.pi;h.r.inactive=0
    elseif action=="movie" and not h.chapter and h.r.mode=="explore" then h.dir:start()
    elseif action=="settings" then h.ui:settings(tonumber(s),tonumber(m),tonumber(z),inv=="1",auto=="1")
    elseif action=="choice" and h.dir.waiting then h.dir:advance();h.ui:flush()
    elseif action=="observe" and not h.chapter and not h.dir.active and h.r.mode=="explore" then h.ui:setPage("hud");h.r:observe()
    elseif action=="leaveObserver" and h.r.mode=="observer" then h.r:observe();h.ui:setPage("hud");h.ui:flush()
    end
   end
  end
 end
 local p=h.r.pose;local a=h.s.hero
 -- Horizontal screen-right follows the same basis as native Camera3D.lookAt.
 local dx,dy,dz=p[4]-p[1],p[5]-p[2],p[6]-p[3];local horiz=math.sqrt(dx*dx+dz*dz)
 local len=math.sqrt(dx*dx+dy*dy+dz*dz);local rx,rz=-dz/horiz,dx/horiz
 local ux,uy,uz=-dy*dx/(len*horiz),horiz/len,-dy*dz/(len*horiz)
 local size=D.App.bufferSize
 local function project(node,localPoint,id)
  local point=node:convertToWorldSpace(localPoint)
  local x,y,z=point.x-p[1],point.y-p[2],point.z-p[3];local depth=(dx*x+dy*y+dz*z)/len
  local scale=size.height/(2*math.tan(math.rad(D.View.fieldOfView)/2)*math.max(.001,depth))
  local sx,sy=size.width/2+(x*rx+z*rz)*scale,size.height/2-(x*ux+y*uy+z*uz)*scale
  return ('{"id":"%s","x":%.2f,"y":%.2f,"inFront":%s}'):format(id,sx,sy,tostring(depth>0))
 end
 local v=D.Vec3(0,0,0)
 local face=project(a.head,D.Vec3(0,-.105,.10),"hero.face")
 local jade=project(a.jade,v,"hero.jade")
 local hand=project(a.sockets.WeaponGrip,v,"hero.hand")
 local f=D.Path(self.root,"camera-state.json")
 D.Content:save(f,('{"mode":"%s","page":"%s","shot":"%s","waiting":%s,"canSkip":%s,"focus":%s,"anchors":[%s,%s,%s],"buffer":[%d,%d],"gain":%.4f,"distance":%.4f}'):format(h.r.mode,h.ui.page,h.dir.active and h.dir.shot[1] or "",tostring(h.dir.waiting or false),tostring(h.dir.active or false),face,face,jade,hand,size.width,size.height,h.r.sens,h.r.goal.dist))
end
return B