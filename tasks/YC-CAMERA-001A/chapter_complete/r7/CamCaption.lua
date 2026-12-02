local D=require("Dora")
return function()
 local label=D.Label("sarasa-mono-sc-regular",20);D.Director.ui:addChild(label)
 return {node=label,update=function() label.visible=false end}
end
