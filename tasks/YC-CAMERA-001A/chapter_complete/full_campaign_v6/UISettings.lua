local D=require("Dora")
local M={}
local presets={{1280,720},{1600,900},{1920,1080},{2560,1440}}
local function buildResolutions()
 local ok,bounds=pcall(require,"DesktopMetrics")
 if not ok or type(bounds)~="table" then
  bounds={width=1920,height=1080,workWidth=1920,workHeight=1040}
 end
 local opts,labels={},{}
 for _,s in ipairs(presets) do
  local w,h=s[1],s[2]
  if w<=bounds.workWidth-16 and h<=bounds.workHeight-42 then
   opts[#opts+1]={w,h,false}
   labels[#labels+1]=("%d×%d（窗口）"):format(w,h)
  end
 end
 if #opts==0 then
  local w=math.max(960,math.floor((bounds.workWidth-32)/16)*16)
  local h=math.max(540,math.floor(w*9/16))
  opts[#opts+1]={w,h,false}
  labels[#labels+1]=("%d×%d（窗口）"):format(w,h)
 end
 opts[#opts+1]={bounds.width,bounds.height,true}
 labels[#labels+1]=("%d×%d（桌面全屏）"):format(bounds.width,bounds.height)
 return opts,labels,bounds
end
function M.new(g)
 local host=g.chapterHost
 local path=g.savePath:gsub("[^/\\]+$","").."ui-settings.txt"
 local opts,labels,bounds=buildResolutions()
 local st={music=1,ambient=1,effects=1,sensitivity=55,showQuest=true,reduce=false,resOptions=opts,resLabels=labels,bounds=bounds}
 function st:currentResIndex()
  local a=D.App
  if a.fullScreen then return #self.resOptions end
  local bw=a.winSize.width
  local best,diff=1,math.huge
  for i,o in ipairs(self.resOptions) do
   if not o[3] then
    local d=math.abs(o[1]-bw)
    if d<diff then best,diff=i,d end
   end
  end
  return best
 end
 function st:defaultResIndex()
  return math.max(1,#self.resOptions-1)
 end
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
  local opt=self.resOptions[idx];if not opt then return false end
  local w,h,full=opt[1],opt[2],opt[3]
  local a=D.App;self.pending={width=a.winSize.width,height=a.winSize.height,full=a.fullScreen,pos=a.winPosition,w=w,h=h,fullTarget=full,deadline=a.totalTime+15}
  a.fullScreen=full
  if not full then
   a.winSize=D.Size(w,h)
   local cx=math.max(0,math.floor((self.bounds.workWidth-w)*.5))
   local cy=math.max(0,math.floor((self.bounds.workHeight-h)*.5))
   a.winPosition=D.Vec2(cx,cy)
  end
  return true
 end
 function st:finish(keep)
  local p=self.pending;if not p then return end
  local a=D.App
  if not keep then a.fullScreen=p.full;if not p.full then a.winSize=D.Size(p.width,p.height);a.winPosition=p.pos end end
  self.pending=nil;return true
 end
 return st
end
return M
