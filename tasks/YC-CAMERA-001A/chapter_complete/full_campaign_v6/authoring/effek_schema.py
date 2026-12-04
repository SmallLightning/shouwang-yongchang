def text(p, key, value):
    ET.SubElement(p, key).text = str(int(value) if isinstance(value, float) and value.is_integer() else value)

def random_range(p, key, lo, hi):
    v = ET.SubElement(p, key)
    for tag, n in [('Center', (lo + hi) / 2), ('Min', lo), ('Max', hi)]:
        text(v, tag, n)

def layer(root, name, image, size, lifetime, count, spread, lift, expand):
    n = ET.SubElement(root, 'Node')
    text(n, 'Name', name)
    com = ET.SubElement(n, 'CommonValues')
    text(ET.SubElement(com, 'MaxGeneration'), 'Value', count)
    random_range(com, 'Life', lifetime, lifetime)
    random_range(com, 'GenerationTime', 1, 1)
    loc = ET.SubElement(n, 'LocationValues')
    text(loc, 'Type', 1)
    pva = ET.SubElement(loc, 'PVA')
    vel = ET.SubElement(pva, 'Velocity')
    for axis in 'XZ':
        random_range(vel, axis, -spread, spread)
    random_range(vel, 'Y', lift * 0.6, lift * 1.4)
    sc = ET.SubElement(n, 'ScalingValues')
    text(sc, 'Type', 1)
    p = ET.SubElement(sc, 'PVA')
    for key, val in [('Scale', size), ('Velocity', expand)]:
        v = ET.SubElement(p, key)
        for axis in 'XYZ':
            random_range(v, axis, val, val)
    mat = ET.SubElement(n, 'RendererCommonValues')
    text(mat, 'ColorTexture', image)
    text(mat, 'AlphaBlend', 1)
    text(mat, 'FadeOutType', 1)
    text(ET.SubElement(mat, 'FadeOut'), 'Frame', lifetime * 0.42)
    ET.SubElement(ET.SubElement(n, 'DrawingValues'), 'Sprite')
    ET.SubElement(n, 'Children')
