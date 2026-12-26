"""
Paints Discovery Zone: three planet surfaces, nebula dust and a galaxy (all original).

  blender -b --factory-startup --python blender/worlds.py -- OUT_DIR [WIDTH]

Planet images wrap the whole sphere. Their alpha channel holds the height of the
ground, which src/three/World.tsx uses for relief. Colours are stored as square roots.
"""
import math
import os
import sys
from concurrent.futures import ThreadPoolExecutor

import bpy
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fields import fbm, ramp, step  # noqa: E402

args = sys.argv[sys.argv.index("--") + 1:]
OUT = os.path.abspath(args[0])
WIDTH = int(args[1]) if len(args) > 1 else 4096
os.makedirs(OUT, exist_ok=True)
rgb = lambda *c: np.array(c, np.float32)[:, None]


def paint(name, w, h, shade):
    """shade(u, v) returns 4 x N, with v running from the bottom to the top."""

    def band(rows):
        v, u = np.meshgrid((rows + 0.5) / h, (np.arange(w) + 0.5) / w, indexing="ij")
        return shade(u.ravel().astype(np.float32), v.ravel().astype(np.float32)).T.reshape(len(rows), w, 4)

    with ThreadPoolExecutor(8) as pool:
        pixels = np.concatenate(list(pool.map(band, np.array_split(np.arange(h), max(8, h // 48)))))
    image = bpy.data.images.new(name, w, h, alpha=True)
    image.colorspace_settings.name = "Non-Color"
    image.alpha_mode = "CHANNEL_PACKED"
    image.pixels.foreach_set(np.clip(pixels, 0, 1).astype(np.float32).ravel())
    image.filepath_raw = os.path.join(OUT, name + ".png")
    image.file_format = "PNG"
    image.save()
    print("PAINTED", name, flush=True)


def sphere(u, v):
    phi, theta = u * math.tau, (1 - v) * math.pi
    return np.stack([-np.cos(phi) * np.sin(theta), np.cos(theta), np.sin(phi) * np.sin(theta)]).astype(np.float32)


def pack(color, height):
    # Kept clear of zero so that compression never discards the colour
    return np.concatenate([np.sqrt(np.clip(color, 0, 1)), (0.35 + 0.65 * np.clip(height, 0, 1))[None]])


def ocean(u, v):
    n = sphere(u, v)
    p = n + 31
    warp = np.stack([fbm(p * 1.6 + k, 5) for k in (0, 5.2, 9.1)])
    e = fbm(p * 1.9 + warp * 1.4, 9) + (1 - np.abs(fbm(p * 7 + warp * 2, 6) * 2 - 1)) ** 3 * 0.07
    land = step(0.535, 0.55, e)
    grain = fbm(p * 42, 5)
    dry = step(0.4, 0.62, fbm(p * 2.7 + 8, 6) + (0.25 - np.abs(np.abs(n[1]) - 0.32)) * 0.5)
    soil = ramp((0.062, 0.078, 0.048), (0.3, 0.22, 0.145), dry) * (0.65 + 0.7 * grain)
    soil = ramp((1, 1, 1), (1.25, 1.2, 1.2), step(0.6, 0.75, e)) * soil
    sea = ramp((0.012, 0.045, 0.1), (0.03, 0.15, 0.2), step(0.45, 0.54, e))
    color = sea * (1 - land) + soil * land
    ice = step(0.88, 0.95, np.abs(n[1]) + (fbm(p * 5, 6) - 0.5) * 0.22)
    color = color * (1 - ice) + rgb(0.72, 0.78, 0.84) * ice
    q = p * rgb(2.1, 4.4, 2.1) + warp * 4.4 + 40
    field = fbm(q, 9) + (fbm(p * 22 + warp * 8, 6) - 0.5) * 0.3
    cloud = step(0.5, 0.68, field)
    color = color * (1 - step(0.5, 0.7, fbm(q + 0.05, 6)) * 0.35)
    color = color * (1 - cloud * 0.92) + rgb(0.84, 0.87, 0.91) * cloud * 0.92
    return pack(color, 0.3 + (e - 0.54) * 1.7 * land * (1 - cloud) + cloud * (0.12 + (field - 0.5) * 0.9))


def giant(u, v):
    n = sphere(u, v)
    p = n * rgb(1, 1, 1) + 17
    lat = np.arcsin(np.clip(n[1], -1, 1))
    # A storm, wider than it is tall, with the bands bending round it
    centre = np.array([math.cos(-0.36) * math.sin(0.5), math.sin(-0.36), math.cos(-0.36) * math.cos(0.5)], np.float32)
    away = np.sqrt((((n - centre[:, None]) * rgb(0.52, 1.25, 0.52)) ** 2).sum(0)) / 0.105
    storm = np.exp(-(away ** 2))
    curl = np.stack([fbm(p * rgb(3, 9, 3) + k, 6) - 0.5 for k in (0, 6.1, 12.7)])
    fine = np.stack([fbm(p * rgb(9, 26, 9) + curl * 5 + k, 6) - 0.5 for k in (3, 14)])
    y = lat + curl[1] * 0.075 + fine[0] * 0.028 + storm * 0.05 * np.sign(lat + 0.36)
    row = np.stack([np.full_like(y, 4.4), y * 5.2 + 9, np.full_like(y, 1.7)])
    wide = fbm(row, 3)
    thin = fbm(row * rgb(1, 4.6, 1) + 3, 4)
    streak = fbm(np.stack([p[0] * 5, y * 58 + 40, p[2] * 5]) + curl * 3, 6)
    t = step(0.3, 0.7, wide * 0.62 + thin * 0.38)
    color = ramp((0.3, 0.17, 0.095), (0.74, 0.6, 0.43), t)
    blend = step(0.52, 0.72, thin)
    color = color * (1 - blend * 0.6) + rgb(0.82, 0.75, 0.64) * blend * 0.6
    color = color * (0.76 + 0.48 * streak)
    polar = step(0.75, 1.35, np.abs(lat))
    color = color * (1 - polar * 0.65) + rgb(0.2, 0.2, 0.23) * polar * 0.65
    swirl = 0.7 + 0.6 * fbm(np.stack([away * 4 + curl[0] * 4, curl[1] * 9 + 5, curl[2] * 6 + 9]), 5)
    red = step(0.25, 0.75, storm)
    color = color * (1 - red * 0.85) + rgb(0.52, 0.2, 0.1) * swirl * red * 0.85
    return pack(color, 0.5 + (streak - 0.5) * 0.5 + fine[1] * 0.3)


CRATERS = []
_r = np.random.default_rng(12)
for _ in range(150):
    c = _r.normal(size=3)
    CRATERS.append((c / np.linalg.norm(c), 0.016 + 0.17 * _r.random() ** 5, _r.uniform(0.5, 1)))


def desert(u, v):
    n = sphere(u, v)
    p = n + 53
    warp = np.stack([fbm(p * 1.8 + k, 5) for k in (0, 5.2, 9.1)])
    e = fbm(p * 2.2 + warp * 1.6, 9) * 0.75 + (1 - np.abs(fbm(p * 5 + warp * 2, 7) * 2 - 1)) ** 2 * 0.22
    # A long canyon system
    rift = np.abs(n[1] + 0.12 + (fbm(p * 2.6 + 4, 7) - 0.5) * 0.42 + n[0] * 0.18)
    rift = np.exp(-((rift / 0.022) ** 2)) * step(0.0, 0.5, n[2] + 0.3)
    e = e - rift * 0.16
    rays = np.zeros_like(e)
    for centre, radius, depth in CRATERS:
        d = np.sqrt(((n - centre.astype(np.float32)[:, None]) ** 2).sum(0)) / radius
        near = d < 3
        if not near.any():
            continue
        k = d[near] + (fbm(p[:, near] * 0.6 / radius, 3) - 0.5) * 0.22
        bowl = np.where(k < 1, (k * k - 1) * 0.75 + 0.3, 0.3 * np.exp(-((k - 1) / 0.22)))
        e[near] += bowl * depth * min(0.13, radius * 1.3)
        rays[near] = np.maximum(rays[near], np.exp(-k * 1.4) * depth * 0.6)
    grain = fbm(p * 38, 6)
    tone = step(0.36, 0.68, fbm(p * 2.9 + warp * 2.6 + 6, 8))
    color = ramp((0.2, 0.075, 0.04), (0.6, 0.27, 0.13), tone) * (0.6 + 0.8 * grain)
    dust = step(0.55, 0.75, e)
    color = color * (1 - dust * 0.5) + rgb(0.72, 0.42, 0.25) * dust * 0.5
    color = color * (1 - rift * 0.6) * (1 + rays * 0.5)
    cap = step(0.93, 0.965, n[1] + (fbm(p * 7, 6) - 0.5) * 0.09)
    color = color * (1 - cap) + rgb(0.78, 0.74, 0.7) * cap
    return pack(color, (e - 0.2) * 1.15 + (grain - 0.5) * 0.06)


def nebula(u, v):
    n = sphere(u, v)
    p = n + 71
    warp = np.stack([fbm(p * 1.4 + k, 6) for k in (0, 5.2, 9.1)])
    # One soft lane of dust across the view rather than colour everywhere
    lane = np.exp(-(((n[1] * 0.86 - n[0] * 0.36 - 0.1 + (warp[0] - 0.5) * 0.7) / 0.34) ** 2))
    body = step(0.4, 0.8, fbm(p * 2.3 + warp * 2.6, 9)) * lane
    dark = step(0.45, 0.7, fbm(p * 3.4 + warp * 3.4 + 5, 9))
    hue = step(0.35, 0.68, fbm(p * 1.5 + 13, 5))
    color = ramp((0.012, 0.045, 0.105), (0.11, 0.05, 0.075), hue) * body * 2.3
    warm = step(0.62, 0.85, fbm(p * 2.1 + warp * 2 + 22, 8)) * lane
    color = color + rgb(0.2, 0.09, 0.045) * warm * 0.8
    color = color * (1 - dark * 0.72) + rgb(0.0032, 0.0062, 0.0125)
    return pack(color, np.ones_like(u))


def galaxy(u, v):
    x, y = u * 2 - 1, v * 2 - 1
    r = np.sqrt(x * x + y * y) + 1e-4
    a = np.arctan2(y, x)
    q = np.stack([x * 3 + 9, y * 3 + 9, np.full_like(x, 2.2)]).astype(np.float32)
    rough = fbm(q * 2.4, 8)
    turn = a * 2 - np.log(r + 0.03) * 5.2 + (rough - 0.5) * 2.4
    arm = (0.5 + 0.5 * np.cos(turn)) ** 2.2
    lane = (0.5 + 0.5 * np.cos(turn + 1.1)) ** 6
    disc = np.exp(-r * 3.4) * (1 - step(0.72, 0.99, r))
    light = disc * (0.18 + 1.5 * arm * (0.4 + rough)) * (1 - lane * 0.55 * step(0.06, 0.2, r))
    core = np.exp(-((r / 0.085) ** 1.3))
    knots = step(0.66, 0.8, fbm(q * 9, 5)) * arm * disc
    color = ramp((0.85, 0.62, 0.42), (0.36, 0.55, 0.95), step(0.05, 0.42, r)) * light * 1.25
    color = color + rgb(1.0, 0.8, 0.58) * core + rgb(0.75, 0.5, 0.75) * knots * 0.9
    return pack(color * (1 - step(0.85, 1, r)), np.ones_like(u))


for job in (ocean, giant, desert):
    paint(job.__name__, WIDTH, WIDTH // 2, job)
paint("nebula", WIDTH // 2, WIDTH // 4, nebula)
paint("galaxy", WIDTH // 4, WIDTH // 4, galaxy)
