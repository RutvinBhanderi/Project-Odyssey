"""
Mission Control cockpit, modelled entirely by this script (no outside assets).

  blender -b --factory-startup --python blender/cockpit.py -- preview OUT.png [ready|opening|flight]
  blender -b --factory-startup --python blender/cockpit.py -- bake OUT_DIR

Coordinates below are the website's: metres, y up, pilot at the origin facing -z.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *  # noqa: E402,F403

# Camera stops shared with src/three/CameraController.tsx
CAMERAS.update({
    "opening": ((0.8, 2.35, 7.0), (-0.5, 1.9, -6)),
    "ready": ((0, 2.02, 3.3), (0, 1.68, -6)),
    "flight": ((0, 2.3, 1.1), (0, 1.75, -8)),
})

FL, FH = (3.5, 0.98, -3.2), (2.5, 3.35, -2.5)
SL, SH = (4.3, 1.05, 0.5), (3.2, 3.25, 0.7)
INSIDE = (0, 1.8, 1.5)
mir = lambda p, s: (p[0] * s, p[1], p[2])


def window(corners, width, chamfer, toward):
    """Layered frame: heavy outer casing, stepped lip, rubber seal."""
    c = [V(p) for p in corners]
    n = (c[1] - c[0]).cross(c[3] - c[0]).normalized()
    middle = sum(c, V()) / 4
    if n.dot(V(toward) - middle) < 0:
        n = -n

    def outline(inset, cut):
        inner = []
        for i in range(4):
            p, prev, nxt = c[i], c[i - 1], c[(i + 1) % 4]
            e1, e2 = (prev - p).normalized(), (nxt - p).normalized()
            s = inset / math.sin(e1.angle(e2))
            q = p + e1 * s + e2 * s
            inner += [q + e1 * cut, q + e2 * cut]
        return inner

    outer = outline(-0.1, 0.02)
    a, b, d = outline(width, chamfer), outline(width + 0.05, chamfer), outline(width + 0.085, chamfer * 0.97)
    B.ring(outer, a, n, 0.17, mat="hull", bevel=0.022, segments=3)
    B.ring(outline(width * 0.32, chamfer * 0.8), outline(width * 0.62, chamfer * 0.9), n, 0.195, mat="dark", bevel=0.008)
    B.ring(a, b, n, 0.105, mat="trim", bevel=0.012)
    B.ring(b, d, n, 0.05, mat="rubber", bevel=0.006)
    count = len(a)
    for i in range(count):  # fixings along the casing
        p, q, r, s = outer[i], outer[(i + 1) % count], a[i], a[(i + 1) % count]
        length = (q - p).length
        for k in range(int(length / 0.34)):
            t = (k + 0.5) / max(1, int(length / 0.34))
            m = lerp(lerp(p, q, t), lerp(r, s, t), 0.86) + n * 0.17
            B.cylinder(m, m + n * 0.012, 0.015, n=10, mat="trim", bevel=0.0, segments=0)


def shell():
    window((mir(FL, -1), FL, FH, mir(FH, -1)), 0.12, 0.2, INSIDE)
    for s in (-1, 1):
        window((mir(FL, s), mir(SL, s), mir(SH, s), mir(FH, s)), 0.12, 0.2, INSIDE)
        # Pillars over the joints
        B.beam(mir(FL, s), mir(FH, s), 0.3, 0.2, up=(s * -0.6, 0, 1), extend=0.1, mat="hull", bevel=0.035, segments=3)
        B.beam(V(mir(FL, s)) + V((-0.13 * s, 0, 0.1)), V(mir(FH, s)) + V((-0.13 * s, 0, 0.1)), 0.09, 0.08, up=(s * -0.6, 0, 1), mat="dark", bevel=0.012)
        B.beam(mir(SL, s), mir(SH, s), 0.44, 0.3, up=(-s, 0, 0), extend=0.1, mat="hull", bevel=0.045, segments=3)
        B.beam(V(mir(SL, s)) + V((-0.17 * s, 0, 0)), V(mir(SH, s)) + V((-0.17 * s, 0, 0)), 0.16, 0.06, up=(-s, 0, 0), mat="dark", bevel=0.015)

        # Side walls and sloped rear walls
        panelled(Patch(mir((3.5, 0, -3.2), s), mir((4.3, 0, 0.5), s), mir(SL, s), mir(FL, s), INSIDE), 0.5)
        panelled(Patch(mir((4.3, 0, 0.5), s), mir((4.3, 0, 9.5), s), mir((4.3, 1.1, 9.5), s), mir(SL, s), INSIDE), 0.6)
        panelled(Patch(mir(SL, s), mir((4.3, 1.1, 9.5), s), mir((3.2, 3.25, 9.5), s), mir(SH, s), INSIDE), 0.62, relief=0.035)
        for z in (2.3, 4.0, 5.7, 7.4):
            B.beam(mir((4.24, 1.0, z), s), mir((3.14, 3.27, z), s), 0.24, 0.22, up=(-s, 0, 0), extend=0.08, mat="hull", bevel=0.03, segments=3)
            B.beam(mir((4.12, 1.0, z), s), mir((3.02, 3.27, z), s), 0.08, 0.05, up=(-s, 0, 0), mat="trim", bevel=0.01)

        # Side cabinets
        B.box((3.92 * s, 0.42, 3.4), (0.72, 0.84, 5.0), mat="dark", bevel=0.03, segments=3)
        panelled(Patch(mir((3.55, 0.06, 0.95), s), mir((3.55, 0.06, 5.9), s), mir((3.55, 0.8, 5.9), s), mir((3.55, 0.8, 0.95), s), INSIDE), 0.45)
        top = Patch(mir((3.5, 0.85, 0.95), s), mir((3.5, 0.85, 5.9), s), mir((4.24, 1.0, 5.9), s), mir((4.24, 1.0, 0.95), s), INSIDE)
        panelled(top, 0.36, mats=("hull", "dark", "trim"), detail=0.9)
        B.beam(mir((3.47, 0.84, 0.95), s), mir((3.47, 0.84, 5.9), s), 0.05, 0.07, mat="trim", bevel=0.014)

        # Lights
        B.beam(mir((3.535, 0.045, 1.0), s), mir((3.535, 0.045, 5.8), s), 0.012, 0.018, mat="warm", bevel=0.0, segments=0)
        for z in (3.15, 4.85, 6.55):
            B.box(mir((3.2, 3.02, z), s), (0.05, 0.03, 0.62), rot=(0, 0, s * 0.5), mat="hull", bevel=0.01)
            B.box(mir((3.18, 2.995, z), s), (0.026, 0.02, 0.54), rot=(0, 0, s * 0.5), mat="warm", bevel=0.0, segments=0)

    panelled(Patch((-3.5, 0, -3.2), (3.5, 0, -3.2), FL, mir(FL, -1), INSIDE), 0.5)
    # Sill
    B.box((0, 0.97, -3.0), (6.9, 0.09, 0.42), rot=(0.1, 0, 0), mat="hull", bevel=0.025, segments=3)
    B.box((0, 1.022, -2.9), (6.5, 0.02, 0.1), rot=(0.1, 0, 0), mat="trim", bevel=0.006)

    # Ceiling: panel bays between converging longitudinal beams
    edges = [-1, -0.42, 0.42, 1]
    front = lambda t: (FH[0] * t, FH[1] + 0.05, FH[2])
    mid = lambda t: (SH[0] * t, 3.3, SH[2])
    back = lambda t: (3.2 * t, 3.3, 9.5)
    for a, b in zip(edges, edges[1:]):
        panelled(Patch(front(a), front(b), mid(b), mid(a), INSIDE), 0.55, relief=0.05, detail=0.95)
        panelled(Patch(mid(a), mid(b), back(b), back(a), INSIDE), 0.7, relief=0.045, detail=0.85)
    for t in (-0.42, 0.42):
        B.beam(V(front(t)) + V((0, -0.08, 0)), V(mid(t)) + V((0, -0.08, 0)), 0.24, 0.22, extend=0.05, mat="hull", bevel=0.035, segments=3)
        B.beam(V(front(t)) + V((0, -0.19, 0.1)), V(mid(t)) + V((0, -0.19, 0)), 0.1, 0.03, mat="dark", bevel=0.008)
        B.beam(V(mid(t)) + V((0, -0.08, 0)), V(back(t)) + V((0, -0.08, 0)), 0.24, 0.22, mat="hull", bevel=0.035, segments=3)
        B.beam(V(mid(t)) + V((0, -0.196, 0.4)), V(back(t)) + V((0, -0.196, 0)), 0.03, 0.012, mat="warm", bevel=0.0, segments=0)
    for z in (0.7, 2.3, 4.0, 5.7, 7.4):
        B.box((0, 3.24, z), (6.5, 0.2, 0.24), mat="hull", bevel=0.035, segments=3)
        B.box((0, 3.135, z), (6.1, 0.03, 0.1), mat="dark", bevel=0.008)
    for s in (-1, 1):  # recessed lamps above the windshield
        for x, z in ((1.75, -1.55), (2.15, -0.35)):
            B.box((x * s, 3.24, z), (0.42, 0.06, 0.15), rot=(0, s * 0.45, 0), mat="trim", bevel=0.012)
            B.box((x * s, 3.206, z), (0.34, 0.012, 0.06), rot=(0, s * 0.45, 0), mat="warm", bevel=0.0, segments=0)
    # Overhead controls
    frame = Matrix.Translation((0, 3.13, -1.15)) @ Euler((0.18, 0, 0)).to_matrix().to_4x4()
    B.box((0, 0, 0), (1.5, 0.16, 1.15), frame=frame, mat="hull", bevel=0.035, segments=3)
    B.box((0, -0.09, 0), (1.3, 0.03, 0.95), frame=frame, mat="dark", bevel=0.01)
    for i in range(13):
        for j in range(6):
            if rng.random() < 0.16:
                continue
            x, z = -0.57 + i * 0.095, -0.38 + j * 0.15
            if rng.random() < 0.3:
                B.cylinder(frame @ V((x, -0.1, z)), frame @ V((x, -0.135, z)), 0.016, n=12, mat="trim", bevel=0.0, segments=0)
            else:
                lit = rng.random()
                B.box((x, -0.11, z), (0.055, 0.02, 0.07), frame=frame, mat="warm" if lit < 0.05 else "white" if lit < 0.1 else "hull", bevel=0.003 if lit >= 0.1 else 0.0, segments=2 if lit >= 0.1 else 0)
    B.box((0, 3.05, -1.79), (1.1, 0.025, 0.02), mat="white", bevel=0.0, segments=0)
    for s in (-1, 1):  # conduits
        for k in range(3):
            x = s * (1.42 + k * 0.055)
            B.cylinder((x * 0.86, 3.23, -2.2), (x, 3.2, 0.55), 0.019, n=10, mat="rubber", bevel=0.0, segments=0)

    # Floor: plates, walkway and lit bays beside the seat
    panelled(Patch((-4.3, -0.03, 9.5), (4.3, -0.03, 9.5), (4.3, -0.03, -3.2), (-4.3, -0.03, -3.2), INSIDE), 0.7, relief=0.02, detail=0.35)
    for i, z in enumerate((1.45, 2.6, 3.75, 4.9, 6.05, 7.2)):
        B.box((0, 0.025, z), (1.9, 0.05, 1.08), mat="hull", bevel=0.016)
        for k in range(9):
            B.box((-0.72 + k * 0.18, 0.056, z), (0.07, 0.014, 0.86), mat="dark", bevel=0.003)
        for s in (-1, 1):
            B.box((1.0 * s, 0.03, z), (0.05, 0.05, 1.08), mat="trim", bevel=0.01)
            B.box((1.035 * s, 0.03, z), (0.012, 0.018, 0.9), mat="warm", bevel=0.0, segments=0)
    for s in (-1, 1):
        B.box((0.98 * s, 0.03, 0.02), (0.72, 0.06, 1.15), mat="dark", bevel=0.02)
        for a, b in (((0.6, 0.62), (0.6, -0.5)), ((0.6, -0.5), (0.72, -0.6)), ((0.72, -0.6), (1.36, -0.6))):
            B.beam((a[0] * s, 0.066, a[1]), (b[0] * s, 0.066, b[1]), 0.028, 0.012, mat="warm", bevel=0.0, segments=0)



def screen(center, right, up, w, h, kind):
    c, r, u = V(center), V(right).normalized(), V(up).normalized()
    SCREENS.append(([c - r * w / 2 - u * h / 2, c + r * w / 2 - u * h / 2, c + r * w / 2 + u * h / 2, c - r * w / 2 + u * h / 2], kind))


def console(angle, index):
    rot = Matrix.Translation((0, 0, 0.1)) @ Matrix.Rotation(-angle, 4, "Y")
    tan = math.tan(math.radians(13)) * 0.985
    side = lambda r, s, inset=0.0: s * (r * tan - inset)
    P = lambda x, r, y: rot @ V((x, y, -r))
    kw = dict(group="console")

    def wedge(profile, inset=0.0, **k):
        B.prism([[P(side(r, s, inset), r, y) for r, y in profile] for s in (-1, 1)], **{**kw, **k})

    # Pedestal, desk and screen bank
    wedge([(2.08, 0.0), (1.98, 0.62), (2.8, 0.62), (2.8, 0.0)], 0.02, mat="dark", bevel=0.01)
    wedge([(1.6, 0.655), (1.555, 0.69), (1.575, 0.742), (2.2, 0.79), (2.2, 0.6), (1.95, 0.6)], mat="hull", bevel=0.014, segments=3)
    wedge([(2.17, 0.6), (2.17, 0.8), (2.4, 1.14), (2.47, 1.165), (2.85, 1.02), (2.85, 0.6)], mat="hull", bevel=0.018, segments=3)
    wedge([(1.545, 0.688), (1.54, 0.72), (1.566, 0.748), (1.6, 0.75), (1.6, 0.7)], 0.03, mat="trim", bevel=0.006)

    # Lower front: vents, access panels, light line
    face = Patch(P(side(2.08, -1, 0.05), 2.075, 0.03), P(side(2.08, 1, 0.05), 2.075, 0.03), P(side(1.98, 1, 0.05), 1.975, 0.6), P(side(1.98, -1, 0.05), 1.975, 0.6), rot @ V((0, 0.4, 0)))
    panelled(face, 0.3, group="console", mats=("hull", "dark"), detail=0.95, relief=0.02)
    B.beam(P(-0.34, 1.93, 0.605), P(0.34, 1.93, 0.605), 0.014, 0.014, mat="warm" if index % 2 else "cool", bevel=0.0, segments=0, group="console")

    # Desk: keys, touch panel, dials
    d0, d1 = (1.6, 0.748), (2.15, 0.79)
    desk = lambda x, t, h=0.0: P(x, lerp(d0[0], d1[0], t), lerp(d0[1], d1[1], t) + h)
    plate = Patch(desk(-0.33, 0.1), desk(0.33, 0.1), desk(0.42, 0.95), desk(-0.42, 0.95), rot @ V((0, 3, -1.8)))
    plate.plate(0, 0, 1, 1, 0, 0.012, mat="dark", bevel=0.006, **kw)
    touch = rng.choice((0, 1))
    tu = (0.05, 0.42) if touch else (0.58, 0.95)
    plate.plate(tu[0], 0.14, tu[1], 0.9, 0.012, 0.024, mat="trim", bevel=0.005, **kw)
    corners = [plate.at(tu[0] + 0.02, 0.2, 0.0255), plate.at(tu[1] - 0.02, 0.2, 0.0255), plate.at(tu[1] - 0.02, 0.84, 0.0255), plate.at(tu[0] + 0.02, 0.84, 0.0255)]
    SCREENS.append((corners, 3))
    ku = (0.48, 0.95) if touch else (0.05, 0.52)
    for i in range(7):
        for j in range(5):
            u, v = lerp(*ku, (i + 0.5) / 7), 0.16 + j * 0.155
            pick = rng.random()
            mat = "warm" if pick < 0.07 else "cool" if pick < 0.17 else "white" if pick < 0.21 else "hull" if pick < 0.8 else "trim"
            lit = mat in GLOW
            plate.plate(u - 0.024, v - 0.05, u + 0.024, v + 0.05, 0.012, 0.026, mat=mat, bevel=0.0 if lit else 0.003, segments=0 if lit else 2, **kw)

    # Main display with a heavy housing
    a, b = V((0, 0.8, -2.17)), V((0, 1.14, -2.4))
    up = (b - a).normalized()
    normal = V((1, 0, 0)).cross(up).normalized()
    if normal.z < 0:
        normal = -normal
    middle = (a + b) / 2
    F = lambda x, y, h=0.0: rot @ (middle + V((x, 0, 0)) + up * y + normal * h)

    def outline(w, h, cut, lift=0.0):
        w, h = w / 2, h / 2
        return [F(x, y, lift) for x, y in ((-w + cut, -h), (w - cut, -h), (w, -h + cut), (w, h - cut), (w - cut, h), (-w + cut, h), (-w, h - cut), (-w, -h + cut))]

    n = (rot.to_3x3() @ normal)
    B.ring(outline(0.8, 0.43, 0.075), outline(0.68, 0.335, 0.045), n, 0.06, mat="hull", bevel=0.013, segments=3, **kw)
    B.ring(outline(0.68, 0.335, 0.045), outline(0.628, 0.285, 0.03), n, 0.04, mat="trim", bevel=0.007, **kw)
    B.prism([outline(0.66, 0.31, 0.03, 0.0), outline(0.66, 0.31, 0.03, 0.012)], mat="rubber", bevel=0.0, segments=0, **kw)
    r3 = rot.to_3x3()
    screen(F(0, 0, 0.0135), r3 @ V((1, 0, 0)), r3 @ up, 0.61, 0.265, index % 3)
    for s in (-1, 1):
        for k in range(5):
            y = -0.12 + k * 0.06
            mat = rng.choice(("hull", "trim", "cool", "hull", "warm") if k % 2 else ("hull", "trim", "hull"))
            lit = mat in GLOW
            q = [F(s * 0.435 + x, y + z) for x, z in ((-0.018, -0.02), (0.018, -0.02), (0.018, 0.02), (-0.018, 0.02))]
            B.hexa(q + [p + n * 0.016 for p in q], mat=mat, bevel=0.0 if lit else 0.004, segments=0 if lit else 2, **kw)

    # Heavy rib between modules
    if index < 6:
        turn = Matrix.Translation((0, 0, 0.1)) @ Matrix.Rotation(-angle - math.radians(13), 4, "Y")
        profile = [(1.53, 0.64), (1.52, 0.775), (2.1, 0.835), (2.36, 1.19), (2.5, 1.21), (2.9, 1.05), (2.9, 0.0), (2.02, 0.0), (1.92, 0.58)]
        B.prism([[turn @ V((x, y, -r)) for r, y in profile] for x in (-0.034, 0.034)], mat="hull", bevel=0.016, segments=3, **kw)
        strip = [(1.56, 0.772), (1.56, 0.79), (2.08, 0.845), (2.08, 0.82)]
        B.prism([[turn @ V((x, y, -r)) for r, y in strip] for x in (-0.012, 0.012)], mat="trim", bevel=0.004, **kw)


def seat():
    kw = dict(group="pilot")
    lean = Matrix.Translation((0, 0.56, 0.24)) @ Euler((0.13, 0, 0)).to_matrix().to_4x4()

    def pad(x0, x1, y0, y1, z, depth, mat="leather", bevel=0.035, taper=0.0):
        q = [(x0, y0), (x1, y0), (x1 - taper, y1), (x0 + taper, y1)]
        B.hexa([lean @ V((x, y, z)) for x, y in q] + [lean @ V((x, y, z + depth)) for x, y in q], mat=mat, bevel=bevel, segments=5, **kw)

    # Back shell as seen from behind
    pad(-0.33, 0.33, -0.05, 0.9, -0.05, 0.13, taper=0.045)
    pad(-0.235, 0.235, 0.06, 0.4, 0.07, 0.045, bevel=0.022)
    pad(-0.225, 0.225, 0.425, 0.78, 0.07, 0.045, bevel=0.022, taper=0.02)
    for s in (-1, 1):
        x = sorted((s * 0.285, s * 0.375))
        pad(*x, 0.02, 0.8, -0.13, 0.17, bevel=0.035, taper=0.0)
        rail = [(0.258, 0.0), (0.262, 0.5), (0.235, 0.84)]
        for (xa, ya), (xb, yb) in zip(rail, rail[1:]):
            B.beam(lean @ V((xa * s, ya, 0.105)), lean @ V((xb * s, yb, 0.105)), 0.02, 0.026, extend=0.004, mat="trim", bevel=0.005, **kw)
        for y in (0.93, 0.97):
            B.cylinder(lean @ V((0.09 * s, 0.86, 0.0)), lean @ V((0.09 * s, y, 0.0)), 0.014, n=14, mat="trim", bevel=0.0, segments=0, **kw)
        # Armrest
        B.box((0.45 * s, 0.86, -0.1), (0.13, 0.07, 0.62), mat="leather", bevel=0.026, segments=4, **kw)
        B.box((0.45 * s, 0.8, -0.1), (0.1, 0.06, 0.58), mat="hull", bevel=0.012, **kw)
        B.box((0.45 * s, 0.82, 0.225), (0.115, 0.1, 0.03), mat="trim", bevel=0.01, **kw)
        B.box((0.45 * s, 0.82, 0.243), (0.05, 0.014, 0.004), mat="cool", bevel=0.0, segments=0, **kw)
        B.beam((0.42 * s, 0.79, 0.1), (0.3 * s, 0.5, 0.12), 0.07, 0.05, mat="hull", bevel=0.012, **kw)
        B.cylinder((0.45 * s, 0.89, -0.44), (0.45 * s, 1.02, -0.47), 0.02, 0.026, n=16, mat="rubber", bevel=0.004, **kw)
    B.box((0, 0.51, 0.375), (0.2, 0.05, 0.02), mat="trim", bevel=0.006, **kw)
    pad(-0.165, 0.165, 0.925, 1.06, -0.035, 0.1, bevel=0.04, taper=0.012)
    B.box((0, 0.5, -0.08), (0.7, 0.16, 0.7), mat="leather", bevel=0.05, segments=5, **kw)
    B.box((0, 0.39, -0.05), (0.56, 0.08, 0.6), mat="hull", bevel=0.016, **kw)
    B.cylinder((0, 0.06, 0), (0, 0.38, 0), 0.1, 0.075, n=28, mat="trim", bevel=0.006, **kw)
    B.cylinder((0, 0.0, 0), (0, 0.08, 0), 0.34, 0.3, n=36, mat="hull", bevel=0.012, **kw)


def pilot():
    kw = dict(group="pilot")
    superellipsoid((0, 1.17, -0.02), (0.27, 0.32, 0.19), 2.5, wrinkle=lambda v, a: 0.012 * math.sin(v * 46 + math.sin(a * 2) * 2))
    superellipsoid((0, 1.17, 0.11), (0.2, 0.25, 0.1), 5)
    for s in (-1, 1):
        shoulder, elbow, wrist = (0.255 * s, 1.36, 0.0), (0.46 * s, 1.03, 0.07), (0.45 * s, 0.965, -0.3)
        sleeve([shoulder, (0.37 * s, 1.25, 0.03), elbow, wrist], [0.115, 0.105, 0.09, 0.066], 0.64, seed=3 + s)
        superellipsoid((0.3 * s, 1.345, 0.0), (0.125, 0.105, 0.125), 2.4, mat="suitdark", rot=(0, 0, -s * 0.7))
        a, b = V((0.345 * s, 1.285, 0.022)), V((0.372 * s, 1.24, 0.03))
        B.cylinder(a, b, 0.121, 0.12, n=36, mat="accent", bevel=0.006, **kw)
        # Cuff and glove
        c, d = V(wrist), V((0.45 * s, 0.965, -0.35))
        B.cylinder(c, d, 0.074, n=28, mat="trim", bevel=0.008, **kw)
        superellipsoid((0.45 * s, 0.97, -0.42), (0.052, 0.04, 0.08), 2.8, mat="suitdark", rows=16, cols=24)
        for k in range(4):
            x = (0.45 + (k - 1.5) * 0.024) * s
            sleeve([(x, 0.985, -0.47), (x, 0.99, -0.51), (x, 0.965, -0.53)], [0.014, 0.0135, 0.011], 0.5, mat="suitdark", rows=10, cols=10)
        sleeve([(0.14 * s, 0.66, 0.0), (0.17 * s, 0.67, -0.3), (0.18 * s, 0.64, -0.58), (0.18 * s, 0.36, -0.66), (0.18 * s, 0.14, -0.7)], [0.135, 0.125, 0.11, 0.1, 0.09], 0.55, seed=9 + s)
        superellipsoid((0.18 * s, 0.07, -0.77), (0.075, 0.07, 0.15), 3, mat="suitdark", rows=14, cols=24)

    # Collar
    for y, r, h, mat in ((1.445, 0.185, 0.03, "suitdark"), (1.478, 0.172, 0.03, "trim"), (1.508, 0.165, 0.022, "shell")):
        B.cylinder((0, y, -0.01), (0, y + h, -0.01), r, r * 0.98, n=48, mat=mat, bevel=0.007, segments=3, **kw)

    helmet(V((0, 1.7, -0.02)), kw)
    hose = [(0.03, 1.55, 0.17), (0.1, 1.5, 0.21), (0.17, 1.42, 0.16)]
    for s in (-1, 1):
        sleeve([(x * s, y, z) for x, y, z in hose], [0.017, 0.017, 0.017], 0.5, mat="rubber", rows=26, cols=12)


shell()
for index in range(7):
    console(math.radians(-78 + index * 26), index)
seat()
pilot()

OBJECTS = finish()
print("TRIS", {k: sum(len(p.vertices) - 2 for p in o.data.polygons) for k, o in OBJECTS.items()})

light("SUN", "sun", (9, 6.2, -8.5), (0, 0.6, 0), (1.0, 0.72, 0.47), 7.5, angle=0.02)
# Light reflected from the planet fills the windshield
light("AREA", "planet", (3, 0.6, -9), (0, 1.6, 0), (0.5, 0.72, 1.0), 900, shape="RECTANGLE", size=13, size_y=5)
light("AREA", "cabin", (0, 3.0, 4.6), (0, 0.8, 0.5), (0.75, 0.86, 1.0), 85, shape="RECTANGLE", size=2.2, size_y=1.6)
world = bpy.data.worlds.new("w")
world.use_nodes = True
world.node_tree.nodes["Background"].inputs[0].default_value = (0.05, 0.1, 0.2, 1)
world.node_tree.nodes["Background"].inputs[1].default_value = 0.35
scene.world = world
setup_render(0.35)

if ARGS[0] == "preview":
    preview(ARGS[1], ARGS[2] if len(ARGS) > 2 else "ready")
else:
    from bake import bake_scene

    a, b, c = (V(CAMERAS[k][0]) for k in ("opening", "ready", "flight"))
    bake_scene(
        OBJECTS, os.path.abspath(ARGS[1]), {"shell": 4096, "console": 4096, "pilot": 2048}, {"shell": 72, "console": 72, "pilot": 160},
        [a, b, c, (0, 2.3, -0.6), (0, 2.3, -2.2), a.lerp(b, 0.35), a.lerp(b, 0.7)], "ready", "cockpit", QUICK="quick" in ARGS,
    )
