"""
Mission Archives: a long record room with one bay per job (all original).

  blender -b --factory-startup --python blender/archive.py -- preview OUT.png [archive bay0 bay2]
  blender -b --factory-startup --python blender/archive.py -- bake OUT_DIR [quick]

Website coordinates: metres, y up, looking towards -z. The bays are in the wall at +x.
BAYS and STOPS must match src/three/archivePlan.ts.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *  # noqa: E402,F403

BAYS = (-1.2, -5.7, -10.2)
NEAR, FAR = 6.0, -16.0
X, WALL, TOP, ROOF = 3.5, 2.75, 3.65, 2.35
HALF = 1.3  # half the width of a bay
MAT["floor"] = material("floor", (0.045, 0.046, 0.05), 0.3, 0.4, bump=0.02, wear=0.35, grime=0.5)
MAT["plate"] = material("plate", (0.16, 0.155, 0.15), 0.45, 0.45, bump=0.08, wear=0.6, wear_color=(0.42, 0.4, 0.38), grime=0.4)
MAT["case"] = material("case", (0.075, 0.072, 0.07), 0.48, 0.35, bump=0.1, wear=0.55, grime=0.4)
rad = math.radians


def side(s, z, x=X):
    """Local axes on a wall: +z into the room, x along it."""
    return Matrix.Translation((s * x, 0, z)) @ Matrix.Rotation(-s * math.pi / 2, 4, "Y")


def drawer(F, x, y, w, h, local):
    """One storage unit: a face plate, a handle, a label and a status light."""
    kw = dict(frame=F, group="racks")
    out = local.choice((0, 0, 0, 0.012, 0.02))
    kind = local.random()
    B.box((x, y, -0.02 + out), (w - 0.02, h - 0.02, 0.06), mat=local.choice(("case", "case", "plate", "dark")), bevel=0.008, **kw)
    front = 0.01 + out
    if kind < 0.55:
        B.box((x, y - h * 0.16, front + 0.035), (w * 0.42, 0.022, 0.022), mat="trim", bevel=0.006, **kw)
        for k in (-1, 1):
            B.box((x + k * w * 0.19, y - h * 0.16, front + 0.015), (0.018, 0.018, 0.04), mat="trim", bevel=0.0, segments=0, **kw)
        B.box((x - w * 0.18, y + h * 0.2, front + 0.002), (w * 0.36, h * 0.2, 0.004), mat="hull", bevel=0.0, segments=0, **kw)
    elif kind < 0.82:
        count = max(3, int(w / 0.09))
        for k in range(count):
            B.box((x + (k + 0.5 - count / 2) * w * 0.86 / count, y, front + 0.008), (0.035, h * 0.62, 0.03), mat="hull", bevel=0.005, **kw)
    else:
        for k in range(4):
            B.box((x, y + (k - 1.5) * h * 0.17, front + 0.002), (w * 0.74, h * 0.07, 0.012), mat="rubber", bevel=0.0, segments=0, **kw)
    if local.random() < 0.6:
        B.box((x + w * 0.38, y + h * 0.27, front + 0.004), (0.028, 0.012, 0.008), mat=local.choice(("warm", "warm", "cool", "white")), bevel=0.0, segments=0, **kw)


def racks(s, z0, z1, seed):
    local = random.Random(seed)
    count = max(1, round(abs(z0 - z1) / 1.05))
    w = abs(z0 - z1) / count
    kw = dict(group="racks")
    for i in range(count):
        F = side(s, z0 - (i + 0.5) * w, X - 0.12)
        B.box((0, WALL / 2, -0.32), (w, WALL, 0.5), frame=F, mat="rubber", bevel=0.0, segments=0, **kw)
        for k in (-1, 1):
            B.box((k * (w / 2 - 0.035), WALL / 2, 0.03), (0.07, WALL, 0.14), frame=F, mat="plate", bevel=0.012, **kw)
        B.box((0, 0.09, 0.04), (w, 0.18, 0.2), frame=F, mat="hull", bevel=0.02, **kw)
        B.box((0, WALL - 0.08, 0.04), (w, 0.16, 0.2), frame=F, mat="hull", bevel=0.02, **kw)
        y, inner = 0.2, w - 0.16
        while y < WALL - 0.4:
            h = min(local.choice((0.22, 0.3, 0.3, 0.38)), WALL - 0.17 - y)
            split_row = local.choice((1, 1, 2, 3))
            for k in range(split_row):
                drawer(F, (k + 0.5 - split_row / 2) * inner / split_row, y + h / 2, inner / split_row, h, local)
            y += h


def bay(i, z):
    group = f"bay{i}"
    F = side(1, z)
    kw = dict(frame=F, group=group)
    deep = 0.95
    p = lambda x, y, d: F @ V((x, y, d))
    middle = p(0, 1.4, 1.5)
    # Lined alcove
    panelled(Patch(p(-HALF, 0.1, -deep), p(HALF, 0.1, -deep), p(HALF, 2.7, -deep), p(-HALF, 2.7, -deep), middle), 0.6, group=group, mats=("case", "hull", "dark"), detail=0.6, relief=0.03)
    for k in (-1, 1):
        panelled(Patch(p(k * HALF, 0.1, -deep), p(k * HALF, 0.1, 0), p(k * HALF, 2.7, 0), p(k * HALF, 2.7, -deep), middle), 0.45, group=group, mats=("case", "plate", "dark"), detail=0.7, relief=0.03)
        # Frame round the opening
        B.box((k * (HALF + 0.09), 1.4, 0.06), (0.24, 2.8, 0.34), mat="plate", bevel=0.035, **kw)
        B.box((k * (HALF + 0.09), 0.3, 0.14), (0.32, 0.6, 0.34), mat="hull", bevel=0.04, **kw)
        B.beam((k * (HALF - 0.02), 2.3, 0.02), (k * (HALF - 0.45), 2.74, 0.02), 0.26, 0.2, up=(0, 0, 1), mat="hull", bevel=0.03, **kw)
        for y in (0.9, 1.9):
            B.box((k * (HALF + 0.09), y, 0.235), (0.1, 0.24, 0.02), mat="dark", bevel=0.006, **kw)
    B.box((0, 2.82, 0.04), (2 * HALF + 0.42, 0.26, 0.4), mat="plate", bevel=0.04, **kw)
    B.box((0, 2.72, -0.42), (1.9, 0.08, 0.5), mat="dark", bevel=0.02, **kw)
    B.box((0, 2.675, -0.42), (1.6, 0.02, 0.2), mat="lamp", bevel=0.0, segments=0, **kw)
    B.box((0, 0.05, -0.45), (2 * HALF, 0.1, 1.0), mat="floor", bevel=0.01, **kw)
    # Main display
    w, h, y = 1.76, 0.88, 1.83
    m = F @ Matrix.Translation((0, y, -0.66)) @ Matrix.Rotation(-0.05, 4, "X")
    SCREENS.append(([m @ V((sx * w / 2, sy * h / 2, 0.004)) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))], i))
    on = dict(frame=m, group=group)
    B.box((0, 0, -0.05), (w + 0.16, h + 0.16, 0.09), mat="dark", bevel=0.02, **on)
    for k in (-1, 1):
        B.box((0, k * (h / 2 + 0.035), 0.004), (w + 0.14, 0.05, 0.035), mat="plate", bevel=0.01, **on)
        B.box((k * (w / 2 + 0.035), 0, 0.004), (0.05, h, 0.035), mat="plate", bevel=0.01, **on)
        B.beam((k * 0.6, 0.1 - h, -0.12), (k * 0.6, 0.3, -0.12), 0.09, 0.06, up=(0, 0, 1), mat="trim", bevel=0.01, **on)
    # Plinth with sealed record cylinders
    B.box((0, 0.42, -0.42), (2.2, 0.7, 0.62), mat="hull", bevel=0.04, **kw)
    B.box((0, 0.8, -0.4), (2.34, 0.08, 0.74), mat="plate", bevel=0.02, **kw)
    B.box((0, 0.45, -0.1), (1.5, 0.36, 0.03), mat="dark", bevel=0.01, **kw)
    for k in range(7):
        B.box((-0.6 + k * 0.2, 0.45, -0.08), (0.1, 0.24, 0.02), mat="rubber", bevel=0.004, **kw)
    for k in range(5):
        x = (k - 2) * 0.4
        c = lambda t: p(x, t, -0.4)
        q = dict(group=group, n=28)
        B.cylinder(c(0.84), c(0.9), 0.11, mat="trim", bevel=0.01, **q)
        B.cylinder(c(0.9), c(1.16), 0.075, mat="ember", bevel=0.0, segments=0, **q)
        for t in (0.96, 1.03, 1.1):
            B.cylinder(c(t - 0.008), c(t + 0.008), 0.084, mat="dark", bevel=0.0, segments=0, **q)
        B.cylinder(c(1.16), c(1.22), 0.1, 0.085, mat="trim", bevel=0.01, **q)
        for a in range(3):
            t = a / 3 * math.tau + 0.4
            o = V((math.cos(t) * 0.088, 0, math.sin(t) * 0.088))
            B.cylinder(c(0.9) + o, c(1.16) + o, 0.007, n=8, group=group, mat="trim", bevel=0.0, segments=0)
    B.box((0, 0.86, -0.12), (0.9, 0.05, 0.16), rot=(0.3, 0, 0), mat="dark", bevel=0.01, **kw)
    for k in range(9):
        B.box((-0.36 + k * 0.09, 0.892, -0.115), (0.06, 0.014, 0.06), rot=(0.3, 0, 0), mat="ember" if k in (2, 7) else "rubber", bevel=0.003, **kw)


def shell():
    kw = dict(group="room")
    length = NEAR - FAR
    middle = lambda z: V((0, 1.5, z))
    # Floor: a raised walkway with gratings at the sides
    B.box((0, -0.16, (NEAR + FAR) / 2), (2 * X + 2, 0.1, length), mat="rubber", bevel=0.0, segments=0, **kw)
    n = 15
    for i in range(n):
        z = NEAR - (i + 0.5) * length / n
        d = length / n
        for x, w in ((-0.72, 1.1), (0.72, 1.1)):
            B.box((x, -0.05, z), (w, 0.1, d - 0.02), mat=rng.choice(("floor", "floor", "dark")), bevel=0.01, **kw)
        for s in (-1, 1):
            B.box((s * 1.36, -0.045, z), (0.12, 0.11, d - 0.01), mat="plate", bevel=0.015, **kw)
            B.box((s * 2.4, -0.1, z), (1.9, 0.06, d - 0.02), mat="dark", bevel=0.008, **kw)
            for k in range(8):
                B.box((s * 2.4, -0.06, z - d / 2 + (k + 0.5) * d / 8), (1.86, 0.03, 0.05), mat="hull", bevel=0.0, segments=0, **kw)
    # The timeline: a lit line in the floor with a marker at each bay
    B.box((0, -0.04, (NEAR + FAR) / 2), (0.3, 0.06, length), mat="hull", bevel=0.01, **kw)
    B.box((0, -0.006, (NEAR + FAR) / 2), (0.05, 0.012, length - 0.4), mat="cool", bevel=0.0, segments=0, **kw)
    for z in BAYS:
        B.cylinder((0, -0.02, z), (0, 0.012, z), 0.24, n=48, mat="plate", bevel=0.006, **kw)
        B.cylinder((0, 0.0, z), (0, 0.02, z), 0.15, n=48, mat="warm", bevel=0.0, segments=0, **kw)
        B.cylinder((0, 0.0, z), (0, 0.026, z), 0.09, n=48, mat="dark", bevel=0.0, segments=0, **kw)
        B.box((1.35 / 2 + 0.15, 0.002, z), (1.02, 0.01, 0.035), mat="warm", bevel=0.0, segments=0, **kw)
    # Vault: sloping panels, a flat crown and ribs
    ribs = 11
    for i in range(ribs + 1):
        z = NEAR - i * length / ribs
        for s in (-1, 1):
            B.beam((s * (X - 0.1), WALL - 0.25, z), (s * (ROOF - 0.05), TOP - 0.06, z), 0.24, 0.3, up=(0, 0, 1), mat="plate", bevel=0.03, **kw)
            B.beam((s * 2.62, 3.02, z + 0.17), (s * 2.32, 3.28, z + 0.17), 0.07, 0.02, up=(0, 0, 1), mat="warm", bevel=0.0, segments=0, **kw)
        B.box((0, TOP - 0.1, z), (2 * ROOF, 0.26, 0.26), mat="plate", bevel=0.03, **kw)
        if i == ribs:
            break
        z1 = z - length / ribs
        for s in (-1, 1):
            panelled(Patch((s * X, WALL, z), (s * X, WALL, z1), (s * ROOF, TOP, z1), (s * ROOF, TOP, z), middle((z + z1) / 2)), 0.7, group="room", mats=("hull", "dark", "case"), detail=0.75, relief=0.04)
        panelled(Patch((-ROOF, TOP, z), (ROOF, TOP, z), (ROOF, TOP, z1), (-ROOF, TOP, z1), middle((z + z1) / 2)), 0.8, group="room", mats=("dark", "hull"), detail=0.7, relief=0.04)
        B.box((0, TOP - 0.13, (z + z1) / 2), (0.62, 0.14, 1.5), mat="hull", bevel=0.03, **kw)
        B.box((0, TOP - 0.205, (z + z1) / 2), (0.3, 0.02, 1.25), mat="lamp", bevel=0.0, segments=0, **kw)
    for s, x, y, r, mat in ((-1, 1.5, 3.42, 0.09, "trim"), (-1, 1.75, 3.4, 0.06, "rubber"), (1, 1.5, 3.42, 0.07, "rubber"), (1, 1.72, 3.4, 0.09, "trim"), (1, 1.95, 3.4, 0.05, "accent")):
        B.cylinder((s * x, y, NEAR), (s * x, y, FAR), r, n=16, mat=mat, bevel=0.0, segments=0, **kw)
    # Wall above the bays, and a window at the far end
    q = dict(kw, bevel=0.05)
    B.box((0, 0.25, FAR), (2 * X, 0.9, 0.5), mat="plate", **q)
    B.box((0, 3.35, FAR), (2 * X, 0.7, 0.5), mat="plate", **q)
    for s in (-1, 1):
        B.box((s * 3.1, 1.9, FAR), (0.9, 3.0, 0.5), mat="plate", **q)
        for y0, y1 in ((0.7, 1.35), (3.0, 2.35)):
            B.beam((s * 1.95, y0, FAR), (s * 2.7, y1, FAR), 0.3, 0.44, up=(0, 0, 1), mat="hull", bevel=0.04, **kw)
        B.box((s * 0.95, 1.85, FAR - 0.06), (0.09, 2.4, 0.2), mat="dark", bevel=0.02, **kw)
        B.box((s * 2.86, 1.85, FAR + 0.27), (0.05, 1.3, 0.03), mat="warm", bevel=0.0, segments=0, **kw)
    B.box((0, 0.74, FAR + 0.3), (3.6, 0.07, 0.35), mat="dark", bevel=0.02, **kw)


def furniture():
    kw = dict(group="room")
    # Reading table near the window
    F = Matrix.Translation((-1.75, 0, -12.6)) @ Matrix.Rotation(0.12, 4, "Y")
    B.box((0, 0.8, 0), (0.95, 0.06, 1.9), frame=F, mat="plate", bevel=0.02, **kw)
    for z in (-0.7, 0.7):
        B.box((0, 0.38, z), (0.6, 0.78, 0.1), frame=F, mat="hull", bevel=0.02, **kw)
    B.box((0.1, 0.85, 0.2), (0.36, 0.05, 0.5), rot=(0, 0.2, 0), frame=F, mat="dark", bevel=0.01, **kw)
    B.box((0.1, 0.878, 0.2), (0.3, 0.006, 0.42), rot=(0, 0.2, 0), frame=F, mat="cool", bevel=0.0, segments=0, **kw)
    # Transport cases
    for x, z, s, turn in ((-2.45, 0.9, 0.62, 0.1), (-2.5, 1.7, 0.5, -0.15), (2.5, -14.6, 0.7, 0.2)):
        G = Matrix.Translation((x, -0.03, z)) @ Matrix.Rotation(turn, 4, "Y")
        B.box((0, s * 0.4, 0), (s * 1.0, s * 0.8, s * 1.1), frame=G, mat="plate", bevel=0.03, **kw)
        for k in (-0.34, 0.34):
            B.box((0, s * 0.4, k * s), (s * 1.05, s * 0.84, 0.08), frame=G, mat="dark", bevel=0.015, **kw)
        B.box((s * 0.51, s * 0.6, 0), (0.02, 0.05, 0.2), frame=G, mat="accent", bevel=0.004, **kw)


MAT["lamp"] = emitter("lamp", (1.0, 0.74, 0.5), 3.2)
MAT["ember"] = emitter("ember", (1.0, 0.36, 0.09), 2.2)
shell()
furniture()
racks(-1, NEAR, FAR + 0.3, 3)
edges = [NEAR] + [z + k * (HALF + 0.24) for z in BAYS for k in (1, -1)] + [FAR + 0.3]
for n in range(0, len(edges), 2):
    racks(1, edges[n], edges[n + 1], 20 + n)
for i, z in enumerate(BAYS):
    bay(i, z)
OBJECTS = finish()

OVERVIEW = ((-1.3, 1.72, 4.5), (2.0, 1.5, -6))
STOPS = [(0.0, 1.7, 5.6), (-0.5, 1.75, 4.8), OVERVIEW[0], (-0.6, 1.8, 5.4)]
STOPS += [(x, 1.62, z + 0.35) for z in BAYS for x in (-0.1, -1.7)]
CAMERAS.update({"archive": OVERVIEW, "enter": (STOPS[0], (0, 1.6, -6))})
for i, z in enumerate(BAYS):
    CAMERAS[f"bay{i}"] = ((-0.1, 1.62, z + 0.35), (3.6, 1.5, z))

for z in BAYS:
    light("AREA", "bay", (3.75, 2.62, z), (4.0, 0.8, z), (1.0, 0.72, 0.48), 44, shape="RECTANGLE", size=1.5, size_y=0.3)
light("AREA", "window", (0, 1.9, FAR - 0.5), (0, 1.2, 0), (0.55, 0.72, 1.0), 420, shape="RECTANGLE", size=4.2, size_y=2.2)
light("AREA", "entrance", (0.4, 3.2, 5.2), (0.2, 0, 3.4), (1.0, 0.8, 0.62), 26, shape="DISK", size=0.9)
world = bpy.data.worlds.new("w")
world.use_nodes = True
world.node_tree.nodes["Background"].inputs[0].default_value = (0.008, 0.01, 0.014, 1)
scene.world = world
setup_render(1.05)

if ARGS[0] == "preview":
    for view in ARGS[2:] or ["archive"]:
        preview(ARGS[1].replace(".png", f"_{view}.png"), view)
else:
    from bake import bake_scene

    sizes = {"room": 4096, "racks": 4096, **{f"bay{i}": 2048 for i in range(len(BAYS))}}
    bake_scene(OBJECTS, os.path.abspath(ARGS[1]), sizes, {k: 72 for k in sizes}, STOPS, "archive", "archive", QUICK="quick" in ARGS)
