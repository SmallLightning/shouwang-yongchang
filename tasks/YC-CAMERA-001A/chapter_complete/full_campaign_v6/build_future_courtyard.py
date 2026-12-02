"""Bake the scenery behind the V6 prologue courtyard, in the existing fort palette."""

import math
import random

from build_future_fort import ROOT, ScenicMesh


def roof(mesh, x0, x1, z0, z1, eave, rise):
    left, right = x0 - .24, x1 + .24
    front, back = z0 - .26, z1 + .26
    ridge = (front + back) / 2
    profile = [
        (front, eave), (front + .20, eave + .045),
        ((front + ridge) / 2, eave + rise * .38), (ridge, eave + rise),
        ((ridge + back) / 2, eave + rise * .38),
        (back - .20, eave + .045), (back, eave),
    ]
    for index, ((a, y), (b, h)) in enumerate(zip(profile, profile[1:])):
        section = ((a, y), (b, h), (b, h-.105), (a, y-.105))
        mesh.solid([(left, height, z) for z, height in section],
                   [(right, height, z) for z, height in section], 22)
        for j in range(9):
            x = left + (right - left) * j / 9
            end = left + (right - left) * (j + 1) / 9
            vertices = [(x, y + .003, a), (x, h + .003, b), (end, h + .003, b), (end, y + .003, a)]
            mesh.face(vertices, 23 + (j + 2 * index) % 3)
        mesh.box(left - .022, right + .022, min(y, h) - .045, min(y, h) + .006,
                 min(a, b) - .022, min(a, b) + .023, 26)
    mesh.box(left - .045, right + .045, eave + rise - .035, eave + rise + .051,
             ridge - .075, ridge + .075, 26)


def plinth(mesh, x0, x1, z0, z1):
    mesh.box(x0 - .14, x1 + .14, -.02, .12, z0 - .18, z1 + .10, 1)
    mesh.box(x0 - .10, x1 + .10, .12, .19, z0 - .12, z1 + .05, 6)
    for j in range(3):
        mesh.box(x0-.14-j*.07, x1+.14+j*.07, -.014, .09-j*.025,
                 z0-.24-j*.10, z0-.15-j*.10, 2 + j)


def building(mesh, x0, x1, z0, z1, eave, rise, bays, gallery=None):
    plinth(mesh, x0, x1, z0, z1)
    # The front timbers sit outboard of the plaster and infill panels.
    wall, post_back = z0+.120, z0+.020
    mesh.box(x0, x1, .19, eave-.09, wall, z1, 20)
    bay = (x1-x0)/bays
    for j in range(bays):
        a = x0 + j*bay
        left, right = a+.22, a+bay-.22
        mesh.box(a+.10, a+bay-.10, .19, .40, wall-.017, wall+.016, 1)
        mesh.box(a+.10, a+bay-.10, eave-.40, eave-.13, wall-.018, wall+.015, 31)
        if j%3 == 1:
            mesh.box(left, right, .19, eave-.45, wall-.039, wall+.006, 15)
            for k in range(5):
                x = left + (right-left)*(k+.5)/5
                mesh.box(x-.018, x+.018, .20, eave-.455, wall-.049, wall-.034, 17)
        else:
            mesh.box(left, right, .79, 1.42, wall-.036, wall+.006, 15)
            for k in range(4):
                x = left + (right-left)*(k+.5)/4
                mesh.box(x-.026, x+.026, .81, 1.39, wall-.048, wall-.028, 18)
            mesh.box(left-.045, right+.045, .76, .83, wall-.054, wall+.008, 16)
    for j in range(bays+1):
        x = x0 + j*bay
        mesh.box(x-.064, x+.064, .18, eave-.09, z0-.085, post_back, 16)
    mesh.box(x0-.10, x1+.10, eave-.16, eave-.035, z0-.098, wall+.025, 15)
    roof(mesh, x0, x1, z0, z1, eave, rise)
    if gallery is not None:
        plinth(mesh, x0, x1, gallery, z0+.02)
        for j in range(bays+1):
            x = x0+j*bay
            mesh.box(x-.128, x+.128, .18, .34, gallery-.087, gallery+.177, 0)
            mesh.box(x-.078, x+.078, .32, eave-.17, gallery-.034, gallery+.126, 16)
            mesh.box(x-.16, x+.16, eave-.25, eave-.135, gallery-.074, gallery+.161, 17)
        mesh.box(x0-.11, x1+.11, eave-.27, eave-.115, gallery-.072, gallery+.165, 15)
        # Dark underside and stepped roof over the open walkway.
        mesh.box(x0-.27, x1+.27, eave-.13, eave-.055, gallery-.22, z0-.02, 26)
        for j in range(5):
            a = gallery-.23 + (z0-gallery+.42)*j/5
            b = gallery-.23 + (z0-gallery+.42)*(j+1)/5
            mesh.box(x0-.26-j*.005, x1+.26+j*.005, eave-.09+j*.067, eave-.012+j*.067, a, b+.012, 23+j%3)


def paving(mesh):
    rng = random.Random(42039)
    mesh.box(-19.1, 10.4, -.019, -.012, 8.68, 19.8, 8)
    for row in range(19):
        z = 8.68 + row*.55
        for j in range(7):
            x = -7.28+j*.64 + (row%2)*.16
            mesh.box(x, x+.611, -.014, .000, z, z+.533, rng.choice((0, 1, 2, 5, 6)))
    # Stop the low stone returns short of the gallery feet and facade posts.
    for x, spans in (
        (-6.64, ((6.94, 7.88), (8.06, 10.08))),
        (-3.66, ((6.77, 7.12), (7.45, 8.67))),
    ):
        for start, end in spans:
            mesh.box(x-.05, x+.32, -.016, .49, start, end, 1)
            count = max(1, round((end-start)/.59))
            step = (end-start)/count
            for j in range(count):
                z = start + j*step
                mesh.box(x-.078, x+.345, .47, .555, z+.012, z+step-.018, rng.choice((2, 4, 6)))


def back_streets(mesh):
    # The west end of shot 03 sees past the existing galleries and the paving rim.
    mesh.box(-47, -17, -.024, -.010, 10.38, 23.6, 34)
    for x0,x1,z0,z1,eave,rise,color in (
        (-36.6,-27.14,11.72,15.86,2.47,.87,32),
        (-26.5,-21.7,12.94,16.54,2.63,.75,33),
        (-43.0,-36.1,16.48,19.48,2.81,1.02,34),
        (-32.1,-24.2,18.06,22.75,2.86,.73,35),
        (-22.1,-13.6,17.75,21.80,2.57,.83,33),
    ):
        wall, post_back = z0+.105, z0+.008
        mesh.box(x0-.12,x1+.12,-.019,.21,z0-.12,z1+.09,35)
        mesh.box(x0,x1,.21,eave-.044,wall,z1,color)
        mesh.box(x0-.08,x1+.08,eave-.17,eave-.055,z0-.108,wall+.033,31)
        bay=(x1-x0)/5
        for j in range(5):
            x=x0+j*bay
            mesh.box(x+.08,x+bay-.08,eave-.38,eave-.15,wall-.016,wall+.012,31)
            mesh.box(x+.20,x+bay-.24,.93,1.56,wall-.036,wall+.010,31)
        for j in range(6):
            x=x0+j*bay
            mesh.box(x-.048,x+.048,.197,eave-.088,z0-.097,post_back,12)
        roof(mesh,x0,x1,z0,z1,eave,rise)


def ridges(mesh, layers, facing):
    for depth,elevation,amplitude,phase,shade in layers:
        previous=None
        for i in range(43):
            x=-129+i*6.2
            z=depth+1.6*math.sin(i*.48+phase)
            y=elevation + amplitude*(.69*math.sin(i*.59+phase)+.31*math.sin(i*1.21+.3))
            top=(x,y,z)
            foot=(x,-.03,z+7.0*facing)
            if previous is not None:
                last_foot,last_top=previous
                for triangle in ([last_foot,foot,top],[last_foot,top,last_top]):
                    mesh.face(triangle if facing>0 else triangle[::-1],shade)
            previous=foot,top


def horizon():
    mesh=ScenicMesh()
    ridges(mesh, ((-77,11.7,2.22,.9,39),(-56,8.5,1.92,2.15,37)), 1)
    return mesh.write(ROOT / "motion/future-horizon.glb")


def build():
    mesh = ScenicMesh()
    paving(mesh)
    building(mesh, -14.65, -6.72, 8.0, 10.87, 1.99, .77, 6, gallery=6.72)
    building(mesh, -3.54, 4.74, 8.79, 11.86, 2.14, .83, 6, gallery=7.24)
    # Leave clearance between neighboring eave ends, including their trim.
    building(mesh, -19.1, -15.30, 9.67, 13.21, 2.01, .73, 3)
    building(mesh, -9.88, -4.37, 12.89, 16.06, 2.23, .80, 4)
    building(mesh, -3.71, 1.84, 15.30, 18.13, 1.98, .77, 4)
    count = mesh.write(ROOT / "motion/future-courtyard.glb")
    far_mesh=ScenicMesh()
    back_streets(far_mesh)
    ridges(far_mesh, ((53,11.4,2.6,1.1,39),(35,6.6,2.1,2.44,38)), -1)
    far_count=far_mesh.write(ROOT / "motion/future-backstreets.glb")
    assert count + far_count < 10_000, (count, far_count)
    print(f"Future courtyard: {count:,} triangles. Back streets: {far_count:,}. Outer ridges: {horizon():,}.")


if __name__ == "__main__":
    build()
