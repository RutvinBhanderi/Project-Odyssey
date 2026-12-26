"""
Planet Origin landing site: terrain, sky, landed ship and astronaut (all original).

  blender -b --factory-startup --python blender/surface.py -- preview OUT.png [arrival descent high]
  blender -b --factory-startup --python blender/surface.py -- bake OUT_DIR [quick]

Website coordinates: metres, y up, the visitor ends at the origin facing -z.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *  # noqa: E402,F403
from fields import fbm, step  # noqa: E402
from figure import explorer, placed  # noqa: E402
from lander import land_ship  # noqa: E402
from landscape import *  # noqa: E402,F403

DRAFT = ARGS[0] == "preview" or "quick" in ARGS
SUN_YAW, SUN_ELEVATION = rad(-13), rad(7.5)
PLANET_YAW, PLANET_ELEVATION, PLANET_SIZE = rad(27), rad(21), rad(15.5)


SUN = direction(SUN_YAW, SUN_ELEVATION)


# --------------------------------------------------------------------- terrain
SHIP = (13.5, 0, -46)


def height(x, z):
    x, z = np.asarray(x, np.float32), np.asarray(z, np.float32)
    h = natural(x, z)
    # A level shelf where the ship came down
    shelf = float(natural(np.float32([SHIP[0] - 3]), np.float32([SHIP[2] + 1]))[0])
    return h + (shelf + (h - shelf) * 0.12 - h) * (1 - step(9, 19, np.hypot(x - SHIP[0], z - SHIP[2])))


def natural(x, z):
    r = np.hypot(x, z)
    yaw = np.arctan2(x, -z)
    p = lambda s, k=0.0: np.stack([x / s + 50 + k, np.full_like(x, 3.7 + k), z / s + 50 + k])
    ridged = lambda s, k, o: (1 - np.abs(fbm(p(s, k), o) * 2 - 1)) ** 2
    # Keep the view towards the sun open; raise rock on the right.
    valley = 1 - 0.72 * np.exp(-(((yaw - SUN_YAW) / rad(15)) ** 2))
    right = np.exp(-(((yaw - rad(38)) / rad(17)) ** 2)) * step(16, 48, r) * (1 - step(120, 260, r))
    left = np.exp(-(((yaw + rad(46)) / rad(16)) ** 2)) * step(14, 40, r) * (1 - step(120, 260, r))
    calm = step(4, 16, r)
    h = (fbm(p(5.5), 6) - 0.5) * 0.5 * (0.3 + 0.7 * calm) + (fbm(p(0.8, 4), 5) - 0.5) * 0.1
    h += (fbm(p(26, 7), 6) - 0.5) * 4.5 * step(12, 70, r)
    crag = ridged(17, 2, 8)
    h += (right * 11 + left * 7) * (0.25 + crag)
    h += ridged(150, 9, 9) * 52 * step(130, 620, r) * valley
    far = ridged(900, 5, 10)
    h += far * 520 * step(650, 2300, r) * (0.35 + 0.65 * valley)
    return h


COLUMNS, ROWS = (700, 430) if DRAFT else (1300, 800)


# ------------------------------------------------------------------------- sky
PLANET_PIXELS = None


def sky(d, detail=True, sun_disc=False):
    """Colour of the sky in each direction (3 x N, site axes)."""
    e = np.arcsin(np.clip(d[1], -1, 1))
    up = np.clip(e, 0, None)
    near_sun = (d * SUN[:, None]).sum(0)
    angle = np.arccos(np.clip(near_sun, -1, 1))
    flat = np.stack([d[0], d[2]]) / (np.hypot(d[0], d[2]) + 1e-6)
    toward = np.clip(flat[0] * math.sin(SUN_YAW) - flat[1] * math.cos(SUN_YAW), -1, 1)
    side = np.arccos(toward)
    c = lambda *v: np.array(v, np.float32)[:, None]
    mix = lambda a, b, t: a * (1 - t) + b * t
    zenith, middle = c(0.018, 0.055, 0.14), c(0.075, 0.17, 0.33)
    horizon = mix(c(0.95, 0.4, 0.14), c(0.3, 0.24, 0.29), step(0.05, 1.5, side))
    band = mix(c(0.62, 0.36, 0.24), c(0.19, 0.23, 0.34), step(0.0, 1.3, side))
    color = mix(horizon, band, step(0.0, 0.16, up))
    color = mix(color, middle, step(0.08, 0.36, up))
    color = mix(color, zenith, step(0.3, 1.05, up))
    color = color + c(1.0, 0.42, 0.13) * (0.75 * np.exp(-angle / 0.11) + 0.3 * np.exp(-angle / 0.36))
    if detail:
        yaw = np.arctan2(d[0], -d[2])
        q = np.stack([yaw * 3.2 + 30, up * 30 + 30, yaw * 0.0 + 4.4]).astype(np.float32)
        warp = fbm(q * 1.7 + 9, 5)
        streak = step(0.54, 0.76, fbm(q + warp * 1.6, 8)) * step(0.02, 0.07, up) * (1 - step(0.2, 0.44, up))
        glow = mix(c(1.5, 0.62, 0.3), c(0.42, 0.36, 0.42), step(0.1, 1.0, angle))
        color = mix(color, glow, streak * 0.55)
        # Faint stars, only where the sky is dark
        cell = np.floor(np.stack([yaw * 210, e * 210])).astype(np.int64)
        spark = ((cell[0] * 73856093 ^ cell[1] * 19349663) % 10007) / 10007.0
        color = color + (spark > 0.9965) * step(0.35, 0.8, up) * 0.35
        color = planet(d, color, up)
    if sun_disc:
        color = color + c(26, 15, 7) * (1 - step(0.0125, 0.0155, angle))
    return np.where(e > -0.02, color, color * 0.6)


def planet(d, color, up):
    center = direction(PLANET_YAW, PLANET_ELEVATION)
    right = np.array([math.cos(PLANET_YAW), 0, math.sin(PLANET_YAW)], np.float32)
    top = np.cross(right, center)
    facing = (d * center[:, None]).sum(0)
    k = math.tan(PLANET_SIZE)
    a = (d * right[:, None]).sum(0) / np.maximum(facing, 0.05) / k
    b = (d * top[:, None]).sum(0) / np.maximum(facing, 0.05) / k
    rr = a * a + b * b
    inside = (facing > 0) & (rr < 1)
    n = np.stack([a, b, np.sqrt(np.clip(1 - rr, 0, 1))])
    light = np.array([-0.83, 0.02, 0.56], np.float32)[:, None]
    lit = step(-0.08, 0.85, (n * light).sum(0))
    p = n.astype(np.float32) * 1.4 + 20
    warp = np.stack([fbm(p * 1.7 + s, 5) for s in (0, 5.2, 9.1)])
    ground = fbm(p * 2.6 + warp * 1.6, 9)
    cloud = step(0.53, 0.8, fbm(p * np.array([[2.0], [4.6], [2.0]], np.float32) + warp * 3.6, 9))
    land = np.array([[0.2], [0.17], [0.17]], np.float32) * step(0.45, 0.6, ground) + np.array([[0.05], [0.085], [0.14]], np.float32)
    surface = land * (1 - cloud * 0.8) + np.array([[0.6], [0.6], [0.63]], np.float32) * cloud * 0.62
    rim = np.clip(1 - n[2], 0, 1) ** 4
    body = surface * np.array([[1.0], [0.88], [0.8]], np.float32) * lit * 0.95 + np.array([[0.3], [0.42], [0.6]], np.float32) * rim * lit
    edge = 1 - step(0.985, 1.0, np.sqrt(np.clip(rr, 0, 2)))
    out = color * (1 - 0.6 * edge * inside) + body * edge * inside * step(0.0, 0.3, up)
    outer = np.exp(-np.clip(np.sqrt(rr) - 1, 0, None) / 0.035) * (~inside) * (facing > 0)
    where = step(-0.35, 0.8, (np.stack([a, b, a * 0]) / np.maximum(np.sqrt(rr), 1e-3) * light).sum(0))
    return out + np.array([[0.4], [0.5], [0.66]], np.float32) * outer * where * 0.55 * step(0.0, 0.3, up)


# ------------------------------------------------------------------- materials
WORLD_IMAGE = paint("world", 2048, 1024, everywhere, sky)


GROUND = ground_material("ground", (0.2, 0.128, 0.09), (0.075, 0.056, 0.048), (0.6, 0.93))
ROCK = ground_material("rock", (0.17, 0.115, 0.085), (0.062, 0.05, 0.046), (0.35, 1.0))
for m in (GROUND, ROCK, *MAT.values()):
    add_haze(m, WORLD_IMAGE)


# ----------------------------------------------------------------------- rocks
def rocks():
    r = np.random.default_rng(21)
    items = []
    while len(items) < 520:  # scattered stones
        yaw, distance = r.uniform(-1.15, 1.15), 2.6 * (120 / 2.6) ** r.random()
        x, z = math.sin(yaw) * distance, -math.cos(yaw) * distance
        size = (0.035 + 0.3 * r.random() ** 4) * (1 + distance / 11)
        if abs(x) < 1.3 and -9 < z < 0 and size > 0.05:
            continue
        if math.hypot(x - SHIP[0], z - SHIP[2]) < 12:
            continue
        items.append((x, z, size, 2 if size / distance < 0.03 else 3))
    for x, z, size in ((3.9, -8.2, 0.62), (5.4, -10.5, 1.15), (7.6, -13, 1.9), (3.1, -11.5, 0.42), (-4.4, -9.5, 0.7), (-6.6, -12.5, 1.5), (-9.5, -17, 2.4), (11, -19, 2.7), (2.2, -5.6, 0.2), (-1.9, -5.0, 0.16), (-2.7, -6.6, 0.3), (19.5, -26, 3.6), (-15, -27, 3.2)):
        items.append((x, z, size, 4))
    return rock_mesh(items, r, height, ROCK)


ground_at = lambda x, z: float(height([x], [z])[0])
EXPLORER = (0.0, 0, -4.9)
SHIP_TURN = Matrix.Rotation(rad(24), 4, "Y")
SHIP_PLACE = land_ship(SHIP, SHIP_TURN, ground_at)
placed(explorer, Matrix.Translation((EXPLORER[0], ground_at(EXPLORER[0], EXPLORER[2]) + 0.01, EXPLORER[2])) @ Matrix.Rotation(rad(9), 4, "Y"))

OBJECTS = finish()
OBJECTS["terrain"] = polar(height, COLUMNS, ROWS)
OBJECTS["terrain"].data.materials.append(GROUND)
OBJECTS["rocks"] = rocks()

eye = ground_at(0, 0) + 1.3
# From beside the astronaut, over the rocks and up the ramp. Matches BOARDING in CameraController.tsx.
BOARDING = [((1.7, 2.0, -4.5), (3, 2.6, -14)), ((5, 4, -14), (10, 3.4, -30)), ((10, 5.2, -25), (13.5, 3.8, -42)), ((14.3, 4.9, -34), (13.7, 3.85, -43.5)), ((14.9, 4.1, -40), (13.7, 3.85, -44))]
CAMERAS.update({f"board{i}": stop for i, stop in enumerate(BOARDING)})
CAMERAS.update({
    "arrival": ((0, eye, 0), (0, eye + 0.75, -10)),
    "descent": ((-1.5, 17, 16), (1.5, 9, -40)),
    "high": ((-5, 72, 60), (3, 38, -60)),
    # Close views for checking detail
    "ship": ((4.5, eye + 3.2, -31), (SHIP[0] - 0.5, ground_at(SHIP[0], SHIP[2]) + 3, SHIP[2])),
    "suit": ((0.35, eye + 0.1, -2.6), (0, eye - 0.25, EXPLORER[2])),
})
print("SITE door", [round(c, 2) for c in SHIP_PLACE @ V((-0.8, 2.05, 2.5))], "ramp foot", [round(c, 2) for c in SHIP_PLACE @ V((-0.8, 0, 5.0))])
print("SITE ground", ground_at(0, 0), "eye", eye, "explorer", ground_at(EXPLORER[0], EXPLORER[2]))

light("SUN", "sun", SUN * 100, (0, 0, 0), (1.0, 0.56, 0.28), 8.5, angle=0.012)
# Light the ship throws on itself and the ground
for name, at, color, energy, size in (
    ("door", (-0.8, 2.35, 3.05), (1.0, 0.55, 0.25), 150, 0.2), ("belly", (-3.0, 1.25, 0), (1.0, 0.6, 0.32), 260, 0.8),
    ("belly aft", (3.4, 1.25, 0), (1.0, 0.6, 0.32), 260, 0.8), ("engine", (9.6, 2.7, 4.75), (0.16, 0.5, 1.0), 110, 0.5),
):
    place = SHIP_PLACE @ V(at)
    light("POINT", name, place, place - V((0, 1, 0)), color, energy, shadow_soft_size=size)
world = bpy.data.worlds.new("w")
world.use_nodes = True
nodes = world.node_tree.nodes
environment = nodes.new("ShaderNodeTexEnvironment")
environment.image = WORLD_IMAGE
world.node_tree.links.new(environment.outputs[0], nodes["Background"].inputs[0])
nodes["Background"].inputs[1].default_value = 1.0
scene.world = world
setup_render(0.75)

if ARGS[0] == "preview":
    for view in ARGS[2:] or ["arrival"]:
        preview(ARGS[1].replace(".png", f"_{view}.png"), view)
else:
    from bake import bake_scene

    quick = "quick" in ARGS
    width = 1536 if quick else 4096
    OBJECTS["sky"] = dome()
    a, b, c = (V(CAMERAS[k][0]) for k in ("high", "descent", "arrival"))
    bake_scene(
        OBJECTS, os.path.abspath(ARGS[1]), {"terrain": 4096, "rocks": 4096, "ship": 4096, "explorer": 2048},
        {"terrain": 48, "rocks": 64, "ship": 96, "explorer": 160}, [a, a.lerp(b, 0.5), b, b.lerp(c, 0.5), b.lerp(c, 0.8), c, *(at for at, _ in BOARDING)], "arrival", "surface",
        QUICK=quick, precision=21, fixed={"terrain": polar(height, 260, 210, light=True)}, extra={"sky": paint("sky", width, width * 66 // 168 // 2 * 2, window_on_sky, sky, sun_disc=True)},
    )
