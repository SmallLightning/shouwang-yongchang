local D=require("Dora")
local M={}
local sizes={{1280,720},{1600,900},{1920,1080},{2560,1440}}
function M.new(g)
 local host=g.chapterHost
 local path=g.savePath:gsub("[^/\\]+$","").."ui-settings.txt"
 local st={music=1,ambient=1,effects=1,sensitivity=55,showQuest=true,reduce=false}
 if D.Content:exist(path) then
  for k,v in D.Content:load(path):gmatch("(%a+)=(%d+)") do
   local n=tonumber(v)
   if k=="music" or k=="ambient" or k=="effects" then st[k]=math.min(100,n)/100
   elseif k=="sensitivity" then st[k]=math.max(10,math.min(n,100))
   elseif k=="showQuest" or k=="reduce" then st[k]=n==1 end
  end
 end
 function st:save()
  local v=("music=%d\nambient=%d\neffects=%d\nsensitivity=%d\nshowQuest=%d\nreduce=%d"):format(math.floor(self.music*100+.5),math.floor(self.ambient*100+.5),math.floor(self.effects*100+.5),self.sensitivity,self.showQuest and 1 or 0,self.reduce and 1 or 0)
  D.Content:save(path,v)
 end
 function st:volume(k,v)
  assert(k=="music" or k=="ambient" or k=="effects");self[k]=math.max(0,math.min(1,v));self:save()
 end
 host.mix=st
 function st:request(idx)
  if self.pending then return false end
  local w,h=table.unpack(sizes[idx]);local bounds=require("DesktopMetrics")
  local full=(w==bounds.width and h==bounds.height)
  if not full and (w>bounds.workWidth-16 or h>bounds.workHeight-42) then return false end
  local a=D.App;self.pending={width=a.winSize.width,height=a.winSize.height,full=a.fullScreen,pos=a.winPosition,w=w,h=h,deadline=a.totalTime+15}
  a.fullScreen=full;if not full then a.winSize=D.Size(w,h) end
  return true
 end
 function st:finish(keep)
  local p=self.pending;if not p then return end
  local a=D.App;if keep and (a.bufferSize.width~=p.w or a.bufferSize.height~=p.h) then return false end
  if not keep then a.fullScreen=p.full;if not p.full then a.winSize=D.Size(p.width,p.height);a.winPosition=p.pos end end
  self.pending=nil;return true
 end
 return st
end
return M
