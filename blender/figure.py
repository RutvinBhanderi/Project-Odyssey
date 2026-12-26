"""The standing astronaut, shared by every scene after the cockpit."""
from common import *  # noqa: F403


def explorer():
    """The same suit as the pilot, standing, with a life-support pack."""
    kw = dict(group="explorer")
    ell = lambda *a, **k: superellipsoid(*a, group="explorer", **k)
    tube = lambda *a, **k: sleeve(*a, group="explorer", **k)
    for s in (-1, 1):
        step_ = 0.05 * s
        tube([(0.105 * s, 0.98, 0), (0.135 * s, 0.72, -0.02), (0.15 * s, 0.5, -0.015 + step_), (0.165 * s, 0.3, 0.02 + step_), (0.17 * s, 0.13, 0.02 + step_)], [0.15, 0.128, 0.106, 0.102, 0.092], 0.52, seed=20 + s)
        ell((0.151 * s, 0.515, -0.035 + step_), (0.104, 0.095, 0.105), 2.6, mat="suitdark", rows=18, cols=28)
        ell((0.17 * s, 0.075, -0.035 + step_), (0.078, 0.082, 0.16), 3, mat="suitdark", rows=16, cols=28)
        B.cylinder((0.17 * s, 0.15, 0.02 + step_), (0.17 * s, 0.2, 0.02 + step_), 0.105, n=30, mat="trim", bevel=0.008, **kw)
        shoulder, elbow, wrist = (0.25 * s, 1.41, 0.0), (0.375 * s, 1.13, 0.045), (0.4 * s, 0.9, -0.06)
        tube([shoulder, (0.335 * s, 1.28, 0.02), elbow, wrist], [0.115, 0.106, 0.092, 0.07], 0.66, seed=30 + s)
        ell((0.285 * s, 1.4, 0.0), (0.12, 0.105, 0.125), 2.4, mat="suitdark", rot=(0, 0, -s * 0.6))
        B.cylinder((0.325 * s, 1.31, 0.016), (0.342 * s, 1.262, 0.022), 0.118, n=36, mat="accent", bevel=0.006, **kw)
        B.cylinder(wrist, (0.402 * s, 0.855, -0.085), 0.078, n=28, mat="trim", bevel=0.008, **kw)
        ell((0.402 * s, 0.8, -0.1), (0.04, 0.075, 0.055), 2.7, mat="suitdark", rows=16, cols=24)
        for k in range(4):
            z = -0.1 + (k - 1.5) * 0.025
            tube([(0.402 * s, 0.755, z), (0.4 * s, 0.71, z - 0.004), (0.385 * s, 0.68, z - 0.006)], [0.0145, 0.014, 0.011], 0.5, mat="suitdark", rows=10, cols=10)
        # Pack straps and side pouches
        tube([(0.155 * s, 1.5, 0.16), (0.165 * s, 1.545, 0.03), (0.16 * s, 1.44, -0.15)], [0.032, 0.032, 0.032], 0.5, mat="suitdark", rows=20, cols=12)
        B.box((0.215 * s, 1.06, 0.06), (0.06, 0.13, 0.14), mat="suitdark", bevel=0.016, segments=3, **kw)
        # Thigh pouch on a strap
        B.cylinder((0.131 * s, 0.745, -0.018), (0.13 * s, 0.785, -0.017), 0.139, n=36, mat="suitdark", bevel=0.008, **kw)
        B.box((0.272 * s, 0.765, -0.005), (0.07, 0.17, 0.13), rot=(0, 0, s * 0.06), mat="suitdark", bevel=0.018, segments=3, **kw)
        B.box((0.31 * s, 0.81, -0.005), (0.02, 0.06, 0.12), rot=(0, 0, s * 0.06), mat="suitdark", bevel=0.008, **kw)
    ell((0, 0.99, 0), (0.205, 0.145, 0.165), 2.5, wrinkle=lambda v, a: 0.02 * math.sin(v * 30 + math.sin(a * 3) * 2))
    ell((0, 1.26, 0), (0.262, 0.29, 0.19), 2.6, wrinkle=lambda v, a: 0.012 * math.sin(v * 46 + math.sin(a * 2) * 2))
    ell((0, 1.075, 0), (0.232, 0.04, 0.185), 3.5, mat="suitdark", rows=12)

    # Life-support pack
    B.box((0, 1.27, 0.26), (0.42, 0.56, 0.2), mat="shell", bevel=0.045, segments=4, **kw)
    B.box((0, 1.6, 0.225), (0.34, 0.12, 0.15), mat="suitdark", bevel=0.03, segments=3, **kw)
    B.box((0, 1.33, 0.37), (0.31, 0.29, 0.035), mat="shell", bevel=0.014, segments=3, **kw)
    B.box((0, 1.09, 0.37), (0.33, 0.12, 0.05), mat="suitdark", bevel=0.016, segments=3, **kw)
    B.box((-0.085, 1.4, 0.392), (0.1, 0.085, 0.016), mat="rubber", bevel=0.006, **kw)
    B.box((-0.085, 1.4, 0.402), (0.08, 0.065, 0.004), mat="cool", bevel=0.0, segments=0, **kw)
    for y in (1.43, 1.4, 1.37):
        B.box((0.08, y, 0.392), (0.09, 0.012, 0.012), mat="suitdark", bevel=0.003, **kw)
    B.box((0, 1.27, 0.392), (0.26, 0.012, 0.012), mat="trim", bevel=0.003, **kw)
    for x in (-0.1, 0.0, 0.1):
        B.cylinder((x, 1.09, 0.392), (x, 1.09, 0.405), 0.022, n=18, mat="trim", bevel=0.003, **kw)
    B.box((0, 0.97, 0.24), (0.36, 0.06, 0.16), mat="suitdark", bevel=0.02, segments=3, **kw)
    for s in (-1, 1):
        B.cylinder((0.225 * s, 1.08, 0.27), (0.225 * s, 1.46, 0.27), 0.05, n=24, mat="trim", bevel=0.012, segments=3, **kw)
        B.box((0.19 * s, 1.27, 0.365), (0.02, 0.44, 0.02), mat="accent", bevel=0.005, **kw)
    B.cylinder((0.14, 1.64, 0.22), (0.14, 1.93, 0.25), 0.006, n=8, mat="trim", bevel=0.0, segments=0, **kw)

    for y, r, h, mat in ((1.5, 0.185, 0.03, "suitdark"), (1.532, 0.172, 0.03, "trim"), (1.56, 0.165, 0.022, "shell")):
        B.cylinder((0, y, -0.01), (0, y + h, -0.01), r, r * 0.98, n=48, mat=mat, bevel=0.007, segments=3, **kw)
    helmet(V((0, 1.75, -0.02)), kw)


def placed(build, matrix):
    before = {k: len(bm.verts) for k, bm in B.meshes.items()}
    build()
    for key, bm in B.meshes.items():
        bm.verts.ensure_lookup_table()
        for v in bm.verts[before.get(key, 0):]:
            v.co = matrix @ v.co
