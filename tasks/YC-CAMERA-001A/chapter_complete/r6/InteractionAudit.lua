local D=require("Dora")
local A=D.App
local function idle()return {right=0,forward=0,dx=0,dy=0,wheel=0} end
return function(mode,dir)
 local width=({typeHD=1280,typeFHD=1920,typeQHD=2560})[mode]
 A.fullScreen=width==2560;if not A.fullScreen then A.winSize=D.Size(width,width*9/16) end
 D.sleep(.6);assert(A.bufferSize.width==width)
 local log={};local function note(s)log[#log+1]=s;D.Content:save(dir.."/audit.log",table.concat(log,"\n")) end
 local c=require("CamCampaign").new(note,D.Path(dir,"test.sav"));local g=c.g
 local rows={"screen,width,id,item_x,item_y,item_w,item_h,outer_max_error_px,glyph_width_px,glyph_height_px"}
 local function frame(q) D.sleep();g.uiState.auditRects={};c:tick(math.min(.08,A.deltaTime),q or idle(),true) end
 local function check(name)
  for j=1,5 do frame() end
  local count=0
  for _,v in ipairs(g.uiState.buttonInk) do
   local r=assert(g.uiState.auditRects[v.id]);local b=assert(v.drawn)
   local err=math.max(math.abs(b.x-r[1]),math.abs(b.y-r[2]),math.abs(b.w-r[3]+r[1]),math.abs(b.h-r[4]+r[2]))
   assert(err<.06 and r[1]>=0 and r[2]>=0 and r[3]<=width+.1 and r[4]<=width*9/16+.1,name..v.id)
   assert(b.glyphW<=b.w+.1 and b.glyphH<=b.h+.1)
   rows[#rows+1]=('%s,%d,"%s",%.2f,%.2f,%.2f,%.2f,%.4f,%.2f,%.2f'):format(name,width,v.id:gsub('"','""'):gsub("\n"," "),b.x,b.y,b.w,b.h,err,b.glyphW,b.glyphH)
   count=count+1
  end
  assert(count>0,name);note(name.." hit rectangles "..count)
  A:saveScreenshot(dir.."/ui-"..name..".tga")
 end
 local ok,err=xpcall(function()
  g.uiState.titleConfirm="intro";check("declaration");g.uiState.titleConfirm=nil
  local s=g.story;s:advanceIntro();s:advanceIntro();s:advanceIntro("")
  for _,page in ipairs({"pause","settings","inventory","map","codex"}) do c.h.ui:setPage(page);check(page) end
  c.h.ui:setPage("hud");check("exploration")
  local rig=c.h.r;local tx,tz;local station=g:target("de").point
  for x=station[1]-4,station[1]+4,.5 do for z=station[2]-4,station[2]+4,.5 do
   local clear=true;for i=0,7 do if not g.map:clear(x+1.25*math.cos(i*math.pi/4),z+1.25*math.sin(i*math.pi/4)) then clear=false end end
   if clear and g.map:clear(x,z) then tx,tz=x,z;break end
  end;if tx then break end end;assert(tx)
  for _,yaw in ipairs({0,1.17,2.8,-1.4}) do
   for _,axis in ipairs({{0,1},{1,0},{0,-1},{-1,0}}) do
    g.map.x,g.map.y=tx,tz;g.vx,g.vz=0,0;rig.yaw=yaw;rig.goal.yaw=yaw
    local q=idle();q.right,q.forward=axis[1],axis[2];local ex,ez=rig:axis(q.right,q.forward)
    for j=1,12 do c:tick(.025,q,false) end
    local dx,dz=g.map.x-tx,g.map.y-tz;local len=(dx*dx+dz*dz)^.5
    assert(len>.15 and (dx*ex+dz*ez)/len>.99 and math.abs(rig.goal.yaw-yaw)<.00001,"camera axis")
   end
  end
  local q=idle();q.reset=true;c:tick(.025,q,false);assert(math.abs(math.sin((rig.goal.yaw-g.angle-math.pi)/2))<.05);note("16 camera-relative walks; R explicitly reset")
  local m=g.map
  for _,b in ipairs(m.bridges) do local p=b.line[math.ceil(#b.line/2)];m.x,m.y=p[1],p[2]
   local place=require("R6Presentation").place(g);assert(place==(b.id=="main_bridge" and "主石桥" or "次级便桥"),place);note("physical bridge "..b.id.." "..place) end
  s.step,s.day,s.page=13,3,"演练";c.calendarDay=3;s.battle=require("battle").new(3);frame()
  local tactical=c.tactics;local b=tactical.b
  tactical:command("zone",2);check("battle-deploy")
  assert(tactical:command("start"));check("battle-live")
  local checkedBreak=false;local frames=0
  while not tactical.report do
   if b.phase~="交战" then
    if not checkedBreak then check("battle-intermission");checkedBreak=true end
    assert(tactical:command("start"))
   end
   c:tick(.08,idle(),false);frames=frames+1;if frames%100==0 then D.sleep() end
   assert(frames<6000,"settlement timeout")
  end
  check("battle-settle")
 end,debug.traceback)
 D.Content:save(dir.."/items.csv",table.concat(rows,"\n"));c:close();if not ok then error(err) end
end
