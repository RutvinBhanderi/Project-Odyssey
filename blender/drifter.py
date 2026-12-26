"""
The astronaut floating on a tether above Discovery Zone (original).

  blender -b --factory-startup --python blender/drifter.py -- preview OUT.png [zone close]
  blender -b --factory-startup --python blender/drifter.py -- bake OUT_DIR [quick]

Website coordinates. The sun and the camera match src/three/Zone.tsx and CameraController.tsx.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *  # noqa: E402,F403
from figure import explorer, placed  # noqa: E402

rad = math.radians
SUN = V((-0.78, 0.36, 0.42)).normalized()
PLACE = Matrix.Translation((0.05, -0.8, 7.0)) @ Euler((rad(-20), rad(24), rad(-13))).to_matrix().to_4x4() @ Matrix.Translation((0, -1.0, 0))


def tether():
    clip = PLACE @ V((0.12, 1.02, 0.37))
    points = [clip, clip + V((0.12, -0.18, 0.35)), clip + V((0.75, -0.5, 0.7)), clip + V((1.35, -0.35, 1.4)), clip + V((1.9, -1.0, 2.2)), clip + V((3.2, -2.6, 3.2)), clip + V((8, -7.5, 6.5)), clip + V((19, -18, 13)), clip + V((40, -38, 24))]
    sleeve(points, [0.016] * len(points), 0.5, mat="accent", group="explorer", rows=420, cols=10, seed=3)
    B.cylinder(clip, clip + V((0.02, -0.05, 0.08)), 0.03, n=16, group="explorer", mat="trim", bevel=0.004)


placed(explorer, PLACE)
tether()
OBJECTS = finish()
CAMERAS.update({"zone": ((0, 1.5, 16), (0, 0, 0)), "close": ((0.2, 0.4, 10.2), (-0.5, -0.5, 7))})

light("SUN", "sun", SUN * 50, (0, 0, 0), (1.0, 0.9, 0.78), 5.5, angle=0.01)
light("SUN", "fill", (4, 1, -6), (0, 0, 0), (0.3, 0.5, 0.9), 0.35, angle=0.6)
world = bpy.data.worlds.new("w")
world.use_nodes = True
world.node_tree.nodes["Background"].inputs[0].default_value = (0.012, 0.018, 0.03, 1)
scene.world = world
setup_render(0.4)

if ARGS[0] == "preview":
    for view in ARGS[2:] or ["zone"]:
        preview(ARGS[1].replace(".png", f"_{view}.png"), view)
else:
    from bake import bake_scene

    bake_scene(
        OBJECTS, os.path.abspath(ARGS[1]), {"explorer": 2048}, {"explorer": 128},
        [(0, 1.5, 16), (-1.5, 3, 24), (0, 5, 34), (0, 1.2, 12), (1.5, 0.2, 13), (3, -1, 11), (6, -4.5, 11.8), (9.5, -8, 13), (12.8, -11.8, 15.5), (16, -15.5, 18.3)], "zone", "drifter", QUICK="quick" in ARGS,
    )
