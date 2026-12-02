from pathlib import Path
from build import ROOT, Mesh
import colliders  # regenerate the independent fixed 3D prisms from the same layout
marker=Mesh()
for x,z in [(-.12,0),(0,.12),(.12,0),(0,-.12)]:
    marker.tri((x,.23,z),(-z,.23,x),(0,0,0),10)
    marker.tri((x,.23,z),(-z,.23,x),(0,.34,0),10)
marker.save('marker')
