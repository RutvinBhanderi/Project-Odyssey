"""Procedural noise used to paint terrain, cloud and sky."""
import numpy as np

table = np.random.default_rng(5).random(1 << 16, dtype=np.float32)


def noise(p):
    base = np.floor(p)
    f = p - base
    f = f * f * (3 - 2 * f)
    i = base.astype(np.int32)
    h = lambda x, y, z: table[((i[0] + x) * 73856093 ^ (i[1] + y) * 19349663 ^ (i[2] + z) * 83492791) & 0xFFFF]
    mix = lambda a, b, t: a + (b - a) * t
    return mix(
        mix(mix(h(0, 0, 0), h(1, 0, 0), f[0]), mix(h(0, 1, 0), h(1, 1, 0), f[0]), f[1]),
        mix(mix(h(0, 0, 1), h(1, 0, 1), f[0]), mix(h(0, 1, 1), h(1, 1, 1), f[0]), f[1]), f[2])


def fbm(p, octaves=8, gain=0.52):
    total, amp, weight = 0, 0.5, 0
    for _ in range(octaves):
        total = total + amp * noise(p)
        weight += amp
        p, amp = p * 2.03 + 11.7, amp * gain
    return total / weight


def step(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def ramp(a, b, t):
    a, b = (np.asarray(c, np.float32).reshape(3, -1) for c in (a, b))
    return a * (1 - t) + b * t
