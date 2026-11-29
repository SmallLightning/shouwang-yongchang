local D=require("Dora")
local Editor={};Editor.__index=Editor
local function cut(text,index)return utf8.offset(text,index+1) or #text+1 end
function Editor.new()
 local node=D.Node();D.Director.ui:addChild(node)
 local self=setmetatable({node=node,value="",cursor=0,composition=""},Editor)
 node:onTextInput(function(text)if self.active then self:insert(text);self.composition="";self.committedAt=D.App.runningTime end end)
 node:onTextEditing(function(text)if self.active then self.composition=text end end)
 return self
end
function Editor:insert(text)
 text=text:gsub("[%c|]","")
 local pos=cut(self.value,self.cursor)
 self.value=self.value:sub(1,pos-1)..text..self.value:sub(pos)
 self.cursor=self.cursor+utf8.len(text)
end
function Editor:focus(yes)
 if self.active==yes then return end
 self.active=yes;self.composition=""
 if yes then self.node:attachIME() else self.node:detachIME() end
end
function Editor:tick()
 if not self.active or self.composition~="" then return false end
 local k=D.Keyboard;local n=utf8.len(self.value)
 if k:isKeyDown("Left") then self.cursor=math.max(0,self.cursor-1)
 elseif k:isKeyDown("Right") then self.cursor=math.min(n,self.cursor+1)
 elseif k:isKeyDown("Home") then self.cursor=0
 elseif k:isKeyDown("End") then self.cursor=n
 elseif k:isKeyDown("BackSpace") and self.cursor>0 then
  self.value=self.value:sub(1,cut(self.value,self.cursor-1)-1)..self.value:sub(cut(self.value,self.cursor));self.cursor=self.cursor-1
 elseif k:isKeyDown("Delete") and self.cursor<n then
  self.value=self.value:sub(1,cut(self.value,self.cursor)-1)..self.value:sub(cut(self.value,self.cursor+1))
 elseif k:isKeyDown("V") and (k:isKeyPressed("LCtrl") or k:isKeyPressed("RCtrl")) then self:insert(D.App:getClipboardText())
 end
 return k:isKeyDown("Return") and D.App.runningTime-(self.committedAt or -1)>.10
end
function Editor:parts()
 local i=cut(self.value,self.cursor);return self.value:sub(1,i-1)..self.composition,self.value:sub(i)
end
function Editor:close()self:focus(false);self.node:removeFromParent() end
return Editor