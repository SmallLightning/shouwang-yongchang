"""World-space ground colour at 12 texels/H. Blend masks follow approved geometry."""
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from shapely.geometry import shape
from shapely.affinity import translate
def terrain(contract):
    land=contract['variants']['land']['bounds']; origin=np.asarray(land[0])[[0,2]]; extent=np.asarray(land[1])[[0,2]]-origin
    size=tuple(np.ceil(extent*12).astype(int));rng=np.random.default_rng(146)
    def noise(nx,nz):
        small=Image.fromarray(rng.integers(0,256,(nz,nx),dtype='uint8'))
        return np.asarray(small.resize(size,Image.Resampling.BICUBIC),dtype='float32')/255.
    a=noise(24,16);b=noise(129,84);c=noise(980,630)
    base=np.array([137.,150.,111.])[None,None,:]+(a-.5)[:,:,None]*[30,22,13]+(b-.5)[:,:,None]*[13,14,8]+(c-.5)[:,:,None]*8
    def paint(geoms,col,rad,factor):
        mask=Image.new('L',size,0);dr=ImageDraw.Draw(mask)
        def pts(r):return [((x-origin[0])*12,(z-origin[1])*12) for x,z in r.coords]
        for geom in geoms:
            polys=getattr(geom,'geoms',[geom])
            for p in polys:
                if p.geom_type!='Polygon':continue
                dr.polygon(pts(p.exterior),fill=255)
                for hole in p.interiors:dr.polygon(pts(hole),fill=0)
        blend=np.asarray(mask.filter(ImageFilter.GaussianBlur(rad)),dtype='float32')[:,:,None]*factor/255.
        base[:]=base*(1-blend)+(np.asarray(col)+(b-.5)[:,:,None]*17+(c-.5)[:,:,None]*9)*blend
    bands=[shape(x).buffer(.48) for x in contract['mapBindings']['roadBands'].values()]
    paint(bands,(164,147,119),4,.92)
    homes=[shape(h['footprint']) for h in contract['buildings'].values()]
    paint([h.buffer(1.25) for h in homes],(158,145,117),7,.83)
    paint([translate(h,.52,.28).buffer(.28) for h in homes],(102,106,83),4,.74)
    paint([shape(contract['mapBindings']['water']).buffer(.75)],(120,125,101),6,.75)
    return Image.fromarray(np.clip(base,0,255).astype('uint8')),origin,extent
