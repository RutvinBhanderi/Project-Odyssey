"""The spaceship standing on its legs, shared by Planet Origin and Next Destination (original)."""
from common import *  # noqa: F403
from figure import placed

MAT["plate"] = material("plate", (0.2, 0.205, 0.215), 0.5, 0.35, bump=0.1, wear=0.8, wear_color=(0.05, 0.05, 0.055), grime=0.55)
MAT["glass"] = material("glass", (0.012, 0.016, 0.022), 0.12, 0.0, grime=0.1, coat=1.0)

# ------------------------------------------------------------------------ ship
LEGS = [(-4.6, -1), (-4.6, 1), (4.4, -1), (4.4, 1)]


def ship(on_ground):
    """Nose at -x, boarding ramp on +z (towards the visitor)."""
    kw = dict(group="ship")
    box = lambda c, s, mat="hull", bevel=0.03, **k: B.box(c, s, mat=mat, bevel=bevel, **kw, **k)
    beam = lambda a, b, w, h, mat="hull", bevel=0.03, **k: B.beam(a, b, w, h, mat=mat, bevel=bevel, **kw, **k)
    tube = lambda a, b, r, r2=None, mat="hull", n=24, bevel=0.02, **k: B.cylinder(a, b, r, r2, n=n, mat=mat, bevel=bevel, **kw, **k)
    glow = lambda c, s, mat, **k: B.box(c, s, mat=mat, bevel=0.0, segments=0, **kw, **k)
    # x, half width, belly, deck, half width of deck
    S = [(-9.3, 0.5, 2.25, 2.85, 0.32), (-7.7, 1.3, 1.85, 3.45, 0.75), (-4.9, 2.15, 1.55, 4.3, 1.15), (-1.3, 2.65, 1.45, 4.8, 1.4), (3.0, 2.75, 1.45, 4.9, 1.5), (6.3, 2.35, 1.65, 4.5, 1.3), (7.4, 1.95, 1.95, 4.1, 1.1)]
    waist = lambda s: lerp(s[2], s[3], 0.4)
    ring = lambda s: [V((s[0], y, z)) for y, z in ((s[2], -s[1] * 0.6), (s[2], s[1] * 0.6), (waist(s), s[1]), (s[3], s[4]), (s[3], -s[4]), (waist(s), -s[1]))]

    def along(x):
        for a, b in zip(S, S[1:]):
            if a[0] <= x <= b[0]:
                return tuple(lerp(p, q, (x - a[0]) / (b[0] - a[0])) for p, q in zip(a, b))

    for i, (a, b) in enumerate(zip(S, S[1:])):
        g = 0.045 / (b[0] - a[0])
        a2, b2 = [tuple(lerp(p, q, t) for p, q in zip(a, b)) for t in (g, 1 - g)]
        B.prism([ring(a2), ring(b2)], mat="dark", bevel=0.05, segments=2, **kw)
        for side in (-1, 1):
            upper = lambda s, t: V((s[0], lerp(waist(s), s[3], t), side * lerp(s[1], s[4], t)))
            lower = lambda s, t: V((s[0], lerp(s[2], waist(s), t), side * lerp(s[1] * 0.6, s[1], t)))
            for q, low, high, toward in ((upper, 0.08, 0.95, 9), (lower, 0.08, 0.92, -9)):
                patch = Patch(q(a2, low), q(b2, low), q(b2, high), q(a2, high), (a[0], toward, side * 40))
                panelled(patch, 0.8 if i else 0.6, group="ship", mats=("plate",) * 9 + ("hull", "accent"), detail=0.5, relief=0.06)
        deck = lambda s, t: V((s[0], s[3], t * s[4]))
        panelled(Patch(deck(a2, -0.9), deck(b2, -0.9), deck(b2, 0.9), deck(a2, 0.9), (a[0], 99, 0)), 0.8, group="ship", mats=("plate",) * 5 + ("hull",), detail=0.6, relief=0.06)
        beam((a2[0], a2[3] + 0.06, 0), (b2[0], b2[3] + 0.06, 0), 0.34, 0.2, mat="hull")

    for s in (-1, 1):
        # Armoured edge, broken into slabs
        for x0, x1 in ((-8.8, -7.0), (-6.85, -4.0), (-3.85, -2.35), (0.75, 2.4), (2.55, 6.0)):
            p, q = along(x0), along(x1)
            beam((x0, waist(p) + 0.02, s * (p[1] + 0.06)), (x1, waist(q) + 0.02, s * (q[1] + 0.06)), 0.26, 0.34, mat="plate", bevel=0.05)
        for x0, x1 in ((-6.6, -4.3), (3.0, 5.6)):
            p, q = along(x0), along(x1)
            beam((x0, waist(p) + 0.02, s * (p[1] + 0.2)), (x1, waist(q) + 0.02, s * (q[1] + 0.2)), 0.03, 0.09, mat="accent", bevel=0.005)
        # Cabin windows in a recessed frame
        for x0, count in ((-3.6, 5), (3.35, 4)):
            for k in range(count):
                x = x0 + k * 0.52
                p = along(x)
                t = 0.42
                y, z = lerp(waist(p), p[3], t), lerp(p[1], p[4], t) + 0.09
                lean = s * math.atan2(p[1] - p[4], p[3] - waist(p))
                box((x, y, s * z), (0.44, 0.34, 0.07), mat="dark", bevel=0.02, rot=(-lean, 0, 0))
                glow((x, y + 0.012, s * (z + 0.036)), (0.3, 0.17, 0.02), "warm", rot=(-lean, 0, 0))
        # Pipes and a service rail under the edge
        for k, y in enumerate((2.18, 2.06)):
            tube((-3.7, y, s * (2.12 - k * 0.09)), (5.9, y + 0.05, s * (2.12 - k * 0.09)), 0.045, mat="trim", n=10, bevel=0.0, segments=0)
        # Engine: wing root, pod, intake, rings, nozzle
        B.hexa([V(p) for p in ((0.9, 2.35, 2.3 * s), (5.9, 2.35, 2.0 * s), (6.3, 2.6, 4.0 * s), (2.6, 2.6, 4.0 * s), (0.9, 2.95, 2.3 * s), (5.9, 2.95, 2.0 * s), (6.3, 3.0, 4.0 * s), (2.6, 3.0, 4.0 * s))], mat="hull", bevel=0.06, **kw)
        panelled(Patch((1.5, 2.96, 2.4 * s), (5.7, 2.96, 2.2 * s), (6.0, 3.01, 3.8 * s), (2.9, 3.01, 3.8 * s), (3, 99, 3 * s)), 0.7, group="ship", mats=("plate", "plate", "hull"), relief=0.05)
        cz, cy = 4.75 * s, 2.85
        for x0, x1, r0, r1, mat in ((1.2, 1.5, 0.98, 1.12, "trim"), (1.45, 2.9, 1.14, 1.24, "plate"), (2.95, 3.15, 1.12, 1.12, "rubber"), (3.2, 5.6, 1.24, 1.2, "hull"), (5.65, 5.85, 1.1, 1.1, "rubber"), (5.9, 7.1, 1.18, 1.02, "plate"), (7.1, 7.35, 0.94, 0.94, "trim"), (7.35, 8.5, 0.96, 0.7, "dark")):
            tube((x0, cy, cz), (x1, cy, cz), r0, r1, mat=mat, n=36, bevel=0.03)
        tube((1.1, cy, cz), (1.24, cy, cz), 0.84, 0.84, mat="rubber", n=36, bevel=0.0, segments=0)
        tube((0.75, cy, cz), (1.25, cy, cz), 0.08, 0.3, mat="trim", n=24)
        for k in range(12):
            a = k / 12 * math.tau
            y, z = math.cos(a), math.sin(a)
            beam((1.18, cy + y * 0.25, cz + z * 0.25), (1.18, cy + y * 0.86, cz + z * 0.86), 0.05, 0.12, mat="trim", bevel=0.0, segments=0, up=(1, 0, 0.01))
            beam((7.3, cy + y * 0.98, cz + z * 0.98), (8.62, cy + y * 0.74, cz + z * 0.74), 0.3, 0.05, mat="hull", bevel=0.01, up=(0, y, z))
            if k % 2:
                beam((3.35, cy + y * 1.23, cz + z * 1.23), (5.45, cy + y * 1.2, cz + z * 1.2), 0.42, 0.09, mat="plate", bevel=0.02, up=(0, y, z))
        tube((8.5, cy, cz), (8.53, cy, cz), 0.55, 0.55, mat="cool", n=28, bevel=0.0, segments=0)
        for x in (3.05, 5.75):
            glow((x, cy + 0.35, cz + s * 1.07), (0.09, 0.62, 0.06), "cool")
        # Tail fins
        B.hexa([V(p) for p in ((4.6, 4.3, 1.1 * s), (7.2, 4.0, 1.05 * s), (7.2, 4.0, 1.25 * s), (4.6, 4.3, 1.3 * s), (6.9, 6.5, 2.15 * s), (8.3, 6.4, 2.12 * s), (8.3, 6.4, 2.2 * s), (6.9, 6.5, 2.23 * s))], mat="plate", bevel=0.03, **kw)
        beam((6.85, 6.42, 2.2 * s), (8.35, 6.32, 2.18 * s), 0.12, 0.2, mat="accent", bevel=0.02)
        glow((8.36, 6.36, 2.18 * s), (0.05, 0.1, 0.1), "warm")
        # Manoeuvring thrusters by the nose
        p = along(-7.2)
        for k in (0, 1):
            tube((-7.35 + k * 0.32, 3.12, s * (p[1] * 0.86)), (-7.35 + k * 0.32, 3.28, s * (p[1] * 0.86 + 0.18)), 0.07, 0.11, mat="trim", n=14, bevel=0.0, segments=0)

    # Cockpit canopy: dark glass in a heavy frame
    base = [(-7.35, 3.5), (-5.6, 4.1), (-3.5, 4.55), (-2.3, 4.78)]
    crown = [(-6.55, 3.98), (-5.3, 4.72), (-3.6, 5.18), (-2.5, 5.1)]
    half = [(0.5, 0.3), (0.95, 0.55), (1.08, 0.7), (0.98, 0.72)]
    rings = [[V((bx, by - 0.12, -w)), V((bx, by - 0.12, w)), V((tx, ty, n)), V((tx, ty, -n))] for (bx, by), (tx, ty), (w, n) in zip(base, crown, half)]
    for a, b in zip(rings, rings[1:]):
        B.prism([a, b], mat="glass", bevel=0.0, segments=0, **kw)
    for r in rings:
        for i, j in ((1, 2), (2, 3), (3, 0)):
            beam(r[i], r[j], 0.13, 0.12, mat="hull", bevel=0.02, extend=0.05)
    for a, b in zip(rings, rings[1:]):
        for i in range(4):
            beam(a[i], b[i], 0.13, 0.13 if i > 1 else 0.24, mat="hull" if i > 1 else "plate", bevel=0.02)

    # Nose sensors
    box((-9.45, 2.55, 0), (0.35, 0.3, 0.62), mat="trim", bevel=0.05)
    for z in (-0.18, 0.18):
        tube((-9.6, 2.5, z), (-10.5 if z > 0 else -10.0, 2.46, z), 0.035, 0.015, mat="trim", n=10, bevel=0.0, segments=0)
        glow((-9.64, 2.62, z), (0.03, 0.08, 0.16), "white")
    # Upper deck equipment
    box((1.4, 5.02, 0), (3.2, 0.3, 1.5), mat="plate", bevel=0.07)
    box((1.6, 5.24, 0), (2.2, 0.2, 0.9), mat="dark", bevel=0.05)
    for k in range(6):
        box((0.75 + k * 0.33, 5.37, 0), (0.1, 0.08, 0.76), mat="trim", bevel=0.01)
    box((4.6, 4.98, 0), (1.5, 0.36, 1.1), mat="hull", bevel=0.08)
    tube((-0.9, 4.85, 0.75), (-0.9, 5.45, 0.75), 0.07, mat="trim", n=14)
    tube((-0.9, 5.45, 0.75), (-1.02, 5.62, 0.82), 0.12, 0.42, mat="plate", n=24, bevel=0.01)
    tube((3.4, 4.9, -0.8), (3.5, 7.2, -0.8), 0.03, 0.012, mat="trim", n=8, bevel=0.0, segments=0)
    tube((3.75, 4.9, -0.6), (3.8, 6.4, -0.6), 0.025, 0.012, mat="trim", n=8, bevel=0.0, segments=0)

    # Open doorway, lit from inside, with a ribbed ramp
    door = lambda x, y, z: (x - 0.8, y, z)
    box(door(0, 2.0, 2.05), (2.2, 1.5, 0.9), mat="plate", bevel=0.05)
    box(door(0, 2.02, 2.42), (1.7, 1.24, 0.2), mat="rubber", bevel=0.02)
    box(door(0, 2.02, 2.525), (1.36, 1.0, 0.02), mat="plate", bevel=0.0, segments=0)
    for x in (-0.4, 0.4):
        box(door(x, 2.0, 2.55), (0.46, 0.8, 0.03), mat="trim", bevel=0.01)
    glow(door(0, 2.5, 2.56), (1.2, 0.05, 0.05), "warm")
    for x in (-0.94, 0.94):
        box(door(x, 2.02, 2.56), (0.2, 1.34, 0.12), mat="hull", bevel=0.02)
        glow(door(x * 0.8, 2.02, 2.56), (0.04, 1.1, 0.04), "white")
    foot = door(0, on_ground(door(0, 0, 5.0)) + 0.06, 5.0)
    sill = door(0, 1.36, 2.5)
    beam(sill, foot, 1.5, 0.12, up=(0, 1, 0), mat="hull", bevel=0.03)
    for k in range(9):
        c = V(sill).lerp(V(foot), 0.08 + k * 0.105)
        box((c.x, c.y + 0.085, c.z), (1.24, 0.035, 0.07), mat="trim", bevel=0.005)
    for x in (-0.78, 0.78):
        up = V((x, 0.07, 0))
        beam(V(sill) + up, V(foot) + up, 0.1, 0.2, mat="plate", bevel=0.02, up=(0, 1, 0))

    # Landing legs, each reaching the ground beneath it
    for x, s in LEGS:
        knee, out = V((x, 1.75, 1.35 * s)), (x + 0.25, 2.75 * s)
        ground = on_ground((out[0], 0, out[1]))
        ankle = V((out[0], ground + 0.24, out[1]))
        box((x, 1.72, 1.35 * s), (1.5, 0.5, 0.9), mat="plate", bevel=0.06)
        middle = knee.lerp(ankle, 0.55)
        tube(knee, middle, 0.24, 0.22, mat="hull", n=20)
        tube(middle, middle.lerp(ankle, 0.12), 0.27, mat="accent", n=20)
        tube(middle, ankle, 0.13, mat="trim", n=18)
        for d in (-0.55, 0.55):
            tube((x + d, 1.6, 1.2 * s), knee.lerp(ankle, 0.8), 0.06, mat="trim", n=12)
        box((out[0], ground + 0.05, out[1]), (1.25, 0.2, 0.95), mat="dark", bevel=0.06)
        box((out[0], ground + 0.18, out[1]), (0.6, 0.14, 0.5), mat="hull", bevel=0.04)


def land_ship(at, turn, ground_at):
    """Puts the ship on the ground, level, and returns where it stands."""
    under = lambda p: ground_at(*[(V(at) + turn @ V((p[0], 0, p[2])))[k] for k in (0, 2)])
    # High enough that every leg has some length
    level = sum(under((x + 0.25, 0, 2.75 * s)) for x, s in LEGS) / 4 + 0.15
    on_ground = lambda p: under(p) - level
    print("SITE legs", [round(on_ground((x + 0.25, 0, 2.75 * s)), 2) for x, s in LEGS])
    place = Matrix.Translation((at[0], level, at[2])) @ turn
    placed(lambda: ship(on_ground), place)
    return place
