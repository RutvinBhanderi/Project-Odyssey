"""
Technology Station: a round engineering room with a projection platform (all original).

  blender -b --factory-startup --python blender/station.py -- preview OUT.png [station enter]
  blender -b --factory-startup --python blender/station.py -- bake OUT_DIR [quick]

Website coordinates: metres, y up, the platform at the origin, the visitor on the +z side.
The projection itself is drawn live by src/three/Hologram.tsx.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *  # noqa: E402,F403
from figure import explorer, placed  # noqa: E402

rad = math.radians
MAT["floor"] = material("floor", (0.05, 0.055, 0.064), 0.3, 0.45, bump=0.02, wear=0.35, grime=0.5)
MAT["plate"] = material("plate", (0.17, 0.18, 0.2), 0.45, 0.45, bump=0.08, wear=0.6, wear_color=(0.4, 0.4, 0.42), grime=0.4)
MAT["dim"] = emitter("dim", (0.16, 0.45, 1.0), 1.6)
R, WALL, CEILING = 10.0, 4.1, 5.5
SIDES = 20
STEP = math.tau / SIDES


def spot(a, r, y=0.0):
    """Angle from the far wall, clockwise seen from above."""
    return V((math.sin(a) * r, y, -math.cos(a) * r))


def facing(a, r, y=0.0):
    """Local axes at that place: +z towards the middle of the room."""
    return Matrix.Translation(spot(a, r, y)) @ Matrix.Rotation(-a, 4, "Y")


def hoop(r, y, w, h, mat, n=72, group="deck", bevel=0.0, gaps=0):
    for i in range(n):
        if gaps and i % gaps == 0:
            continue
        a, b = i / n * math.tau, (i + 1) / n * math.tau
        inner, outer = r - w / 2, r + w / 2
        q = [spot(a, inner, y), spot(b, inner, y), spot(b, outer, y), spot(a, outer, y)]
        B.hexa(q + [p + V((0, h, 0)) for p in q], group=group, mat=mat, bevel=bevel, segments=1 if bevel else 0)


def show(frame, x, y, z, w, h, kind, tilt=0.0):
    m = frame @ Matrix.Translation((x, y, z)) @ Matrix.Rotation(tilt, 4, "X")
    SCREENS.append(([m @ V((sx * w / 2, sy * h / 2, 0.004)) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))], kind))
    return m


def display(frame, x, y, z, w, h, kind, tilt=0.0, group="deck"):
    m = show(frame, x, y, z, w, h, kind, tilt)
    B.box((0, 0, -0.03), (w + 0.09, h + 0.09, 0.05), frame=m, group=group, mat="dark", bevel=0.012)
    for sy in (-1, 1):
        B.box((0, sy * (h / 2 + 0.028), 0.004), (w + 0.1, 0.035, 0.03), frame=m, group=group, mat="hull", bevel=0.008)
    for sx in (-1, 1):
        B.box((sx * (w / 2 + 0.028), 0, 0.004), (0.035, h, 0.03), frame=m, group=group, mat="hull", bevel=0.008)


# ------------------------------------------------------------------------ walls
def room():
    kw = dict(group="room")
    half = R * math.tan(STEP / 2)
    for i in range(SIDES):
        a = (i + 0.0) * STEP
        behind = abs((a + math.pi) % math.tau - math.pi) > rad(155)
        F = facing(a, R)
        q = lambda x, y, z=0.0: F @ V((x, y, z))
        middle = q(0, 2, 5)
        lean = 2.1  # how far the upper wall comes inwards
        k = (R - lean) / R
        # Ribs between panels, up the wall and over to the ceiling
        E = facing(a + STEP / 2, R / math.cos(STEP / 2) - 0.12)
        B.box((0, WALL / 2, 0), (0.34, WALL, 0.42), frame=E, mat="plate", bevel=0.04, **kw)
        B.box((0, 1.9, 0.225), (0.05, 2.3, 0.03), frame=E, mat="cool" if i % 2 else "warm", bevel=0.0, segments=0, **kw)
        B.box((0, 0.35, 0.12), (0.5, 0.7, 0.5), frame=E, mat="hull", bevel=0.05, **kw)
        B.beam(E @ V((0, WALL - 0.05, 0.05)), E @ V((0, CEILING, lean + 0.1)), 0.34, 0.4, mat="plate", bevel=0.04, **kw)
        B.beam(E @ V((0, CEILING - 0.1, lean)), spot(a + STEP / 2, 2.6, CEILING - 0.1), 0.26, 0.42, mat="hull", bevel=0.04, **kw)
        if behind:
            continue
        w = half - 0.16
        panelled(Patch(q(-w, 0.12), q(w, 0.12), q(w, 1.02), q(-w, 1.02), middle), 0.6, group="room", mats=("plate", "hull", "hull", "dark"), detail=0.8, relief=0.05)
        if i % 3 == 0:  # wall display in a deep frame
            wide = w * 1.72
            B.box((0, 2.12, 0.02), (w * 2, 1.86, 0.06), frame=F, mat="rubber", bevel=0.0, segments=0, **kw)
            display(F, 0, 2.12, 0.16, wide, wide * 0.5, (i // 3) % 3, tilt=-0.05, group="room")
            for y in (1.2, 3.05):
                B.box((0, y, 0.14), (w * 2, 0.16, 0.26), frame=F, mat="plate", bevel=0.03, **kw)
        else:
            panelled(Patch(q(-w, 1.1), q(w, 1.1), q(w, 3.1), q(-w, 3.1), middle), 0.72, group="room", mats=("plate", "plate", "hull", "dark"), detail=0.85, relief=0.06)
            if i % 3 == 1:
                for x in (-0.6, 0.0, 0.6):
                    B.box((x, 2.1, 0.12), (0.34, 1.5, 0.16), frame=F, mat="dark", bevel=0.03, **kw)
                    B.box((x, 2.72, 0.205), (0.2, 0.05, 0.02), frame=F, mat="warm" if x else "cool", bevel=0.0, segments=0, **kw)
        B.box((0, 3.34, 0.1), (w * 2, 0.3, 0.3), frame=F, mat="hull", bevel=0.04, **kw)
        B.box((0, 3.2, 0.2), (w * 1.7, 0.05, 0.08), frame=F, mat="white", bevel=0.0, segments=0, **kw)
        for n, y in enumerate((3.62, 3.76, 3.9)):
            B.cylinder(q(-half, y, 0.12), q(half, y, 0.12), 0.05 - n * 0.01, n=10, mat="trim" if n else "rubber", bevel=0.0, segments=0, **kw)
        # Upper wall and ceiling
        top = lambda x, t: F @ V((x * lerp(1, k, t), lerp(WALL, CEILING, t), lean * t))
        panelled(Patch(top(-w, 0), top(w, 0), top(w, 1), top(-w, 1), V((0, 1, 0))), 0.7, group="room", mats=("hull", "dark", "plate"), detail=0.75, relief=0.05)
        r0, r1 = R - lean, 2.7
        roof = lambda s, r: spot(a, r, CEILING) + (F.to_3x3() @ V((1, 0, 0))) * (s * (r * math.tan(STEP / 2) - 0.1))
        panelled(Patch(roof(-1, r0), roof(1, r0), roof(1, r1), roof(-1, r1), V((0, 0, 0))), 0.8, group="room", mats=("dark", "hull"), detail=0.7, relief=0.05)
        if i % 2 == 0:
            B.beam(spot(a, 7.3, CEILING - 0.1), spot(a, 4.4, CEILING - 0.1), 0.42, 0.14, mat="hull", bevel=0.03, **kw)
            B.beam(spot(a, 7.1, CEILING - 0.185), spot(a, 4.6, CEILING - 0.185), 0.2, 0.03, mat="white", bevel=0.0, segments=0, **kw)
    # Ring of light and the projector hanging over the platform
    up = dict(group="room")
    hoop(3.35, CEILING - 0.62, 0.7, 0.5, "plate", group="room", bevel=0.03)
    hoop(3.35, CEILING - 0.65, 0.26, 0.04, "white", group="room")
    hoop(2.92, CEILING - 0.5, 0.08, 0.1, "cool", group="room")
    for r0, r1, y0, y1, mat in ((2.7, 2.7, 5.5, 5.35, "dark"), (2.1, 1.9, 5.35, 5.0, "hull"), (1.75, 1.75, 5.0, 4.9, "trim"), (1.65, 1.4, 4.9, 4.62, "plate"), (1.28, 1.28, 4.62, 4.56, "rubber")):
        B.cylinder((0, y0, 0), (0, y1, 0), r0, r1, n=56, mat=mat, bevel=0.03, **up)
    hoop(1.3, 4.545, 0.09, 0.03, "cool", group="room")
    hoop(0.7, 4.545, 0.05, 0.03, "cool", group="room")
    for i in range(8):
        a = (i + 0.5) / 8 * math.tau
        B.beam(spot(a, 1.72, 5.05), spot(a, 3.1, 5.2), 0.12, 0.16, mat="trim", bevel=0.02, **up)
        B.box((0, 0, 0), (0.3, 0.34, 0.16), frame=facing(a, 1.62, 4.82), mat="dark", bevel=0.03, **up)


# ------------------------------------------------------------- floor and platform
def deck():
    kw = dict(group="deck")
    B.cylinder((0, -0.12, 0), (0, -0.06, 0), 12, n=60, mat="rubber", bevel=0.0, segments=0, **kw)
    for r0, r1, n in ((2.95, 4.5, 20), (4.62, 6.3, 20), (6.36, 8.1, 40), (8.16, 10.2, 40), (10.26, 13.5, 40)):
        for i in range(n):
            pad = 0.012
            a, b = i / n * math.tau + pad / r1, (i + 1) / n * math.tau - pad / r1
            q = [spot(a, r0), spot(b, r0), spot(b, r1), spot(a, r1)]
            drop = V((0, rng.uniform(-0.004, 0.0), 0))
            B.hexa([p - V((0, 0.06, 0)) for p in q] + [p + drop for p in q], mat=rng.choice(("floor", "floor", "floor", "dark")), bevel=0.008, **kw)
            if n == 20 and i % 2 and r0 > 4:
                c = facing((a + b) / 2, (r0 + r1) / 2)
                B.box((0, 0.004, 0), (0.7, 0.016, 0.7), frame=c, mat="hull", bevel=0.006, **kw)
                for k in range(6):
                    B.box((0, 0.014, -0.25 + k * 0.1), (0.56, 0.012, 0.045), frame=c, mat="rubber", bevel=0.0, segments=0, **kw)
    hoop(4.56, -0.012, 0.055, 0.016, "cool", gaps=9)
    hoop(6.33, -0.02, 0.03, 0.016, "trim")
    # Platform in three tiers
    for r0, r1, y0, y1, mat in ((2.85, 2.8, 0, 0.14, "dark"), (2.55, 2.45, 0.14, 0.34, "hull"), (2.2, 2.12, 0.34, 0.52, "plate"), (1.5, 1.45, 0.52, 0.62, "dark"), (1.2, 1.2, 0.62, 0.64, "rubber")):
        B.cylinder((0, y0, 0), (0, y1, 0), r0, r1, n=72, mat=mat, bevel=0.018, **kw)
    hoop(2.68, 0.135, 0.06, 0.016, "warm", gaps=6)
    hoop(2.3, 0.335, 0.05, 0.016, "cool")
    hoop(1.28, 0.625, 0.1, 0.03, "cool")
    hoop(0.8, 0.632, 0.03, 0.02, "cool")
    hoop(1.75, 0.515, 0.06, 0.02, "trim")
    for i in range(24):
        F = facing((i + 0.5) / 24 * math.tau, 2.5, 0.24)
        B.box((0, 0, 0), (0.44, 0.13, 0.08), frame=F @ Matrix.Rotation(math.pi, 4, "Y"), mat="dark" if i % 3 else "plate", bevel=0.012, **kw)
        if i % 3 == 0:
            B.box((0, 0, -0.045), (0.26, 0.035, 0.02), frame=F, mat="cool", bevel=0.0, segments=0, **kw)
    for i in range(6):  # projector heads
        F = facing((i + 0.5) / 6 * math.tau, 1.82, 0.52)
        B.box((0, 0.13, 0), (0.34, 0.26, 0.3), frame=F, mat="hull", bevel=0.03, **kw)
        B.box((0, 0.3, 0.03), (0.22, 0.12, 0.24), rot=(0.5, 0, 0), frame=F, mat="trim", bevel=0.02, **kw)
        B.box((0, 0.33, 0.16), (0.12, 0.05, 0.03), rot=(0.5, 0, 0), frame=F, mat="cool", bevel=0.0, segments=0, **kw)


def chair(F):
    kw = dict(group="deck", frame=F)
    for k in range(5):
        a = k / 5 * math.tau
        B.beam(V((0, 0.07, 0)), V((math.sin(a) * 0.32, 0.05, math.cos(a) * 0.32)), 0.05, 0.05, mat="trim", bevel=0.01, **kw)
    B.box((0, 0.27, 0), (0.07, 0.42, 0.07), mat="trim", bevel=0.01, **kw)
    B.box((0, 0.5, 0), (0.52, 0.1, 0.5), mat="leather", bevel=0.035, segments=3, **kw)
    B.box((0, 0.88, 0.25), (0.48, 0.66, 0.09), rot=(0.14, 0, 0), mat="leather", bevel=0.035, segments=3, **kw)
    B.box((0, 0.86, 0.3), (0.36, 0.5, 0.05), rot=(0.14, 0, 0), mat="hull", bevel=0.02, **kw)
    for s in (-1, 1):
        B.box((0.3 * s, 0.7, 0.02), (0.06, 0.05, 0.34), mat="dark", bevel=0.015, **kw)


def desk(a, seed, r=8.0):
    # People sit with their backs to the room, so local +z is the chair side.
    F = facing(a, r)
    kw = dict(group="deck", frame=F)
    for s in (-1, 1):
        B.box((0.95 * s, 0.42, -0.05), (0.3, 0.84, 0.72), mat="hull", bevel=0.03, **kw)
        B.box((0.95 * s, 0.3, 0.32), (0.2, 0.36, 0.03), mat="dark", bevel=0.01, **kw)
        B.box((0.95 * s, 0.62, 0.318), (0.16, 0.025, 0.02), mat="warm", bevel=0.0, segments=0, **kw)
    B.box((0, 0.88, -0.02), (2.36, 0.08, 0.86), mat="plate", bevel=0.02, **kw)
    B.box((0, 0.45, -0.3), (1.7, 0.8, 0.08), mat="dark", bevel=0.01, **kw)
    B.box((0, 0.96, 0.12), (1.5, 0.07, 0.42), rot=(0.14, 0, 0), mat="dark", bevel=0.015, **kw)
    local = random.Random(seed)
    for x in range(15):  # keys
        for z in range(4):
            mat = local.choice(("rubber",) * 9 + ("cool", "warm"))
            B.box((-0.63 + x * 0.09, 1.0 - z * 0.011, 0.01 + z * 0.075), (0.062, 0.016, 0.05), rot=(0.14, 0, 0), mat=mat, bevel=0.0, segments=0, **kw)
    for n, (x, turn) in enumerate(((-0.6, 0.22), (0.6, -0.22))):
        M = F @ Matrix.Translation((x, 1.5, -0.2)) @ Matrix.Rotation(turn, 4, "Y")
        display(M, 0, 0, 0, 1.0, 0.5, (seed + n * 2) % 4, tilt=-0.08)
        B.beam(M @ V((0, -0.2, -0.07)), F @ V((x * 0.8, 0.92, -0.26)), 0.07, 0.05, group="deck", mat="trim", bevel=0.01)
    chair(F @ Matrix.Translation((0.12, 0, 0.78)) @ Matrix.Rotation(0.35 - seed * 0.25, 4, "Y"))


def clutter():
    for a, r, s in ((rad(27), 8.9, 0.7), (rad(31), 8.95, 0.55), (rad(-100), 8.7, 0.8), (rad(76), 8.9, 0.6)):
        F = facing(a, r) @ Matrix.Rotation(0.2 * s, 4, "Y")
        kw = dict(group="deck", frame=F)
        B.box((0, s * 0.4, 0), (s * 1.3, s * 0.8, s * 0.9), mat="plate", bevel=0.03, **kw)
        for x in (-0.4, 0.4):
            B.box((x * s, s * 0.4, 0), (0.09, s * 0.84, s * 0.94), mat="dark", bevel=0.015, **kw)
        B.box((0, s * 0.62, s * 0.46), (0.22, 0.05, 0.03), mat="accent", bevel=0.005, **kw)


room()
deck()
for n, degrees in enumerate((-22, 22, -58, 58, -94, 94)):
    desk(rad(degrees), n + 1)
clutter()
placed(explorer, Matrix.Translation((1.05, 0.004, 3.95)) @ Matrix.Rotation(rad(13), 4, "Y"))
OBJECTS = finish()

# Matches STATION in CameraController.tsx
STOPS = [((0.4, 1.75, 11.6), (0, 2.0, 0)), ((-0.7, 2.5, 10.0), (0, 2.1, 0)), ((0, 1.95, 8.3), (0, 2.2, 0))]
CAMERAS.update({"enter": STOPS[0], "middle": STOPS[1], "station": STOPS[2], "desk": ((-3.4, 1.9, 1.2), (-6.4, 1.2, -4.2))})

light("POINT", "projection", (0, 2.5, 0), (0, 0, 0), (0.2, 0.55, 1.0), 420, shadow_soft_size=0.9)
light("AREA", "ring", (0, CEILING - 0.75, 0), (0, 0, 0), (0.8, 0.89, 1.0), 260, shape="DISK", size=6.2)
light("AREA", "entrance", (0.8, 4.2, 9.2), (0.9, 1.0, 3.6), (1.0, 0.86, 0.72), 110, shape="DISK", size=1.4)
world = bpy.data.worlds.new("w")
world.use_nodes = True
world.node_tree.nodes["Background"].inputs[0].default_value = (0.01, 0.014, 0.022, 1)
scene.world = world
setup_render(0.55)

if ARGS[0] == "preview":
    for view in ARGS[2:] or ["station"]:
        preview(ARGS[1].replace(".png", f"_{view}.png"), view)
else:
    from bake import bake_scene

    bake_scene(
        OBJECTS, os.path.abspath(ARGS[1]), {"room": 4096, "deck": 4096, "explorer": 2048}, {"room": 72, "deck": 72, "explorer": 128},
        [at for at, _ in STOPS], "station", "station", QUICK="quick" in ARGS,
    )
