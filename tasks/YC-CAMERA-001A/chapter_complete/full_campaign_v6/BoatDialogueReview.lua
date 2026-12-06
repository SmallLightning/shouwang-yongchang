local D=require("Dora")
local Canopy=require("CanopyCamera")
local Dock=require("DockApproach")

return function(out)
 local A=D.App
 A.fullScreen=false;A.winSize=D.Size(1920,1080)
 D.sleep(.55)
 assert(A.bufferSize.width==1920 and A.bufferSize.height==1080)
 local logs={}
 local function note(s)
  logs[#logs+1]=s
  D.Content:save(out.."/checks.txt",table.concat(logs,"\n"))
 end
 local c=require("CamCampaign").new(note,out.."/boat-dialogue.sav")
 local function frame(interact)
  c:tick(1/60,{right=0,forward=0,dx=0,dy=0,wheel=0,interact=interact},true)
  D.sleep()
 end
 local cases={{"reported",48.03,61.24},{"spawn",48.02254,61.09290},{"west",47.30,61.28}}
 local ok,why=xpcall(function()
  note("Dora "..A.version.." FHD 10–12 opening boatman interaction")
  for _,case in ipairs(cases) do
   local name,x,z=table.unpack(case)
   if c.h.dir.active then c.h.dir:finish("review reset") end
   c.after=nil
   c:title()
   Dock.finishIntro(c)
   local g=c.g
   g.story.page="命名";g.story:advanceIntro("顾溯川")
   assert(g.map:clear(x,z,g.map:elevation(x,z)),name.." not walkable")
   g.map.x,g.map.y=x,z;g.map.z=g.map:elevation(x,z)
   c.calendar.active=false;c.calendar.root.visible=false;c.calendarDay=1;c.calendarStory=g.story
   for _=1,20 do frame() end
   frame(true)
   if name~="reported" and g.story.page~="交谈" then
    assert(g:interact(),name.." outside the native interaction range")
   end
   assert(g.story.page=="交谈",name.." did not enter dialogue")
   local captured={}
   local tested,blocked=0,0
   for i=1,620 do
    frame()
    local dir=c.h.dir
    if dir.active and dir.shot and dir.i>=10 and dir.i<=12 and dir.elapsed>0 then
     local p,t=g.cam.node.position,g.cam.node.target
     local snapshot=dir.elapsed>.39 and not captured[dir.i]
     if snapshot then
      captured[dir.i]=true
      note(("%s shot=%d t=%.3f eye=%.3f/%.3f/%.3f focus=%.3f/%.3f/%.3f"):format(
       name,dir.i,dir.elapsed,p.x,p.y,p.z,t.x,t.y,t.z))
     end
     for _,a in ipairs({c.h.s.hero,c.h.s.actors.boatman}) do
      local sx,sy,sz=a.x,(a.floorY or 0)+.78,a.z
      local dx,dy,dz=p.x-sx,p.y-sy,p.z-sz
      local len=math.sqrt(dx*dx+dy*dy+dz*dz)
      local clear=Canopy.limit(sx,sy,sz,dx/len,dy/len,dz/len,len)
      tested=tested+1
      if clear<len-.001 then blocked=blocked+1 end
      if snapshot then note(("actor %.3f/%.3f/%.3f canopy %.3f of %.3f"):format(sx,sy,sz,clear,len)) end
     end
     if snapshot then A:saveScreenshot(out.."/"..name.."-"..dir.i..".tga") end
    end
    if dir.waiting and captured[10] and captured[11] and captured[12] then
     frame(true)
     if not dir.active then break end
    end
   end
   assert(captured[10] and captured[11] and captured[12],name.." missing scripted shots")
   assert(blocked==0,("%s had %d blocked rays out of %d"):format(name,blocked,tested))
   note(("PASS %s shots 10–12: %d canopy-clear actor sightlines"):format(name,tested))
  end
 end,debug.traceback)
 c:close()
 if not ok then note(why);error(why) end
end
