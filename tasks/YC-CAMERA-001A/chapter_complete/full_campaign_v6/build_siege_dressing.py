"""Generate the V6 prologue's small, stage-only scenery and costumes."""

from pathlib import Path

from PIL import Image

from build_future_fort import GLB, ROOT, ScenicMesh


def rubble(mesh, width, height, depth, chip):
    x, z = width / 2, depth / 2
    base = [(-x, -.007, -z * .64), (-x * .63, -.007, -z),
            (x * .68, -.007, -z), (x, -.007, -z * .38),
            (x * .82, -.007, z), (-x * .88, -.007, z * .79)]
    top = [(a * .92 + chip, height - .025 * (i % 3), b * .89) for i, (a, _, b) in enumerate(base)]
    mesh.solid(base, top, 1, edge_colors={-1: 5, 0: 0, 1: 2, 2: 5, 4: 0})


def lane(mesh):
    mesh.box(-20.198, -19.947, -.035, .488, 6.24, 8.468, 8)
    for row, (low, high) in enumerate(((.006, .225), (.236, .483))):
        cuts = (6.24, 6.91, 7.45, 7.98, 8.48) if row == 0 else (6.24, 6.56, 7.14, 7.69, 8.24, 8.48)
        for index, (start, end) in enumerate(zip(cuts, cuts[1:])):
            mesh.box(-20.22, -19.92+.004*(index%3), low, high, start+.006, end-.008, (1, 2, 5, 3)[(index+row*2)%4])
    for index, (a, b) in enumerate(zip((6.24, 6.79, 7.37, 7.96), (6.79, 7.37, 7.96, 8.48))):
        mesh.box(-20.26, -19.88, .487, .56+(.022 if index%2 else 0), a+.011, b-.019, 6)
    mesh.box(-20.199, -19.473, -.035, .470, 8.49, 8.79, 8)
    mesh.box(-20.22, -19.45, .005, .214, 8.495, 8.786, 2)
    mesh.box(-20.22, -19.45, .226, .466, 8.493, 8.782, 5)
    mesh.box(-20.26, -19.42, .467, .55, 8.51, 8.82, 5)


def guard(mesh, kind):
    cloth, fold = (24, 22) if kind == 2 else (19, 16)
    mesh.box(-.258, .258, .435, 1.124, -.155, .158, cloth)
    mesh.box(-.263, .263, .433, .565, -.162, .172, fold)
    mesh.box(-.272, .272, .448, .507, -.175, .184, 15)
    mesh.box(-.065, .014, .453, .501, .181, .205, 14)
    mesh.box(.014, .061, .38, .468, .173, .187, 17)
    mesh.box(-.134, .134, 1.066, 1.17, -.113, .121, 20)
    mesh.box(-.168, .168, 1.163, 1.482, -.150, .145, 20)
    mesh.box(-.147, .147, 1.199, 1.44, .143, .161, 21)
    mesh.box(-.201, .201, 1.457, 1.535, -.176, .173, fold)
    mesh.box(-.181, .181, 1.53, 1.585, -.155, .159, cloth)
    mesh.box(-.201, -.146, 1.407, 1.505, -.153, .126, fold)
    mesh.box(.143, .200, 1.396, 1.496, -.151, .118, fold)
    mesh.box(-.166, .163, 1.447, 1.473, .170, .185, 12)
    mesh.box(-.012, .016, 1.268, 1.321, .160, .176, 13)
    for side in (-1, 1):
        def span(a, b):
            return sorted((side*a, side*b))

        lo, hi = span(.068, .233)
        mesh.box(lo, hi, .144, .445, -.102, .106, fold)
        lo, hi = span(.057, .242)
        mesh.box(lo, hi, .0, .174, -.115, .120, 26)
        mesh.box(lo-.002, hi+.002, .128, .157, -.116, .121, 15)
        a, b = span(.209, .413)
        mesh.box(a, b, .735, 1.108, -.059, .119, cloth)
        mesh.box(a-.006, b+.006, .718, .776, -.066, .131, fold)
        mesh.box(a+.021, b-.019, .631, .728, -.042, .106, 20)
        a, b = span(.047, .101)
        mesh.box(a, b, 1.337, 1.359, .160, .167, 15)
    mesh.xy([(-.122, 1.085), (-.077, 1.085), (.127, .843), (.102, .819)],
            .156, .177, 12)
    # Match the existing hands and mounting points; the moving sword stays separate.
    if kind == 2:
        mesh.box(.398, .462, .03, 2.41, .048, .112, 16)
        mesh.box(.375, .485, 2.37, 2.53, .04, .12, 7)
    else:
        mesh.box(-.58, -.12, .48, 1.20, .16, .28, 16)
        mesh.box(-.42, -.28, .75, .93, .27, .33, 14)


def contact_texture(path: Path):
    size = 64
    texture = Image.new("RGBA", (size, size))
    for y in range(size):
        for x in range(size):
            r2 = ((x+.5-size/2)/(size/2))**2 + ((y+.5-size/2)/(size/2))**2
            alpha = round(214*max(0, 1-r2)**2.7)
            texture.putpixel((x, y), (36, 33, 30, alpha))
    glb = GLB()
    glb.texture(texture)
    glb.d["samplers"][0].update(magFilter=9729, minFilter=9729, wrapS=33071, wrapT=33071)
    glb.d["materials"][0].update(alphaMode="BLEND")
    glb.d["nodes"] = [{"mesh": 0, "name": "Stone contact shade"}]
    glb.d["meshes"] = [{"primitives": [{"attributes": {
        "POSITION": glb.acc([(-.5,0,-.5),(-.5,0,.5),(.5,0,.5),(.5,0,-.5)], "VEC3"),
        "NORMAL": glb.acc([(0,1,0)]*4, "VEC3"),
        "TEXCOORD_0": glb.acc([(0,0),(0,1),(1,1),(1,0)], "VEC2"),
    }, "indices": glb.acc((0,1,2,0,2,3), "SCALAR", 5123), "material": 0}]}]
    glb.save(path)


def build():
    motion = ROOT / "motion"
    motion.mkdir(exist_ok=True)
    for index, dims in enumerate(((.202,.123,.265,-.028),(.235,.153,.258,.019),(.187,.094,.302,.031)), 1):
        mesh = ScenicMesh()
        rubble(mesh, *dims)
        mesh.write(motion / f"siege-rubble-{index}.glb")
    mesh = ScenicMesh()
    lane(mesh)
    mesh.write(motion / "siege-lane-turn.glb")
    for kind in (2, 3):
        mesh = ScenicMesh()
        guard(mesh, kind)
        mesh.write(motion / f"siege-guard-{kind}.glb")
    contact_texture(motion / "siege-contact.glb")


if __name__ == "__main__":
    build()
