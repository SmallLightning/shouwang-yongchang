local Dora = require("Dora")
local Layers = {}
Layers.__index = Layers
local roles = {base=1, actor=2, foreground=3}

local function add(parent, name, order)
    local group = Dora.Node()
    parent:addChild(group,order,name)
    return group
end

function Layers.new(root)
    return setmetatable({
        ground=add(root,"ground",0),
        waterBank=add(root,"water-bank",10),
        bases=add(root,"building-bases",20),
        depth=add(root,"depth",30),
        debug=add(root,"debug-overlay",40),
        entries={},
    }, Layers)
end

-- Both the node origin and the sort coordinate are grounded at the feet or occluder base.
function Layers:place(id, node, anchor, role)
    local index = assert(roles[role],"Unknown depth role")
    local entry = self.entries[id]
    if not entry then
        self.depth:addChild(node,0,id)
        entry = {id=id,node=node}
        self.entries[id] = entry
    end
    assert(entry.node == node,"Depth id already assigned")
    entry.y, entry.role = anchor.y, index
    node.position = anchor
end

function Layers:sortDepth()
    local list = {}
    for _, entry in pairs(self.entries) do list[#list+1] = entry end
    table.sort(list,function(a,b)
        if a.y ~= b.y then return a.y > b.y end
        if a.role ~= b.role then return a.role < b.role end
        return a.id < b.id
    end)
    for index, entry in ipairs(list) do entry.node.order = index end
end

return Layers
