"""Materials, modelling helpers and render settings shared by the scene scripts."""
import math
import os
import random
import sys

import bmesh
import bpy
import numpy as np
from mathutils import Euler, Matrix, Vector
from mathutils.bvhtree import BVHTree

ARGS = sys.argv[sys.argv.index("--") + 1:]
TO_BLENDER = Matrix.Rotation(math.pi / 2, 4, "X")
rng = random.Random(11)
V = Vector

CAMERAS = {}

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene


# ------------------------------------------------------------------ materials
def material(name, color, rough, metal, bump=0.0, bump_scale=60, wear=0.0, wear_color=(0.42, 0.42, 0.43), grime=0.35, coat=0.0):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    n, l = mat.node_tree.nodes, mat.node_tree.links
    bsdf = n["Principled BSDF"]
    bsdf.inputs["Metallic"].default_value = metal
    bsdf.inputs["Coat Weight"].default_value = coat
    geo = n.new("ShaderNodeNewGeometry")

    large = n.new("ShaderNodeTexNoise")
    large.inputs["Scale"].default_value = 3.1
    large.inputs["Detail"].default_value = 9
    large.inputs["Roughness"].default_value = 0.68
    l.new(geo.outputs["Position"], large.inputs["Vector"])

    streak_map = n.new("ShaderNodeMapping")
    streak_map.inputs["Scale"].default_value = (22, 3, 26)
    l.new(geo.outputs["Position"], streak_map.inputs["Vector"])
    streak = n.new("ShaderNodeTexNoise")
    streak.inputs["Scale"].default_value = 2.4
    streak.inputs["Detail"].default_value = 6
    l.new(streak_map.outputs["Vector"], streak.inputs["Vector"])

    tone = n.new("ShaderNodeMapRange")
    tone.inputs["From Min"].default_value, tone.inputs["From Max"].default_value = 0.3, 0.7
    tone.inputs["To Min"].default_value, tone.inputs["To Max"].default_value = 1 - grime, 1 + grime * 0.5
    l.new(large.outputs["Fac"], tone.inputs["Value"])
    # Each separate part gets a slightly different shade.
    island = n.new("ShaderNodeMapRange")
    island.inputs["To Min"].default_value, island.inputs["To Max"].default_value = 0.72, 1.22
    l.new(geo.outputs["Random Per Island"], island.inputs["Value"])
    both = n.new("ShaderNodeMath")
    both.operation = "MULTIPLY"
    l.new(tone.outputs[0], both.inputs[0])
    l.new(island.outputs[0], both.inputs[1])
    base = n.new("ShaderNodeVectorMath")
    base.operation = "SCALE"
    base.inputs[0].default_value = color
    l.new(both.outputs[0], base.inputs["Scale"])
    out = base.outputs[0]

    if wear:
        bevel = n.new("ShaderNodeBevel")
        bevel.samples = 6
        bevel.inputs["Radius"].default_value = 0.012
        dot = n.new("ShaderNodeVectorMath")
        dot.operation = "DOT_PRODUCT"
        l.new(bevel.outputs[0], dot.inputs[0])
        l.new(geo.outputs["Normal"], dot.inputs[1])
        edge = n.new("ShaderNodeMapRange")
        edge.inputs["From Min"].default_value, edge.inputs["From Max"].default_value = 0.995, 0.93
        l.new(dot.outputs["Value"], edge.inputs["Value"])
        chip = n.new("ShaderNodeMapRange")
        chip.inputs["From Min"].default_value, chip.inputs["From Max"].default_value = 0.42, 0.6
        l.new(streak.outputs["Fac"], chip.inputs["Value"])
        amount = n.new("ShaderNodeMath")
        amount.operation = "MULTIPLY"
        l.new(edge.outputs[0], amount.inputs[0])
        l.new(chip.outputs[0], amount.inputs[1])
        strength = n.new("ShaderNodeMath")
        strength.operation = "MULTIPLY"
        strength.inputs[1].default_value = wear
        l.new(amount.outputs[0], strength.inputs[0])
        mix = n.new("ShaderNodeMix")
        mix.data_type = "RGBA"
        mix.inputs["B"].default_value = (*wear_color, 1)
        l.new(strength.outputs[0], mix.inputs["Factor"])
        l.new(out, mix.inputs["A"])
        out = mix.outputs["Result"]
    l.new(out, bsdf.inputs["Base Color"])

    r = n.new("ShaderNodeMapRange")
    r.inputs["From Min"].default_value, r.inputs["From Max"].default_value = 0.3, 0.7
    r.inputs["To Min"].default_value, r.inputs["To Max"].default_value = max(0.05, rough - 0.14), min(1, rough + 0.16)
    l.new(streak.outputs["Fac"], r.inputs["Value"])
    l.new(r.outputs[0], bsdf.inputs["Roughness"])

    if bump:
        fine = n.new("ShaderNodeTexNoise")
        fine.inputs["Scale"].default_value = bump_scale
        fine.inputs["Detail"].default_value = 5
        l.new(geo.outputs["Position"], fine.inputs["Vector"])
        b = n.new("ShaderNodeBump")
        b.inputs["Strength"].default_value = bump
        b.inputs["Distance"].default_value = 0.004
        l.new(fine.outputs["Fac"], b.inputs["Height"])
        l.new(b.outputs[0], bsdf.inputs["Normal"])
    return mat


def emitter(name, color, strength):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    n, l = mat.node_tree.nodes, mat.node_tree.links
    n.clear()
    e = n.new("ShaderNodeEmission")
    e.inputs[0].default_value = (*color, 1)
    e.inputs[1].default_value = strength
    l.new(e.outputs[0], n.new("ShaderNodeOutputMaterial").inputs[0])
    return mat


MAT = {
    "hull": material("hull", (0.085, 0.09, 0.1), 0.42, 0.75, bump=0.12, wear=0.75),
    "dark": material("dark", (0.03, 0.033, 0.038), 0.5, 0.55, bump=0.12, wear=0.5),
    "trim": material("trim", (0.21, 0.215, 0.225), 0.32, 0.9, bump=0.06, wear=0.6, wear_color=(0.6, 0.6, 0.6)),
    "rubber": material("rubber", (0.014, 0.015, 0.017), 0.62, 0.0, bump=0.2, bump_scale=140),
    "leather": material("leather", (0.022, 0.023, 0.026), 0.42, 0.0, bump=0.55, bump_scale=190, wear=0.25, wear_color=(0.09, 0.085, 0.08)),
    "suit": material("suit", (0.62, 0.63, 0.64), 0.78, 0.0, bump=0.7, bump_scale=230, grime=0.22),
    "shell": material("shell", (0.72, 0.73, 0.74), 0.24, 0.0, bump=0.02, grime=0.14, coat=0.5, wear=0.35, wear_color=(0.2, 0.2, 0.2)),
    "suitdark": material("suitdark", (0.055, 0.06, 0.068), 0.6, 0.1, bump=0.5, bump_scale=200),
    "accent": material("accent", (0.5, 0.17, 0.045), 0.6, 0.0, bump=0.3),
    "warm": emitter("warm", (1.0, 0.42, 0.13), 9),
    "cool": emitter("cool", (0.1, 0.5, 1.0), 5),
    "white": emitter("white", (0.8, 0.9, 1.0), 5),
    "screen": emitter("screen", (0.05, 0.36, 0.85), 3.2),
}
GLOW = ("warm", "cool", "white")


# ------------------------------------------------------------------- geometry
class Builder:
    """Collects simple solids into one mesh per group, material and bevel."""

    def __init__(self):
        self.meshes = {}

    def bm(self, group, mat, bevel=0.006, segments=2):
        return self.meshes.setdefault((group, mat, bevel, segments), bmesh.new())

    def hexa(self, p, group="shell", mat="hull", bevel=0.006, segments=2):
        """p: 8 points, bottom ring then top ring, matching order."""
        bm = self.bm(group, mat, bevel, segments)
        v = [bm.verts.new(q) for q in p]
        faces = [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
        made = [bm.faces.new([v[i] for i in f]) for f in faces]
        bmesh.ops.recalc_face_normals(bm, faces=made)

    def box(self, center, size, rot=(0, 0, 0), frame=None, **kw):
        m = Matrix.Translation(center) @ Euler(rot).to_matrix().to_4x4()
        if frame:
            m = frame @ m
        x, y, z = (s / 2 for s in size)
        ring = [(-x, -y), (x, -y), (x, y), (-x, y)]
        self.hexa([m @ V((a, b, -z)) for a, b in ring] + [m @ V((a, b, z)) for a, b in ring], **kw)

    def beam(self, a, b, w, h, up=(0, 1, 0.01), extend=0.0, frame=None, **kw):
        a, b = V(a), V(b)
        d = (b - a).normalized()
        a, b = a - d * extend, b + d * extend
        side = d.cross(V(up)).normalized()
        top = side.cross(d).normalized()
        ring = [(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2)]
        pts = [q + side * s + top * t for q in (a, b) for s, t in ring]
        self.hexa([frame @ p for p in pts] if frame else pts, **kw)

    def prism(self, rings, group="shell", mat="hull", bevel=0.006, segments=2):
        """Joins two matching outlines into a solid."""
        bm = self.bm(group, mat, bevel, segments)
        a, b = ([bm.verts.new(p) for p in r] for r in rings)
        n = len(a)
        made = [bm.faces.new(a[::-1]), bm.faces.new(b)]
        made += [bm.faces.new((a[i], a[(i + 1) % n], b[(i + 1) % n], b[i])) for i in range(n)]
        bmesh.ops.recalc_face_normals(bm, faces=made)

    def cylinder(self, a, b, r, r2=None, n=20, **kw):
        a, b = V(a), V(b)
        d = (b - a).normalized()
        side = d.orthogonal().normalized()
        other = d.cross(side)
        circle = lambda c, q: [c + (side * math.cos(t) + other * math.sin(t)) * q for t in (i * math.tau / n for i in range(n))]
        self.prism([circle(a, r), circle(b, r2 if r2 is not None else r)], **kw)

    def grid(self, rows, group, mat, closed=True):
        """A smooth surface through rows of points."""
        bm = self.bm(group, mat, 0, 0)
        v = [[bm.verts.new(p) for p in row] for row in rows]
        n = len(rows[0])
        for i in range(len(rows) - 1):
            for j in range(n if closed else n - 1):
                k = (j + 1) % n
                bm.faces.new((v[i][j], v[i][k], v[i + 1][k], v[i + 1][j]))

    def ring(self, outer, inner, normal, depth, **kw):
        """A flat frame between two outlines, given thickness."""
        n = len(outer)
        o = V(normal) * depth
        for i in range(n):
            k = (i + 1) % n
            q = [outer[i], outer[k], inner[k], inner[i]]
            self.hexa([p for p in q] + [p + o for p in q], **kw)


B = Builder()


def lerp(a, b, t):
    return a + (b - a) * t


class Patch:
    """A four-cornered surface addressed by u, v in 0..1 and height above it."""

    def __init__(self, a, b, c, d, toward):
        self.c = [V(p) for p in (a, b, c, d)]
        n = (self.c[1] - self.c[0]).cross(self.c[3] - self.c[0]).normalized()
        middle = sum(self.c, V()) / 4
        self.n = n if n.dot(V(toward) - middle) > 0 else -n
        self.w = ((self.c[1] - self.c[0]).length + (self.c[2] - self.c[3]).length) / 2
        self.h = ((self.c[3] - self.c[0]).length + (self.c[2] - self.c[1]).length) / 2

    def at(self, u, v, h=0.0):
        a, b, c, d = self.c
        return lerp(lerp(a, b, u), lerp(d, c, u), v) + self.n * h

    def plate(self, u0, v0, u1, v1, low, high, **kw):
        q = [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]
        B.hexa([self.at(u, v, low) for u, v in q] + [self.at(u, v, high) for u, v in q], **kw)


def split(rect, size, minimum):
    """Irregular panel layout."""
    u0, v0, u1, v1 = rect
    w, h = (u1 - u0) * size[0], (v1 - v0) * size[1]
    if max(w, h) < minimum or (max(w, h) < minimum * 2.1 and rng.random() < 0.25):
        return [rect]
    t = rng.choice((0.34, 0.5, 0.5, 0.62))
    if w > h:
        m = lerp(u0, u1, t)
        return split((u0, v0, m, v1), size, minimum) + split((m, v0, u1, v1), size, minimum)
    m = lerp(v0, v1, t)
    return split((u0, v0, u1, m), size, minimum) + split((u0, m, u1, v1), size, minimum)


def panelled(patch, minimum=0.45, group="shell", mats=("hull", "dark", "dark"), detail=0.7, relief=0.022):
    patch.plate(0, 0, 1, 1, -0.05, 0, group=group, mat="rubber", bevel=0.0, segments=0)
    for u0, v0, u1, v1 in split((0, 0, 1, 1), (patch.w, patch.h), minimum):
        gu, gv = 0.007 / patch.w, 0.007 / patch.h
        u0, u1, v0, v1 = u0 + gu, u1 - gu, v0 + gv, v1 - gv
        w, h = (u1 - u0) * patch.w, (v1 - v0) * patch.h
        top = relief * rng.uniform(0.45, 1.2)
        patch.plate(u0, v0, u1, v1, 0, top, group=group, mat=rng.choice(mats), bevel=0.006)
        if min(w, h) < 0.12 or rng.random() > detail:
            continue
        P = lambda x, y: (lerp(u0, u1, x), lerp(v0, v1, y))
        kind = rng.choice(("vent", "inset", "inset", "ribs", "bolts", "box", "handle"))
        if kind == "vent":
            count = max(4, int(h * 0.6 / 0.028))
            a, b = P(0.16, 0.2), P(0.84, 0.8)
            patch.plate(*a, *b, top, top + 0.004, group=group, mat="rubber", bevel=0.0, segments=0)
            for i in range(count):
                y = 0.2 + 0.6 * (i + 0.25) / count
                patch.plate(*P(0.17, y), *P(0.83, y + 0.3 / count), top, top + 0.014, group=group, mat="hull", bevel=0.0, segments=0)
        elif kind == "inset":
            patch.plate(*P(0.12, 0.14), *P(0.88, 0.86), top, top + 0.012, group=group, mat=rng.choice(mats), bevel=0.006)
            if rng.random() < 0.5:
                patch.plate(*P(0.2, 0.24), *P(0.55, 0.5), top + 0.012, top + 0.024, group=group, mat="dark", bevel=0.004)
        elif kind == "ribs":
            for i in range(4):
                x = 0.16 + i * 0.19
                patch.plate(*P(x, 0.12), *P(x + 0.08, 0.88), top, top + 0.024, group=group, mat="hull", bevel=0.005)
        elif kind == "box":
            patch.plate(*P(0.25, 0.25), *P(0.7, 0.7), top, top + 0.05, group=group, mat="hull", bevel=0.008)
            patch.plate(*P(0.32, 0.34), *P(0.63, 0.6), top + 0.05, top + 0.056, group=group, mat="trim", bevel=0.003)
        elif kind == "handle":
            for x in (0.3, 0.7):
                patch.plate(*P(x - 0.02, 0.45), *P(x + 0.02, 0.55), top, top + 0.045, group=group, mat="trim", bevel=0.003)
            patch.plate(*P(0.27, 0.46), *P(0.73, 0.54), top + 0.04, top + 0.055, group=group, mat="trim", bevel=0.005)
        for x, y in ((0.06, 0.07), (0.94, 0.07), (0.94, 0.93), (0.06, 0.93)):
            c = P(x, y)
            B.cylinder(patch.at(*c, top), patch.at(*c, top + 0.006), 0.009, n=8, group=group, mat="trim", bevel=0.0, segments=0)



def superellipsoid(center, size, power=2.6, rows=28, cols=48, rot=(0, 0, 0), wrinkle=None, group="pilot", mat="suit"):
    m = Matrix.Translation(center) @ Euler(rot).to_matrix().to_4x4()
    f = lambda v: math.copysign(abs(v) ** (2 / power), v)
    out = []
    for i in range(rows + 1):
        a = -math.pi / 2 + math.pi * min(max(i / rows, 0.002), 0.998)
        row = []
        for j in range(cols):
            t = math.tau * j / cols
            p = V((f(math.cos(a)) * f(math.cos(t)) * size[0], f(math.sin(a)) * size[1], f(math.cos(a)) * f(math.sin(t)) * size[2]))
            if wrinkle:
                p *= 1 + wrinkle(i / rows, t)
            row.append(m @ p)
        out.append(row)
    B.grid(out, group, mat)


def sleeve(points, radii, joint, mat="suit", group="pilot", rows=90, cols=40, seed=0):
    """Fabric tube with folds gathering at the joint."""
    pts, r = [V(p) for p in points], random.Random(seed)
    waves = [(r.uniform(24, 70), r.uniform(0, 6.28), r.randint(1, 3), r.uniform(0.4, 1)) for _ in range(7)]
    segments = len(pts) - 1

    def spline(values, t):
        x = t * segments
        i = min(int(x), segments - 1)
        f = x - i
        p0, p1, p2, p3 = (values[max(0, min(segments, i + k))] for k in (-1, 0, 1, 2))
        return 0.5 * ((2 * p1) + (p2 - p0) * f + (2 * p0 - 5 * p1 + 4 * p2 - p3) * f * f + (3 * p1 - p0 - 3 * p2 + p3) * f ** 3)

    normal, out = None, []
    for i in range(rows + 1):
        t = i / rows
        d = (spline(pts, min(1, t + 0.01)) - spline(pts, max(0, t - 0.01))).normalized()
        normal = (normal - d * normal.dot(d)).normalized() if normal else d.orthogonal().normalized()
        other = d.cross(normal)
        gather = 0.25 + math.exp(-((t - joint) / 0.17) ** 2)
        row = []
        for j in range(cols):
            a = math.tau * j / cols
            fold = sum(w * abs(math.sin(t * k + ph + math.sin(a * m + ph) * 1.4)) for k, ph, m, w in waves) / 7
            q = spline(radii, t) * (1 + (fold - 0.35) * 0.3 * gather)
            row.append(spline(pts, t) + (normal * math.cos(a) + other * math.sin(a)) * q)
        out.append(row)
    B.grid(out, group, mat)


def helmet(c, kw):
    superellipsoid(c, (0.193, 0.205, 0.212), 2.15, rows=48, cols=72, mat="shell", **kw)
    superellipsoid(c + V((0, -0.005, -0.055)), (0.172, 0.15, 0.175), 2.3, rows=40, cols=64, mat="rubber", **kw)

    def arc(radius, width, lift, start, end, mat, steps=40):  # raised band over the crown
        for sgn in (0,):
            rows = []
            for i in range(steps + 1):
                a = lerp(start, end, i / steps)
                q = lambda x, k: c + V((x, math.sin(a) * 0.205 * k, math.cos(a) * 0.212 * k))
                rows.append([q(-width, radius), q(-width, radius + lift), q(width, radius + lift), q(width, radius)])
            for r0, r1 in zip(rows, rows[1:]):
                B.hexa(r0 + r1, mat=mat, bevel=0.0, segments=0, **kw)

    arc(0.97, 0.034, 0.055, -0.55, 2.4, "shell")
    arc(0.97, 0.012, 0.064, -0.45, 2.3, "suitdark")
    for s in (-1, 1):
        for r, x0, x1, mat in ((0.078, 0.165, 0.205, "shell"), (0.06, 0.2, 0.217, "trim"), (0.045, 0.212, 0.226, "rubber"), (0.02, 0.22, 0.231, "trim")):
            B.cylinder(c + V((x0 * s, -0.015, 0)), c + V((x1 * s, -0.015, 0)), r, r * 0.95, n=36, mat=mat, bevel=0.005, **kw)
        B.box(c + V((0.075 * s, -0.115, 0.172)), (0.055, 0.022, 0.03), rot=(0.5, s * 0.35, 0), mat="suitdark", bevel=0.004, **kw)
    B.box(c + V((0, -0.14, 0.168)), (0.05, 0.05, 0.05), rot=(0.7, 0, 0), mat="trim", bevel=0.008, **kw)


SCREENS = []


# -------------------------------------------------------------- blender objects
def finish():
    groups = {}
    for (group, mat, bevel, segments), bm in B.meshes.items():
        mesh = bpy.data.meshes.new(f"{group}_{mat}")
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        bm.transform(TO_BLENDER)
        bm.to_mesh(mesh)
        bm.free()
        mesh.materials.append(MAT[mat])
        ob = bpy.data.objects.new(mesh.name, mesh)
        scene.collection.objects.link(ob)
        bpy.ops.object.select_all(action="DESELECT")
        bpy.context.view_layer.objects.active = ob
        ob.select_set(True)
        if bevel:
            mod = ob.modifiers.new("bevel", "BEVEL")
            mod.width, mod.segments, mod.limit_method, mod.angle_limit = bevel, segments, "ANGLE", math.radians(28)
            mod.harden_normals = False
            bpy.ops.object.modifier_apply(modifier="bevel")
        if bevel or segments == 0:
            bpy.ops.object.shade_smooth_by_angle(angle=math.radians(38 if (group, segments) != ("pilot", 0) else 60))
        groups.setdefault("glow_" + mat if mat in GLOW else group, []).append(ob)
    joined = {}
    for name, obs in groups.items():
        bpy.ops.object.select_all(action="DESELECT")
        for ob in obs:
            ob.select_set(True)
        bpy.context.view_layer.objects.active = obs[0]
        if len(obs) > 1:
            bpy.ops.object.join()
        joined[name] = bpy.context.view_layer.objects.active
        joined[name].name = name
    for kind in range(4 if SCREENS else 0):
        quads = [q for q, k in SCREENS if k == kind]
        mesh = bpy.data.meshes.new(f"screen_{kind}")
        mesh.from_pydata([TO_BLENDER @ p for q in quads for p in q], [], [tuple(range(i * 4, i * 4 + 4)) for i in range(len(quads))])
        uv = mesh.uv_layers.new(name="UVMap")
        for i in range(len(quads)):
            for k, t in enumerate(((0, 0), (1, 0), (1, 1), (0, 1))):
                uv.data[i * 4 + k].uv = t
        mesh.materials.append(MAT["screen"])
        ob = bpy.data.objects.new(f"screen_{kind}", mesh)
        scene.collection.objects.link(ob)
        joined[ob.name] = ob
    return joined

# -------------------------------------------------------------------- lighting
def light(kind, name, pos, target, color, energy, **props):
    data = bpy.data.lights.new(name, kind)
    data.color, data.energy = color, energy
    for k, v in props.items():
        setattr(data, k, v)
    ob = bpy.data.objects.new(name, data)
    p, t = TO_BLENDER @ V(pos), TO_BLENDER @ V(target)
    ob.location = p
    ob.rotation_euler = (t - p).to_track_quat("-Z", "Y").to_euler()
    scene.collection.objects.link(ob)
    return ob


def setup_render(exposure):
    scene.render.engine = "CYCLES"
    prefs = bpy.context.preferences.addons["cycles"].preferences
    prefs.compute_device_type = "OPTIX"
    prefs.get_devices()
    for d in prefs.devices:
        d.use = d.type == "OPTIX"
    scene.cycles.device = "GPU"
    scene.cycles.sample_clamp_indirect = 6
    scene.cycles.caustics_reflective = False
    scene.view_settings.view_transform = "AgX"
    scene.view_settings.look = "AgX - Medium High Contrast"
    scene.view_settings.exposure = exposure


def camera(name):
    pos, target = CAMERAS[name]
    data = bpy.data.cameras.new(name)
    data.sensor_fit = "VERTICAL"
    data.angle_y = math.radians(50)
    data.clip_start, data.clip_end = 0.05, 12000
    ob = bpy.data.objects.new(name, data)
    p, t = TO_BLENDER @ V(pos), TO_BLENDER @ V(target)
    ob.location = p
    ob.rotation_euler = (t - p).to_track_quat("-Z", "Y").to_euler()
    scene.collection.objects.link(ob)
    scene.camera = ob
    return ob


def preview(path, name):
    camera(name)
    scene.render.resolution_x, scene.render.resolution_y = 800, 450
    scene.cycles.samples = 24
    scene.cycles.use_denoising = True
    scene.render.filepath = os.path.abspath(path)
    bpy.ops.render.render(write_still=True)
