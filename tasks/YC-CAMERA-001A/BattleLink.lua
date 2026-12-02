local D=require("Dora")
local L={};L.__index=L
local phases={["部署"]="deploy",["间歇"]="dispatch",["交战"]="combat",["结束"]="settle"}
local function quote(s) return '"'..s:gsub('\\','\\\\'):gsub('"','\\"'):gsub('\n','\\n')..'"' end
function L.new(root)
 return setmetatable({root=root,last=0,tokenBase=tostring(os.time()).."-"..tostring(math.floor(D.App.runningTime*1000))},L)
end
local function marchRoutes()
 local routes=require("march")
 local lines={}
 for start=1,4 do
  local row={}
  for dest=1,3 do
   local points={}
   for _,p in ipairs(routes[start][dest].points) do points[#points+1]=("[%.2f,%.2f]"):format(p[1],p[2]) end
   row[dest]="["..table.concat(points,",").."]"
  end
  lines[start]="["..table.concat(row,",").."]"
 end
 return "["..table.concat(lines,",").."]"
end
function L:state(t)
 local b=t.b
 if not b then return '{"active":false}' end
 self.paths=self.paths or marchRoutes()
 local units,pressure,pads={},{},{}
 for i,p in ipairs(t.field.pads) do pads[i]=('[%.2f,%.2f]'):format(p[1],p[2]) end
 for n,u in ipairs(b.units) do
  local p=t.field.squads[n]
  units[n]=('{"count":%d,"morale":%.3f,"zone":%d,"to":%d,"eta":%.2f,"x":%.2f,"z":%.2f}'):format(u.count,u.morale,u.zone,u.to or 0,u.eta,p.x,p.z)
 end
 for n,p in ipairs(b.pressure) do pressure[n]=("%.3f"):format(p) end
 return ('{"active":true,"token":"%s-%d","phase":"%s","wave":%d,"waves":%d,"orders":%d,"aid":%d,"loss":%d,"wounded":%d,"supplies":%d,"rescued":%d,"selected":%d,"zone":%d,"cooldown":%.2f,"notice":%s,"forecast":%s,"units":[%s],"pressure":[%s],"pads":[%s],"paths":%s}'):format(
 self.tokenBase,t.session,phases[b.phase],b.wave,b.waves,b.orders,b.aid,b.loss,b.wounded,b.suppliesLost,b.rescued,b.selected,t.zone,b.cooldown,quote(t.notice),quote(b:forecast()),table.concat(units,","),table.concat(pressure,","),table.concat(pads,","),self.paths)
end
function L:poll(t)
 local heartbeat=tonumber(D.Content:load(D.Path(self.root,"battle-link.touch")) or "")
 if not heartbeat or math.abs(os.time()-heartbeat)>6 then return end
 local file=D.Path(self.root,"battle-orders.txt")
 if D.Content:exist(file) then
  local data=D.Content:load(file) or ""
  for seq,token,phase,wave,action,arg in data:gmatch("(%d+) ([%d%-]+) (%a+) (%d+) (%a+) (%d+)") do
   local id=tonumber(seq)
   if id>self.last then
    self.last=id
    local b=t.b
    if b and token==self.tokenBase.."-"..t.session and phase==phases[b.phase] and tonumber(wave)==b.wave then
     t:command(action,tonumber(arg))
    end
   end
  end
 end
 local data=self:state(t)
 if data~=self.published and D.Content:save(D.Path(self.root,"battle-state.json"),data) then self.published=data end
end
return L