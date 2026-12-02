local D=require("Dora")
return function(dir)
    local listener=D.Node();D.Director.ui:addChild(listener)
    local packets={}
    local old=D.Director.profilerSending
    listener:gslot("AppWS",function(event)
        local msg=event.msg
        if event.type=="Send" and type(msg)=="string" and msg:find('"avgGPU"',1,true) then
            packets[#packets+1]=('{"at":%.6f,"data":%s}'):format(D.App.runningTime,msg)
        end
    end)
    D.Director.profilerSending=true
    return function()
        D.Content:save(dir.."/profiler.jsonl",table.concat(packets,"\n"))
        D.Director.profilerSending=old;listener:removeFromParent()
    end
end
