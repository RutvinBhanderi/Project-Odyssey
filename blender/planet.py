"""
Paints the planet surface (original artwork, no outside imagery).

  blender -b --factory-startup --python blender/planet.py -- OUT.png [WIDTH]

Covers the half of the planet that faces the ship. Must match ARC, ORIENTATION
and SUN_DIRECTION in src/three/Planet.tsx.
"""
import math
import os
import sys
from concurrent.futures import ThreadPoolExecutor

import bpy
import numpy as np
from mathutils import Euler, Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fields import fbm, ramp, step  # noqa: E402

args = sys.argv[sys.argv.index("--") + 1:]
W = int(args[1]) if len(args) > 1 else 4096
H = W // 2
sun = Vector((0.86, 0.36, 0.3)).normalized()
sun = np.array(Euler((-0.56, -0.26, 0)).to_matrix().inverted() @ sun, dtype=np.float32)


def height(p, warp):
    h = fbm(p * 2.4 + warp * 1.5)
    ridge = 1 - np.abs(fbm(p * 8 + warp * 2.5) * 2 - 1)
    return h + ridge ** 3 * 0.09 + (fbm(p * 34, 5) - 0.5) * 0.035


def band(rows):
    y, x = np.meshgrid(rows, np.arange(W), indexing="ij")
    v = 1 - (y.ravel().astype(np.float32) + 0.5) / H  # top row first
    u = (x.ravel().astype(np.float32) + 0.5) / W
    phi, theta = u * math.pi, (1 / 6 + (1 - v) * 2 / 3) * math.pi
    n = np.stack([-np.cos(phi) * np.sin(theta), np.cos(theta), np.sin(phi) * np.sin(theta)]).astype(np.float32)
    p = n + 20
    warp = np.stack([fbm(p * 1.7 + k, 5) for k in (0, 5.2, 9.1)])
    s = sun[:, None]
    along = s - n * (n * s).sum(0)
    along /= np.linalg.norm(along, axis=0) + 1e-6
    e = height(p, warp)
    slope = e - height(p + along * 0.0035, warp)
    level = step(0.47, 0.76, e)
    grain = fbm(p * 60, 5)
    color = ramp((0.022, 0.05, 0.085), ramp((0.105, 0.09, 0.085), (0.25, 0.185, 0.14), step(0.3, 0.7, grain)), step(0.12, 0.42, level))
    color = color * (1 - step(0.6, 1, level + (grain - 0.5) * 0.4)) + np.array([[0.47], [0.41], [0.36]], np.float32) * step(0.6, 1, level + (grain - 0.5) * 0.4)
    color *= np.clip(1 + slope * 34, 0.22, 2.4) * (0.7 + 0.6 * grain)
    # Long streaked cloud decks, their shadows, and thin high haze
    stretch = np.array([[2.2], [5.4], [2.2]], np.float32)
    q = p * stretch + warp * 4.2 + 40
    wisps = fbm(p * 24 + warp * 9, 6) - 0.5
    field = fbm(q) + wisps * 0.3
    cloud = step(0.49, 0.66, field)
    shadow = step(0.5, 0.7, fbm(q + along * 0.045, 6) + wisps * 0.2)
    color *= 1 - 0.5 * shadow
    lift = np.clip(1 + (field - fbm(q + along * 0.03) - wisps * 0.3) * 9, 0.55, 1.5)
    color = color * (1 - cloud * 0.88) + np.array([[0.86], [0.89], [0.93]], np.float32) * lift * cloud * 0.88
    out = np.ones((len(rows), W, 4), np.float32)
    out[..., :3] = np.sqrt(np.clip(color, 0, 1)).T.reshape(len(rows), W, 3)
    return out


chunks = np.array_split(np.arange(H), max(8, H // 48))
with ThreadPoolExecutor(8) as pool:
    pixels = np.concatenate(list(pool.map(band, chunks)))[::-1]
image = bpy.data.images.new("planet", W, H)
image.colorspace_settings.name = "Non-Color"
image.pixels.foreach_set(pixels.ravel())
image.filepath_raw = args[0]
image.file_format = "PNG"
image.save()
print("PLANET saved")
