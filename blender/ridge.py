"""
Next Destination: a cold ridge under a great galaxy, the astronaut and the ship ready to leave (all original).

  blender -b --factory-startup --python blender/ridge.py -- preview OUT.png [arrival high ...]
  blender -b --factory-startup --python blender/ridge.py -- bake OUT_DIR [quick]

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
GALAXY_YAW, GALAXY_ELEVATION, GALAXY_SIZE = rad(-3), rad(17.5), rad(33)
GALAXY = direction(GALAXY_YAW, GALAXY_ELEVATION)
SHIP = (10.8, 0, -34)
EXPLORER = (-0.55, 0, -4.9)


# --------------------------------------------------------------------- terrain
def natural(x, z):
    r = np.hypot(x, z)
    p = lambda s, k=0.0: np.stack([x / s + 50 + k, np.full_like(x, 3.7 + k), z / s + 50 + k])
    ridged = lambda s, k, o: (1 - np.abs(fbm(p(s, k), o) * 2 - 1)) ** 2
    h = (fbm(p(5.5, 3), 6) - 0.5) * 0.5 * (0.3 + 0.7 * step(4, 16, r)) + (fbm(p(0.8, 4), 5) - 0.5) * 0.1
    # The ridge is a shelf. It ends just past the astronaut, and further out where the ship stands.
    edge = 8.5 + 41 * step(1.5, 7.5, x) + (fbm(p(7, 12), 5) - 0.5) * 7
    past = -z - edge
    crag = ridged(13, 2, 8)
    h += np.exp(-((past + 0.6) / 1.5) ** 2) * (crag - 0.35) * 0.9
    drop = step(0, 26, past)
    cliff = 1 - step(15, 90, past)
    h -= drop * (34 + 36 * lerp(0.6, 1 - crag, cliff)) + step(20, 320, past) * 110
    # Mountains across the valley, lower than the ridge except for a few peaks
    rough = (fbm(p(90, 6), 7) - 0.5) * 26 * step(150, 600, r)
    h += (ridged(620, 9, 6) * 135 + rough) * step(120, 560, r) * step(0, 60, past)
    h += (ridged(1900, 5, 7) * 330 + (fbm(p(330, 2), 6) - 0.5) * 80) * step(600, 2100, r)
    return h - r * r / 90000


def height(x, z):
    x, z = np.asarray(x, np.float32), np.asarray(z, np.float32)
    h = natural(x, z)
    return h * (1 - (1 - step(9, 17, np.hypot(x - SHIP[0], z - SHIP[2]))) * 0.9)


COLUMNS, ROWS = (700, 430) if DRAFT else (1300, 800)
ground_at = lambda x, z: float(height([x], [z])[0])


# ------------------------------------------------------------------------- sky
def sky(d, detail=True):
    """Colour of the sky in each direction (3 x N, site axes)."""
    up = np.clip(np.arcsin(np.clip(d[1], -1, 1)), 0, None)
    c = lambda *v: np.array(v, np.float32)[:, None]
    mix = lambda a, b, t: a * (1 - t) + b * t
    angle = np.arccos(np.clip((d * GALAXY[:, None]).sum(0), -1, 1))
    color = mix(c(0.02, 0.042, 0.085), c(0.0045, 0.0105, 0.025), step(0.0, 0.3, up))
    color = mix(color, c(0.002, 0.005, 0.013), step(0.25, 1.0, up))
    color = color + c(0.05, 0.085, 0.16) * (np.exp(-angle / 0.3) * 0.22 + np.exp(-up / 0.045) * np.exp(-angle / 0.7) * 0.75)
    if detail:
        color = color + galaxy(d) * (0.35 + 0.65 * step(0.0, 0.16, up))
    return color


def galaxy(d):
    right = np.array([math.cos(GALAXY_YAW), 0, math.sin(GALAXY_YAW)], np.float32)
    top = np.cross(right, GALAXY)
    facing = np.maximum((d * GALAXY[:, None]).sum(0), 0.05)
    a = (d * right[:, None]).sum(0) / facing / math.tan(GALAXY_SIZE)
    b = (d * top[:, None]).sum(0) / facing / math.tan(GALAXY_SIZE)
    front = step(0.05, 0.3, (d * GALAXY[:, None]).sum(0))
    roll = rad(24)
    a, b = a * math.cos(roll) + b * math.sin(roll), -a * math.sin(roll) + b * math.cos(roll)
    bulge = np.sqrt(a * a + (b / 0.72) ** 2)
    b = b / 0.4  # seen at an angle
    at = np.stack([a, b, np.full_like(a, 0.37)]).astype(np.float32)
    wx, wy = (fbm(at * 3.4 + k, 6) - 0.5 for k in (20, 31))
    a2, b2 = a + wx * 0.1, b + wy * 0.1
    r = np.sqrt(a2 * a2 + b2 * b2) + 1e-4
    turn = np.arctan2(b2, a2)
    wind = 2 * turn + 7.5 * np.log(r + 0.09)
    phase = lambda shift: 0.5 + 0.5 * np.cos(wind + shift)
    # Fainter arms between the two main ones
    minor = 0.5 + 0.5 * np.cos(2 * wind + 1.1)
    # Detail is drawn out along the arms
    swirl = np.stack([np.cos(wind / 2) * 2.2, np.sin(wind / 2) * 2.2, np.log(r + 0.06) * 3.2]).astype(np.float32)
    clumps = fbm(swirl * 2.4 + at * 5 + 40, 8)
    fine = fbm(at * 46 + 70, 6)
    fade = np.exp(-r / 0.3) * (1 - step(0.8, 1.25, r))
    arms = (phase(0.0) ** 3 + 0.22 * minor ** 2) * (0.12 + 2.0 * step(0.4, 0.72, clumps)) * (0.35 + 1.5 * step(0.42, 0.74, fine))
    lanes = fbm(swirl * 3.1 + at * 9 + 90, 8)
    dust = np.clip((phase(1.0) ** 4 + 0.35 * minor) * step(0.42, 0.6, lanes) * 1.5, 0, 1) * step(0.04, 0.12, r) * (1 - step(0.75, 1.1, r))
    c = lambda *v: np.array(v, np.float32)[:, None]
    warm = step(0.05, 0.42, r)
    tint = c(1.0, 0.66, 0.38) * (1 - warm) + c(0.26, 0.47, 1.0) * warm
    light = tint * (fade * (0.2 + 3.2 * arms))
    nursery = step(0.62, 0.74, fbm(at * 26 + 130, 5)) * phase(0.2) ** 3 * step(0.16, 0.28, r) * fade
    light = light + c(1.0, 0.22, 0.4) * nursery * 1.3
    light = light * (1 - dust * c(0.78, 0.87, 0.94))
    light = light + c(1.0, 0.7, 0.4) * (1.9 * np.exp(-((bulge / 0.045) ** 1.1)) + 0.42 * np.exp(-bulge / 0.1)) * (1 - 0.65 * dust)
    # Single stars, thickest along the arms
    for size, gain in ((620, 1.0), (330, 1.9)):
        cell = np.floor(np.stack([a, b * 0.4]) * size)
        at_random = lambda k: np.modf(np.abs(np.sin(cell[0] * (12.9898 + k) + cell[1] * (78.233 + k)) * 43758.547))[0]
        inside = np.stack([a, b * 0.4]) * size - cell - 0.5
        dot = np.clip(1 - np.hypot(*inside) / 0.5, 0, 1)
        lit = at_random(0) > 0.991 - 0.1 * np.clip(fade * (0.3 + 1.6 * arms), 0, 1)
        light = light + (c(0.75, 0.86, 1.0) * (1 - 0.5 * dust)) * lit * dot * at_random(3.1) ** 4 * gain * 1.1
    return light * front * 0.85


# ------------------------------------------------------------------- materials
WORLD_IMAGE = paint("world", 2048, 1024, everywhere, sky)
AIR_IMAGE = paint("air", 1024, 512, everywhere, sky, detail=False)
GROUND = ground_material("ground", (0.17, 0.18, 0.2), (0.05, 0.054, 0.062), (0.55, 0.92))
ROCK = ground_material("rock", (0.13, 0.138, 0.155), (0.045, 0.049, 0.057), (0.35, 1.0))
for m in (GROUND, ROCK, *MAT.values()):
    add_haze(m, AIR_IMAGE, 900)


def rocks():
    r = np.random.default_rng(8)
    items = []
    while len(items) < 380:
        yaw, distance = r.uniform(-1.15, 1.15), 2.6 * (60 / 2.6) ** r.random()
        x, z = math.sin(yaw) * distance, -math.cos(yaw) * distance
        size = (0.035 + 0.28 * r.random() ** 4) * (1 + distance / 11)
        if (abs(x + 0.4) < 1.2 and -9 < z < 0 and size > 0.05) or math.hypot(x - SHIP[0], z - SHIP[2]) < 11 or ground_at(x, z) < -2:
            continue
        items.append((x, z, size, 2 if size / distance < 0.03 else 3))
    for x, z, size in ((3.4, -7.4, 0.5), (4.6, -9.4, 0.85), (-3.7, -7.3, 0.75), (-5.6, -8.0, 1.5), (-2.6, -7.9, 0.35), (1.7, -7.7, 0.24), (-9, -9.5, 2.2), (2.6, -5.4, 0.17), (-2.3, -4.9, 0.15)):
        items.append((x, z, size, 4))
    return rock_mesh(items, r, height, ROCK)


SHIP_PLACE = land_ship(SHIP, Matrix.Rotation(rad(-66), 4, "Y"), ground_at)
placed(explorer, Matrix.Translation((EXPLORER[0], ground_at(EXPLORER[0], EXPLORER[2]) + 0.01, EXPLORER[2])) @ Matrix.Rotation(rad(-6), 4, "Y"))

OBJECTS = finish()
OBJECTS["terrain"] = polar(height, COLUMNS, ROWS)
OBJECTS["terrain"].data.materials.append(GROUND)
OBJECTS["rocks"] = rocks()

eye = ground_at(0, 0) + 1.3
# Matches RIDGE in CameraController.tsx.
CAMERAS.update({
    "arrival": ((0, eye, 0), (1.2, eye + 0.95, -10)),
    "middle": ((-1.4, eye + 3.2, 7.5), (0.6, eye + 2.0, -14)),
    "high": ((-3.6, eye + 9.0, 17), (1.6, eye + 7.0, -30)),
    "ship": ((3.2, eye + 0.6, -17), (SHIP[0], ground_at(SHIP[0], SHIP[2]) + 3, SHIP[2])),
})
print("SITE ground", ground_at(0, 0), "eye", eye, "ship", ground_at(SHIP[0], SHIP[2]))
print("SITE engines", [[round(c, 2) for c in SHIP_PLACE @ V((8.6, 2.85, z))] for z in (-4.75, 4.75)])

light("SUN", "galaxy", GALAXY * 100, (0, 0, 0), (0.62, 0.78, 1.0), 1.5, angle=0.5)
light("SUN", "fill", (-60, 40, 45), (0, 0, 0), (0.5, 0.66, 1.0), 0.16, angle=1.2)
for name, at, color, energy, size in (
    ("door", (-0.8, 2.35, 3.05), (1.0, 0.55, 0.25), 190, 0.2), ("ramp", (-0.8, 2.4, 5.0), (1.0, 0.6, 0.3), 90, 0.4),
    ("belly", (-3.0, 1.25, 0), (1.0, 0.6, 0.32), 170, 0.8), ("belly aft", (3.4, 1.25, 0), (1.0, 0.6, 0.32), 170, 0.8),
    ("engine left", (9.8, 2.7, 4.75), (0.16, 0.5, 1.0), 240, 0.5), ("engine right", (9.8, 2.7, -4.75), (0.16, 0.5, 1.0), 240, 0.5),
):
    place = SHIP_PLACE @ V(at)
    light("POINT", name, place, place - V((0, 1, 0)), color, energy, shadow_soft_size=size)
world = bpy.data.worlds.new("w")
world.use_nodes = True
nodes = world.node_tree.nodes
environment = nodes.new("ShaderNodeTexEnvironment")
environment.image = WORLD_IMAGE
world.node_tree.links.new(environment.outputs[0], nodes["Background"].inputs[0])
scene.world = world
setup_render(0.9)

if ARGS[0] == "preview":
    if "sky" in ARGS[2:]:
        crop = lambda u, v: direction(np.radians(-40 + 75 * u), np.radians(-2 + 45 * v))
        image = paint("crop", 1200, 720, crop, sky)
        image.save_render(os.path.abspath(ARGS[1].replace(".png", "_sky.png")), scene=scene)
    for view in [v for v in ARGS[2:] if v != "sky"]:
        preview(ARGS[1].replace(".png", f"_{view}.png"), view)
else:
    from bake import bake_scene

    quick = "quick" in ARGS
    width = 1536 if quick else 4096
    OBJECTS["sky"] = dome()
    a, b, c = (V(CAMERAS[k][0]) for k in ("high", "middle", "arrival"))
    bake_scene(
        OBJECTS, os.path.abspath(ARGS[1]), {"terrain": 4096, "rocks": 2048, "ship": 4096, "explorer": 2048},
        {"terrain": 64, "rocks": 80, "ship": 96, "explorer": 160}, [a, a.lerp(b, 0.5), b, b.lerp(c, 0.5), c], "arrival", "ridge",
        QUICK=quick, precision=21, fixed={"terrain": polar(height, 300, 260, light=True)},
        extra={"sky": paint("sky", width, width * 66 // 168 // 2 * 2, window_on_sky, sky)},
    )
