local D=require("Dora")
return function(c,frame,hold,log)
 c:enterEstate(true);hold(.35);c:openEstate("decor");hold(.55)
 local h=c.estateScene;local e=require("Estate").state(c.g.story)
 assert(c:estateAction("buyFurn",1));h.piece=1
 local function pointAt(cell,down,rotate)
  local p=h.cells[cell];local m=assert(h.studio);local size=D.App.visualSize
  local x,z=p[1]-m.x,p[2]-m.z
  local sy,cy,sp,cp=math.sin(m.yaw),math.cos(m.yaw),math.sin(m.pitch),math.cos(m.pitch)
  local depth=m.dist-(x*sy+z*cy)*cp
  local f=math.tan(math.rad(D.View.fieldOfView)*.5)
  local nx=(x*cy-z*sy)/depth/f*size.height/size.width
  local ny=-(x*sy+z*cy)*sp/depth/f
  local i={right=0,forward=0,dx=0,dy=0,wheel=0,mx=(1+nx)*size.width/2,my=(1-ny)*size.height/2,left=down,rotateBuild=rotate}
  assert(i.my<size.height*.81);frame(i);assert(h.cell==cell)
 end
 pointAt(2,false,true);pointAt(2,true);assert(e.cell2==1 and e.rot2==1)
 pointAt(2,false);pointAt(2,true);assert(h.moveFrom==2)
 pointAt(4,false);pointAt(4,true);assert(e.cell4==1 and not e.cell2)
 local studio=require("HomeStudio")
 assert(studio.furn(c,"recover") and not e.cell4);assert(studio.furn(c,"undo") and e.cell4==1)
 local m=h.studio;local yaw,dist,x=m.yaw,m.dist,m.x
 frame({right=1,forward=0,dx=5,dy=-2,drag=true,wheel=1,mx=300,my=200})
 assert(m.x~=x and m.dist<dist and m.yaw~=yaw)
 c.homeMenu=nil;frame();assert(not h.studio)
 c:openEstate("decor");hold(.5);assert(h.studio and h.studio~=m,"builder not reopened");c.g:save();assert(c.g:restore(),"home slot restore failed")
 local saved=require("Estate").state(c.g.story);assert(saved.cell4==1 and saved.rot4==1)
 log("PASS projected desktop pointer -> rotated placement, select/move, recovery, undo, pan/rotate/zoom, reopen, save/reload")
end