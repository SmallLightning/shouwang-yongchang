-- Configurable affine grid projection. World/view Y points up; screen Y points down.
local Projection = {}
Projection.__index = Projection

function Projection.new(config)
    local determinant = config.xx*config.yy-config.xy*config.yx
    assert(math.abs(determinant) > .00001, "Degenerate chapter projection")
    return setmetatable({
        xx=config.xx,xy=config.xy,yx=config.yx,yy=config.yy,
        elevation=config.elevation, determinant=determinant,
    }, Projection)
end

function Projection:gridToWorld(x, y, height)
    return self.xx*x+self.xy*y, self.yx*x+self.yy*y+(height or 0)*self.elevation
end

function Projection:worldToGrid(x, y, height)
    y = y-(height or 0)*self.elevation
    return (self.yy*x-self.xy*y)/self.determinant, (self.xx*y-self.yx*x)/self.determinant
end

function Projection:worldToScreen(x, y, view, camera)
    return view.width/2+(x-camera.position.x)*camera.zoom,
        view.height/2-(y-camera.position.y)*camera.zoom
end

function Projection:screenToWorld(x, y, view, camera)
    return camera.position.x+(x-view.width/2)/camera.zoom,
        camera.position.y+(view.height/2-y)/camera.zoom
end

return Projection
