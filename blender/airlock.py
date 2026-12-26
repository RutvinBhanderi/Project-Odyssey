"""
The open airlock at the end of the astronaut's tether in Discovery Zone (original).

  blender -b --factory-startup --python blender/airlock.py -- preview OUT.png [far near]
  blender -b --factory-startup --python blender/airlock.py -- bake OUT_DIR [quick]

The tether and the sun match blender/drifter.py; the camera stops match HOMEWARD
in src/three/CameraController.tsx.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *  # noqa: E402,F403

rad = math.radians
SUN = V((-0.78, 0.36, 0.42)).normalized()
PLACE = Matrix.Translation((0.05, -0.8, 7.0)) @ Euler((rad(-20), rad(24), rad(-13))).to_matrix().to_4x4() @ Matrix.Translation((0, -1.0, 0))
clip = PLACE @ V((0.12, 1.02, 0.37))
CENTRE = clip + V((19, -18, 13))
inward = (CENTRE - (clip + V((8, -7.5, 6.5)))).normalized()
right = inward.cross(V((0, 1, 0))).normalized()
up = right.cross(inward).normalized()
# Local axes: x right, y up, -z into the ship
F = Matrix((right, up, -inward)).transposed().to_4x4()
F.translation = CENTRE
print("HATCH", [round(v, 2) for v in CENTRE], "inward", [round(v, 3) for v in inward], flush=True)
MAT["plate"] = material("plate", (0.3, 0.31, 0.32), 0.45, 0.45, bump=0.08, wear=0.6, wear_color=(0.5, 0.5, 0.5), grime=0.45)
MAT["lamp"] = emitter("lamp", (1.0, 0.7, 0.42), 5)
kw = dict(frame=F, group="lock")
p = lambda x, y, z=0.0: F @ V((x, y, z))

# Hull around the opening
SIZE, HOLE = 14.0, 1.45
out = p(0, 0, 9)
for x0, y0, x1, y1 in ((-SIZE, HOLE, SIZE, SIZE), (-SIZE, -SIZE, SIZE, -HOLE), (-SIZE, -HOLE, -HOLE, HOLE), (HOLE, -HOLE, SIZE, HOLE)):
    panelled(Patch(p(x0, y0), p(x1, y0), p(x1, y1), p(x0, y1), out), 2.6, group="lock", mats=("plate", "plate", "plate", "plate", "hull"), detail=0.5, relief=0.07)
# Octagonal collar
corner = lambda r, z: [p(math.cos(a) * r, math.sin(a) * r, z) for a in ((k + 0.5) / 8 * math.tau for k in range(8))]
normal = -inward
B.ring(corner(1.95, 0.05), corner(1.45, 0.05), normal, 0.32, group="lock", mat="hull", bevel=0.04)
B.ring(corner(1.62, 0.37), corner(1.5, 0.37), normal, 0.03, group="lock", mat="warm", bevel=0.0, segments=0)
B.ring(corner(2.3, 0.02), corner(1.93, 0.02), normal, 0.14, group="lock", mat="plate", bevel=0.03)
for k in range(8):
    a = k / 8 * math.tau
    B.box((math.cos(a) * 1.78, math.sin(a) * 1.78, 0.4), (0.26, 0.4, 0.1), rot=(0, 0, a), mat="accent" if k % 2 else "trim", bevel=0.02, **kw)
# The chamber
for k in range(8):
    a, b = ((k + d) / 8 * math.tau for d in (-0.5, 0.5))
    q = lambda t, z, r=1.47: p(math.cos(t) * r, math.sin(t) * r, z)
    panelled(Patch(q(a, 0.1), q(b, 0.1), q(b, -4), q(a, -4), p(0, 0, -2)), 0.7, group="lock", mats=("hull", "plate", "dark"), detail=0.7, relief=0.03)
for z in (-0.9, -2.1, -3.3):
    B.ring(corner(1.5, z), corner(1.3, z), normal, 0.14, group="lock", mat="plate", bevel=0.02)
    for s in (-1, 1):
        B.box((s * 0.75, 1.06, z - 0.5), (0.12, 0.03, 0.7), rot=(0, 0, -s * 0.75), mat="lamp", bevel=0.0, segments=0, **kw)
# Inner door, standing open onto a dark room
B.box((0, 0, -4.35), (3.4, 3.4, 0.1), mat="rubber", bevel=0.0, segments=0, **kw)
B.ring(corner(1.5, -4), corner(1.12, -4), normal, 0.2, group="lock", mat="hull", bevel=0.03)
# Grab rails and an antenna for scale
for s in (-1, 1):
    B.cylinder(p(s * 2.7, -1.1, 0.24), p(s * 2.7, 1.1, 0.24), 0.035, n=14, group="lock", mat="accent", bevel=0.0, segments=0)
    for y in (-1.05, 0, 1.05):
        B.cylinder(p(s * 2.7, y, 0.0), p(s * 2.7, y, 0.24), 0.028, n=10, group="lock", mat="trim", bevel=0.0, segments=0)
B.cylinder(p(3.8, 2.6, 0), p(3.8, 2.6, 1.7), 0.03, n=10, group="lock", mat="trim", bevel=0.0, segments=0)
OBJECTS = finish()

STOPS = [(3, -1, 11), (9.5, -8, 13), tuple(CENTRE - inward * 5), tuple(CENTRE - inward * 1.2), tuple(CENTRE + inward * 1.5)]
CAMERAS.update({"far": (STOPS[1], tuple(CENTRE)), "near": (STOPS[2], tuple(CENTRE))})
light("SUN", "sun", SUN * 50, (0, 0, 0), (1.0, 0.9, 0.78), 5.0, angle=0.01)
light("SUN", "fill", (4, 1, -6), (0, 0, 0), (0.3, 0.5, 0.9), 0.4, angle=0.6)
light("POINT", "chamber", tuple(CENTRE + inward * 1.6 + up * 0.7), (0, 0, 0), (1.0, 0.66, 0.4), 70, shadow_soft_size=0.3)
world = bpy.data.worlds.new("w")
world.use_nodes = True
world.node_tree.nodes["Background"].inputs[0].default_value = (0.012, 0.018, 0.03, 1)
scene.world = world
setup_render(0.4)

if ARGS[0] == "preview":
    for view in ARGS[2:] or ["near"]:
        preview(ARGS[1].replace(".png", f"_{view}.png"), view)
else:
    from bake import bake_scene

    bake_scene(OBJECTS, os.path.abspath(ARGS[1]), {"lock": 2048}, {"lock": 96}, STOPS, "near", "airlock", QUICK="quick" in ARGS)
