local D=require("Dora")
local files=require("AudioBindings")
local R={}
function R.resolve(id)
 local file=files[id]
 if not file then return nil,"silent_placeholder" end
 if not D.Content:exist(file) then return nil,"missing_file" end
 return file,"mapped"
end
function R.dispatch(c,id)
 local file,status=R.resolve(id)
 if id:match("^MUS_") then
  if file then D.Audio:playStream(file,true,1.2);c.streaming=true
  elseif c.streaming then D.Audio:stopStream(.8);c.streaming=false end
 elseif file then D.Audio:play(file,false) end
 return status
end
return R