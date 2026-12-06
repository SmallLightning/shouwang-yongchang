local D=require("Dora")
local M={}
local presets={{1280,720},{1600,900},{1920,1080},{2560,1440}}
local function buildResolutions()
 local ok,bounds=pcall(require,"DesktopMetrics")
 if not ok or type(bounds)~="table" then
  -- The editor API exposes only the current window. Its fullscreen mode
  -- still uses the desktop resolution, which must not be guessed.
  local a=D.App
  local w,h=a.winSize.width,a.winSize.height
  bounds={width=a.fullScreen and w or nil,height=a.fullScreen and h or nil,
   workWidth=math.max(1280,w)+16,workHeight=math.max(720,h)+42}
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
  local fit=math.min(bounds.workWidth-16,(bounds.workHeight-42)*16/9)
  local w=math.max(320,math.floor(fit/16)*16)
  local h=w*9/16
  opts[#opts+1]={w,h,false}
  labels[#labels+1]=("%d×%d（窗口）"):format(w,h)
 end
 opts[#opts+1]={bounds.width or 0,bounds.height or 0,true}
 labels[#labels+1]=bounds.width and ("%d×%d（桌面全屏）"):format(bounds.width,bounds.height) or "桌面原生分辨率（全屏）"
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
   elseif k=="showQuest" or k=="reduce" then st[k]=n==1
   elseif k=="resWidth" or k=="resHeight" or k=="resFull" then st[k]=n end
  end
 end
 function st:save()
  local v=("music=%d\nambient=%d\neffects=%d\nsensitivity=%d\nshowQuest=%d\nreduce=%d"):format(math.floor(self.music*100+.5),math.floor(self.ambient*100+.5),math.floor(self.effects*100+.5),self.sensitivity,self.showQuest and 1 or 0,self.reduce and 1 or 0)
  if self.resFull~=nil then
   v=v..("\nresWidth=%d\nresHeight=%d\nresFull=%d"):format(self.resWidth,self.resHeight,self.resFull)
  end
  D.Content:save(path,v)
 end
 function st:volume(k,v)
  assert(k=="music" or k=="ambient" or k=="effects");self[k]=math.max(0,math.min(1,v));self:save()
 end
 host.mix=st
 function st:apply(opt)
  local w,h,full=opt[1],opt[2],opt[3]
  local a=D.App
  if a.fullScreen~=full then a.fullScreen=full end
  if not full then
   if a.winSize.width~=w or a.winSize.height~=h then a.winSize=D.Size(w,h) end
   local cx=(self.bounds.workX or 0)+math.max(0,math.floor((self.bounds.workWidth-w)*.5))
   local cy=(self.bounds.workY or 0)+math.max(0,math.floor((self.bounds.workHeight-h)*.5))
   a.winPosition=D.Vec2(cx,cy)
  end
 end
 function st:request(idx)
  local opt=self.resOptions[idx];if self.pending or not opt then return false end
  local a=D.App
  self.pending={width=a.winSize.width,height=a.winSize.height,full=a.fullScreen,pos=a.winPosition,
   w=opt[1],h=opt[2],fullTarget=opt[3],deadline=a.totalTime+15}
  self:apply(opt)
  return true
 end
 function st:remember(opt)
  self.resWidth,self.resHeight,self.resFull=opt[1],opt[2],opt[3] and 1 or 0
  self:save()
 end
 function st:beginDisplay()
  if self.resFull==nil then self.firstDisplay=true;return end
  if self.resFull==1 then self:apply(self.resOptions[#self.resOptions]);return end
  for _,o in ipairs(self.resOptions) do
   if not o[3] and o[1]==self.resWidth and o[2]==self.resHeight then self:apply(o);return end
  end
  self:apply(self.resOptions[self:defaultResIndex()])
 end
 function st:acceptDisplay()
  if self.pending then self:finish(true)
  else self:remember(self.resOptions[self:currentResIndex()]) end
  self.firstDisplay=nil
 end
 function st:finish(keep)
  local p=self.pending;if not p then return end
  local a=D.App
  if keep then self:remember({p.w,p.h,p.fullTarget})
  else
   if a.fullScreen~=p.full then a.fullScreen=p.full end
   if not p.full then
    if a.winSize.width~=p.width or a.winSize.height~=p.height then a.winSize=D.Size(p.width,p.height) end
    a.winPosition=p.pos
   end
  end
  self.pending=nil;return true
 end
 return st
end
return M
