local D=require("Dora")
local Style=require("VoxelStyle")
local Startup={}
local sessions={}
local budget=.012

local function screen()
 local root=D.Node()
 local backing=D.DrawNode()
 root:addChild(backing)
 local label=assert(D.Label(Style.font,32))
 label.color=D.Color(Style.paper)
 root:addChild(label)
 D.Director.ui:addChild(root,3000)
 local width,height
 local function update(text)
  local view=D.View.size
  if width~=view.width or height~=view.height then
   width,height=view.width,view.height
   local k=Style.viewport(view).k
   backing:clear()
   Style.rect(backing,-width/2-2,-height/2-2,width+4,height+4,0xff29211a)
   Style.plate(backing,-220*k,-46*k,440*k,92*k,0xff513b2d,Style.gold)
   label.scaleX,label.scaleY=k,k
  end
  label.text=text
 end
 return root,update
end

local function refresh(s)
 local dots=math.floor((D.App.runningTime-s.started)*3)%4
 s.show("正在载入"..Style.gameTitle.." · "..s.phase..string.rep("·",dots))
 D.sleep()
 s.frameStart=D.App.runningTime
end

function Startup.checkpoint()
 local s=sessions[coroutine.running()]
 if s and D.App.runningTime-s.frameStart>=budget then refresh(s) end
end

function Startup.phase(name)
 local s=sessions[coroutine.running()]
 if s then
  s.phase=name
  refresh(s)
 end
end

function Startup.build(create,log,savePath)
 local thread=coroutine.running()
 local root,show=screen()
 local scene=D.Director.entry
 local visible=scene.visible
 scene.visible=false
 local s={started=D.App.runningTime,phase="读取地图",show=show}
 sessions[thread]=s
 local ok,result=xpcall(function()
  refresh(s)
  local campaign=create(log,savePath)
  refresh(s)
  return campaign
 end,debug.traceback)
 sessions[thread]=nil
 root:removeFromParent()
 scene.visible=visible
 if not ok then error(result,0) end
 return result
end

return Startup
